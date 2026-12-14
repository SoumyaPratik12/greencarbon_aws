
import pytest

from app.services.optimizer_service import (
    RegionCandidate,
    RegionOptimizer,
)


def test_optimizer_selects_best_balanced_region():
    optimizer = RegionOptimizer()

    candidates = [
        RegionCandidate(
            region_id="ap-south-1",
            carbon_intensity=520,
            estimated_cost_usd=0.40,
            renewable_share_pct=28,
        ),
        RegionCandidate(
            region_id="ap-southeast-1",
            carbon_intensity=430,
            estimated_cost_usd=0.30,
            renewable_share_pct=35,
        ),
    ]

    results = optimizer.optimize(
        candidates,
        ["ap-south-1", "ap-southeast-1"],
    )

    assert results[0].region_id == "ap-southeast-1"
    assert results[0].total_score == 0.0
    assert results[1].total_score == 1.0


def test_optimizer_respects_allowed_regions():
    optimizer = RegionOptimizer()

    candidates = [
        RegionCandidate("ap-south-1", 520, 0.40, 28),
        RegionCandidate("ap-southeast-1", 430, 0.30, 35),
    ]

    results = optimizer.optimize(candidates, ["ap-south-1"])

    assert len(results) == 1
    assert results[0].region_id == "ap-south-1"


def test_optimizer_rejects_no_eligible_regions():
    optimizer = RegionOptimizer()

    candidates = [
        RegionCandidate("ap-south-1", 520, 0.40, 28),
    ]

    with pytest.raises(ValueError, match="No eligible regions"):
        optimizer.optimize(candidates, ["ap-southeast-1"])


def test_optimizer_rejects_negative_cost():
    optimizer = RegionOptimizer()

    candidates = [
        RegionCandidate("ap-south-1", 520, -0.40, 28),
    ]

    with pytest.raises(ValueError, match="Estimated cost"):
        optimizer.optimize(candidates, ["ap-south-1"])


def test_optimizer_handles_equal_metrics():
    optimizer = RegionOptimizer()

    candidates = [
        RegionCandidate("ap-south-1", 500, 0.30, 20),
        RegionCandidate("ap-southeast-1", 500, 0.30, 40),
    ]

    results = optimizer.optimize(
        candidates,
        ["ap-south-1", "ap-southeast-1"],
    )

    assert results[0].region_id == "ap-southeast-1"
    assert results[0].total_score == 0.5
    assert results[1].total_score == 0.5
