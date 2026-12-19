import math

class EmissionsEstimator:
    """Transparent estimate; not metered AWS energy consumption."""
    def __init__(self, watts_per_vcpu: float = 10.0):
        if not math.isfinite(watts_per_vcpu) or watts_per_vcpu <= 0:
            raise ValueError("watts_per_vcpu must be a positive finite number")
        self.watts_per_vcpu = watts_per_vcpu

    def estimate(self, vcpu: float, runtime_minutes: int, carbon_intensity: float) -> dict:
        values = (vcpu, runtime_minutes, carbon_intensity)
        if not all(math.isfinite(float(v)) for v in values):
            raise ValueError("Estimation inputs must be finite")
        if vcpu <= 0 or runtime_minutes <= 0 or carbon_intensity < 0:
            raise ValueError("Invalid emissions estimation inputs")
        energy_kwh = vcpu * (runtime_minutes / 60) * self.watts_per_vcpu / 1000
        return {
            "estimated_energy_kwh": round(energy_kwh, 6),
            "carbon_intensity_gco2e_per_kwh": carbon_intensity,
            "estimated_co2e_g": round(energy_kwh * carbon_intensity, 4),
            "estimation_method": "vcpu_power_assumption",
            "is_measured": False,
        }

emissions_estimator = EmissionsEstimator()
