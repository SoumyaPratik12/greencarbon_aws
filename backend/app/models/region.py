from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator

class RegionCarbonMetrics(BaseModel):
    model_config = ConfigDict(extra="forbid")
    region_id: str
    carbon_intensity_gco2e_per_kwh: float = Field(ge=0)
    renewable_share_pct: float | None = Field(default=None, ge=0, le=100)
    data_source: Literal["simulated", "electricity_maps"]
    observed_at: datetime
    fetched_at: datetime

    @field_validator("observed_at", "fetched_at")
    @classmethod
    def timestamps_must_be_timezone_aware(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("Carbon timestamps must be timezone-aware")
        return value
