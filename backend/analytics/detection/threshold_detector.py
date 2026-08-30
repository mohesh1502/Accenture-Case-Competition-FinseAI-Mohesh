"""Business rule threshold detection for KPI movements."""
from dataclasses import dataclass


@dataclass
class ThresholdResult:
    kpi_id: str
    is_material: bool
    pct_change: float
    threshold_pct: float
    direction: str  # "up" or "down"
    severity: str   # "low", "medium", "high", "critical"


def detect(kpi_id: str, pct_change: float, material_threshold_pct: float,
           critical_drop_pct: float = 0.15) -> ThresholdResult:
    """Check whether a KPI movement exceeds business-defined thresholds."""
    abs_change = abs(pct_change)
    is_material = abs_change > material_threshold_pct
    direction = "down" if pct_change < 0 else "up"

    if abs_change >= critical_drop_pct:
        severity = "critical"
    elif abs_change >= material_threshold_pct * 2:
        severity = "high"
    elif abs_change >= material_threshold_pct:
        severity = "medium"
    else:
        severity = "low"

    return ThresholdResult(
        kpi_id=kpi_id,
        is_material=is_material,
        pct_change=pct_change,
        threshold_pct=material_threshold_pct,
        direction=direction,
        severity=severity,
    )
