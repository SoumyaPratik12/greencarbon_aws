from datetime import datetime, timedelta, timezone
from fastapi.testclient import TestClient
from app.main import app
from app.api.workloads import get_repository
from app.repositories.workload_repository import WorkloadRepository

repo = WorkloadRepository(use_memory=True)
app.dependency_overrides[get_repository] = lambda: repo
client = TestClient(app)

def payload():
    return {
        "name": "Nightly analytics batch",
        "workload_type": "analytics",
        "vcpu": 2,
        "memory_gb": 4,
        "estimated_runtime_minutes": 60,
        "deadline": (datetime.now(timezone.utc) + timedelta(hours=8)).isoformat(),
        "max_budget_usd": 10,
        "allowed_regions": ["ap-south-1", "ap-southeast-1"],
        "data_residency_regions": [],
        "allow_spot": True,
    }

def test_health_and_regions():
    assert client.get("/health").json()["status"] == "healthy"
    assert len(client.get("/api/v1/regions").json()["regions"]) == 2

def test_workload_crud_and_optimization():
    created = client.post("/api/v1/workloads", json=payload())
    assert created.status_code == 201
    workload_id = created.json()["workload_id"]
    assert client.get(f"/api/v1/workloads/{workload_id}").status_code == 200
    result = client.post(f"/api/v1/workloads/{workload_id}/optimize", json={
        "available_regions": ["ap-south-1", "ap-southeast-1"],
        "regional_costs": {"ap-south-1": 2.0, "ap-southeast-1": 3.0},
    })
    assert result.status_code == 200
    body = result.json()
    assert body["recommendation"]["region_id"] == "ap-southeast-1"
    assert body["execution_submitted"] is False
    assert body["recommendation"]["emissions"]["is_measured"] is False
    assert client.delete(f"/api/v1/workloads/{workload_id}").status_code == 204

def test_residency_constraint_is_hard():
    data = payload()
    data["data_residency_regions"] = ["ap-south-1"]
    created = client.post("/api/v1/workloads", json=data).json()
    result = client.post(f"/api/v1/workloads/{created['workload_id']}/optimize", json={
        "available_regions": ["ap-south-1", "ap-southeast-1"],
        "regional_costs": {"ap-south-1": 2.0, "ap-southeast-1": 0.1},
    })
    assert result.status_code == 200
    assert result.json()["recommendation"]["region_id"] == "ap-south-1"

def test_missing_workload_returns_404():
    response = client.get("/api/v1/workloads/not-present")
    assert response.status_code == 404

def test_invalid_workload_rejected():
    data = payload()
    data["vcpu"] = 0
    assert client.post("/api/v1/workloads", json=data).status_code == 422

def test_over_budget_regions_rejected():
    created = client.post("/api/v1/workloads", json=payload()).json()
    response = client.post(f"/api/v1/workloads/{created['workload_id']}/optimize", json={
        "available_regions": ["ap-south-1"],
        "regional_costs": {"ap-south-1": 99.0},
    })
    assert response.status_code == 422
