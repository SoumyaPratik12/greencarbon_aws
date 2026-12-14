
from dataclasses import dataclass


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

    def optimize(
        self,
        candidates: list[RegionCandidate],
        allowed_regions: list[str],
    ) -> list[RegionScore]:

        if not candidates:
            raise ValueError("At least one region candidate is required")

        if not allowed_regions:
            raise ValueError("At least one allowed region is required")

        region_ids = [candidate.region_id for candidate in candidates]

        if len(region_ids) != len(set(region_ids)):
            raise ValueError("Duplicate region candidates are not allowed")

        for candidate in candidates:
            if candidate.carbon_intensity < 0:
                raise ValueError("Carbon intensity cannot be negative")

            if candidate.estimated_cost_usd < 0:
                raise ValueError("Estimated cost cannot be negative")

            if not 0 <= candidate.renewable_share_pct <= 100:
                raise ValueError("Renewable share must be between 0 and 100")

        eligible = [
            candidate
            for candidate in candidates
            if candidate.region_id in allowed_regions
        ]

        if not eligible:
            raise ValueError("No eligible regions available")

        carbon_values = [
            candidate.carbon_intensity for candidate in eligible
        ]

        cost_values = [
            candidate.estimated_cost_usd for candidate in eligible
        ]

        min_carbon = min(carbon_values)
        max_carbon = max(carbon_values)

        min_cost = min(cost_values)
        max_cost = max(cost_values)

        results = []

        for candidate in eligible:

            if max_carbon == min_carbon:
                carbon_score = 0.5
            else:
                carbon_score = (
                    candidate.carbon_intensity - min_carbon
                ) / (max_carbon - min_carbon)

            if max_cost == min_cost:
                cost_score = 0.5
            else:
                cost_score = (
                    candidate.estimated_cost_usd - min_cost
                ) / (max_cost - min_cost)

            total_score = (
                self.CARBON_WEIGHT * carbon_score
                + self.COST_WEIGHT * cost_score
            )

            results.append(
                RegionScore(
                    region_id=candidate.region_id,
                    carbon_score=round(carbon_score, 4),
                    cost_score=round(cost_score, 4),
                    total_score=round(total_score, 4),
                    carbon_intensity=candidate.carbon_intensity,
                    estimated_cost_usd=candidate.estimated_cost_usd,
                    renewable_share_pct=candidate.renewable_share_pct,
                )
            )

        return sorted(
            results,
            key=lambda result: (
                result.total_score,
                -result.renewable_share_pct,
                result.region_id,
            ),
        )


region_optimizer = RegionOptimizer()
