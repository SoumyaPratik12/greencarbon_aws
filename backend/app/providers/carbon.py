from datetime import datetime, timezone
from app.models.region import RegionCarbonMetrics

# Demo values only. Replace with an authenticated Electricity Maps integration
# before using this service for operational scheduling.
_DEMO_GRID = {
    "ap-south-1": (520.0, 28.0),
    "ap-southeast-1": (430.0, 35.0),
}

class CarbonIntensityProvider:
    provider_name = "greenshift-demo-simulator"

    def get_metrics(self, region_id: str) -> RegionCarbonMetrics:
        if region_id not in _DEMO_GRID:
            raise ValueError(f"No carbon data configured for {region_id}")
        intensity, renewable = _DEMO_GRID[region_id]
        now = datetime.now(timezone.utc)
        return RegionCarbonMetrics(
            region_id=region_id,
            carbon_intensity_gco2e_per_kwh=intensity,
            renewable_share_pct=renewable,
            data_source="simulated",
            observed_at=now,
            fetched_at=now,
        )

carbon_provider = CarbonIntensityProvider()
