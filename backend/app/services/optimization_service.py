import math
from datetime import datetime, timezone
from app.models.workload import WorkloadSubmission
from app.providers.carbon import carbon_provider
from app.services.emissions_service import emissions_estimator
from app.services.optimizer_service import RegionCandidate, region_optimizer

class WorkloadOptimizationService:
    def optimize(self, workload: WorkloadSubmission, regional_costs: dict[str, float],
                 available_regions: list[str]) -> dict:
        if len(available_regions) != len(set(available_regions)):
            raise ValueError("Duplicate available regions are not allowed")
        now = datetime.now(timezone.utc)
        if workload.deadline <= now:
            raise ValueError("Workload deadline has passed")
        eligible = set(workload.allowed_regions) & set(available_regions)
        if workload.data_residency_regions:
            eligible &= set(workload.data_residency_regions)
        if not eligible:
            raise ValueError("No region satisfies the workload's region and residency constraints")
        candidates = []
        metrics_by_region = {}
        for region in sorted(eligible):
            if region not in regional_costs:
                continue
            cost = regional_costs[region]
            if isinstance(cost, bool) or not isinstance(cost, (int, float)) or not math.isfinite(cost) or cost < 0:
                raise ValueError(f"Invalid cost estimate for {region}")
            if cost > workload.max_budget_usd:
                continue
            metrics = carbon_provider.get_metrics(region)
            metrics_by_region[region] = metrics.model_dump(mode="json")
            candidates.append(RegionCandidate(
                region_id=region,
                carbon_intensity=metrics.carbon_intensity_gco2e_per_kwh,
                estimated_cost_usd=float(cost),
                renewable_share_pct=metrics.renewable_share_pct or 0.0,
            ))
        if not candidates:
            raise ValueError("No eligible region has a valid cost estimate within budget")
        ranked = region_optimizer.optimize(candidates, sorted(eligible))
        results = []
        for rank, score in enumerate(ranked, 1):
            results.append({
                "rank": rank,
                "region_id": score.region_id,
                "score": {"carbon": score.carbon_score, "cost": score.cost_score,
                          "total": score.total_score},
                "estimated_cost_usd": score.estimated_cost_usd,
                "carbon_metrics": metrics_by_region[score.region_id],
                "emissions": emissions_estimator.estimate(
                    workload.vcpu, workload.estimated_runtime_minutes,
                    score.carbon_intensity),
            })
        return {
            "generated_at": now.isoformat(),
            "policy": {"carbon_weight": 0.60, "cost_weight": 0.40,
                       "ranking": "lower score is better; renewable share breaks ties"},
            "recommendation": results[0],
            "alternatives": results[1:],
            "candidate_count": len(results),
            "execution_submitted": False,
            "execution_note": "Optimization only. No AWS workload has been launched.",
        }

optimization_service = WorkloadOptimizationService()
