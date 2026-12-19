from datetime import datetime, timezone
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator

SUPPORTED_REGIONS = {"ap-south-1", "ap-southeast-1"}

class WorkloadSubmission(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=3, max_length=100)
    workload_type: Literal["batch", "analytics", "ml_training"]
    vcpu: float = Field(gt=0, le=256)
    memory_gb: float = Field(gt=0, le=1024)
    estimated_runtime_minutes: int = Field(gt=0, le=10080)
    deadline: datetime
    max_budget_usd: float = Field(gt=0)
    allowed_regions: list[str] = Field(min_length=1)
    data_residency_regions: list[str] = Field(default_factory=list)
    allow_spot: bool = True

    @field_validator("deadline")
    @classmethod
    def deadline_must_be_future_and_aware(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("Deadline must include a timezone")
        if value <= datetime.now(timezone.utc):
            raise ValueError("Deadline must be in the future")
        return value

    @field_validator("allowed_regions", "data_residency_regions")
    @classmethod
    def regions_must_be_unique_and_supported(cls, value: list[str]) -> list[str]:
        if len(value) != len(set(value)):
            raise ValueError("Duplicate regions are not allowed")
        unknown = set(value) - SUPPORTED_REGIONS
        if unknown:
            raise ValueError(f"Unsupported regions: {', '.join(sorted(unknown))}")
        return value
