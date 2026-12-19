from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, ConfigDict, Field, field_validator
from app.models.workload import WorkloadSubmission
from app.repositories.workload_repository import WorkloadRepository, workload_repository
from app.services.optimization_service import optimization_service

router = APIRouter(prefix="/api/v1/workloads", tags=["Workloads"])

def get_repository() -> WorkloadRepository:
    return workload_repository

class OptimizationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    available_regions: list[str] = Field(min_length=1)
    regional_costs: dict[str, float]

    @field_validator("available_regions")
    @classmethod
    def unique_regions(cls, value):
        if len(value) != len(set(value)):
            raise ValueError("Duplicate available regions are not allowed")
        return value

@router.post("", status_code=201)
def create_workload(payload: WorkloadSubmission, repo: WorkloadRepository = Depends(get_repository)):
    return repo.create(payload.model_dump(mode="json"))

@router.get("")
def list_workloads(limit: int = Query(default=100, ge=1, le=500),
                   repo: WorkloadRepository = Depends(get_repository)):
    return {"workloads": repo.list(limit)}

@router.get("/{workload_id}")
def get_workload(workload_id: str, repo: WorkloadRepository = Depends(get_repository)):
    item = repo.get(workload_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Workload not found")
    return item

@router.delete("/{workload_id}", status_code=204)
def delete_workload(workload_id: str, repo: WorkloadRepository = Depends(get_repository)):
    if not repo.delete(workload_id):
        raise HTTPException(status_code=404, detail="Workload not found")

@router.post("/{workload_id}/optimize")
def optimize_workload(workload_id: str, request: OptimizationRequest,
                      repo: WorkloadRepository = Depends(get_repository)):
    item = repo.get(workload_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Workload not found")
    fields = WorkloadSubmission.model_fields
    payload = {key: item[key] for key in fields if key in item}
    try:
        workload = WorkloadSubmission.model_validate(payload)
        return optimization_service.optimize(workload, request.regional_costs,
                                             request.available_regions)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
