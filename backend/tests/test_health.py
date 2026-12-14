from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_regions_endpoint():
    response = client.get("/api/v1/regions")

    assert response.status_code == 200

    regions = response.json()["regions"]

    assert len(regions) == 2
    assert regions[0]["region_id"] == "ap-south-1"
    assert regions[1]["region_id"] == "ap-southeast-1"
