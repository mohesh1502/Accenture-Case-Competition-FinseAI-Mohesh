"""Statistical anomaly detection: Z-score, IQR, CUSUM."""
import numpy as np
from dataclasses import dataclass


@dataclass
class AnomalyResult:
    score: float
    method: str
    is_anomaly: bool
    direction: str
    baseline_value: float
    expected_range: tuple[float, float]


def zscore_detect(series: list[float], window: int = 28, threshold: float = 2.5) -> AnomalyResult:
    """Rolling Z-score anomaly detection."""
    if len(series) < 3:
        return AnomalyResult(0.0, "zscore", False, "none", 0.0, (0.0, 0.0))

    arr = np.array(series)
    w = min(window, len(arr) - 1)
    baseline = arr[-w-1:-1] if len(arr) > w else arr[:-1]
    current = arr[-1]

    mean = np.mean(baseline)
    std = np.std(baseline) if np.std(baseline) > 0 else 1.0
    z = (current - mean) / std
    direction = "down" if z < 0 else "up"

    return AnomalyResult(
        score=round(abs(z), 4),
        method="zscore",
        is_anomaly=abs(z) > threshold,
        direction=direction,
        baseline_value=round(mean, 4),
        expected_range=(round(mean - threshold * std, 4), round(mean + threshold * std, 4)),
    )


def iqr_detect(series: list[float]) -> AnomalyResult:
    """IQR-based anomaly detection."""
    if len(series) < 4:
        return AnomalyResult(0.0, "iqr", False, "none", 0.0, (0.0, 0.0))

    arr = np.array(series)
    current = arr[-1]
    q1, q3 = np.percentile(arr[:-1], [25, 75])
    iqr = q3 - q1
    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr
    median = np.median(arr[:-1])
    is_anomaly = current < lower or current > upper
    score = abs(current - median) / (iqr if iqr > 0 else 1.0)
    direction = "down" if current < lower else ("up" if current > upper else "none")

    return AnomalyResult(
        score=round(score, 4),
        method="iqr",
        is_anomaly=is_anomaly,
        direction=direction,
        baseline_value=round(median, 4),
        expected_range=(round(lower, 4), round(upper, 4)),
    )


def cusum_detect(series: list[float], k: float = 0.5, h: float = 5.0) -> AnomalyResult:
    """Cumulative sum (CUSUM) control chart for gradual drift detection."""
    if len(series) < 5:
        return AnomalyResult(0.0, "cusum", False, "none", 0.0, (0.0, 0.0))

    arr = np.array(series)
    mean = np.mean(arr[:-1])
    std = np.std(arr[:-1]) if np.std(arr[:-1]) > 0 else 1.0

    # Normalized increments
    s_pos = 0.0
    s_neg = 0.0
    for x in arr:
        z = (x - mean) / std
        s_pos = max(0, s_pos + z - k)
        s_neg = max(0, s_neg - z - k)

    max_cusum = max(s_pos, s_neg)
    is_anomaly = max_cusum > h
    direction = "up" if s_pos > s_neg else "down"

    return AnomalyResult(
        score=round(max_cusum, 4),
        method="cusum",
        is_anomaly=is_anomaly,
        direction=direction,
        baseline_value=round(mean, 4),
        expected_range=(round(mean - h * std, 4), round(mean + h * std, 4)),
    )
