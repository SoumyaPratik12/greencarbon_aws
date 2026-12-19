from dataclasses import dataclass
import math

@dataclass(frozen=True)
class RegionCandidate:
    region_id: str
    carbon_intensity: float
    estimated_cost_usd: float
    renewable_share_pct: float

@dataclass(frozen=True)
class RegionScore:
    region_id: str
    carbon_score: float
    cost_score: float
    total_score: float
    carbon_intensity: float
    estimated_cost_usd: float
    renewable_share_pct: float

class RegionOptimizer:
    CARBON_WEIGHT = 0.60
    COST_WEIGHT = 0.40

    def optimize(self, candidates: list[RegionCandidate], allowed_regions: list[str]) -> list[RegionScore]:
        if not candidates:
            raise ValueError("At least one region candidate is required")
        if not allowed_regions:
            raise ValueError("At least one allowed region is required")
        ids = [item.region_id for item in candidates]
        if len(ids) != len(set(ids)):
            raise ValueError("Duplicate region candidates are not allowed")
        for item in candidates:
            numbers = (item.carbon_intensity, item.estimated_cost_usd, item.renewable_share_pct)
            if not all(math.isfinite(float(v)) for v in numbers):
                raise ValueError("Candidate metrics must be finite")
            if item.carbon_intensity < 0:
                raise ValueError("Carbon intensity cannot be negative")
            if item.estimated_cost_usd < 0:
                raise ValueError("Estimated cost cannot be negative")
            if not 0 <= item.renewable_share_pct <= 100:
                raise ValueError("Renewable share must be between 0 and 100")
        eligible = [item for item in candidates if item.region_id in allowed_regions]
        if not eligible:
            raise ValueError("No eligible regions available")
        carbon = [x.carbon_intensity for x in eligible]
        costs = [x.estimated_cost_usd for x in eligible]
        lo_c, hi_c, lo_p, hi_p = min(carbon), max(carbon), min(costs), max(costs)
        results = []
        for item in eligible:
            cs = 0.5 if hi_c == lo_c else (item.carbon_intensity - lo_c) / (hi_c - lo_c)
            ps = 0.5 if hi_p == lo_p else (item.estimated_cost_usd - lo_p) / (hi_p - lo_p)
            total = self.CARBON_WEIGHT * cs + self.COST_WEIGHT * ps
            results.append(RegionScore(item.region_id, round(cs, 4), round(ps, 4),
                round(total, 4), item.carbon_intensity, item.estimated_cost_usd,
                item.renewable_share_pct))
        return sorted(results, key=lambda x: (x.total_score, -x.renewable_share_pct, x.region_id))

region_optimizer = RegionOptimizer()
