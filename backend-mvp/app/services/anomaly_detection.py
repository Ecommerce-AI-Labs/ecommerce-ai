from __future__ import annotations

from typing import Any

from app.services.data_normalizer import optional_number


def detect_metric_anomalies(
    historical_values: list[Any],
    *,
    metric_name: str,
    minimum_history: int = 4,
    standard_deviation_threshold: float = 2.0,
) -> dict[str, Any]:
    """Flag a latest value that differs from its historical mean.

    The final item is treated as the latest observation. Earlier values form
    the comparison baseline. This is a screening signal, not a forecast.
    """
    if minimum_history < 2:
        raise ValueError("minimum_history must be at least 2")

    if standard_deviation_threshold <= 0:
        raise ValueError("standard_deviation_threshold must be positive")

    values = [optional_number(value) for value in historical_values]

    if any(value is None for value in values):
        return {
            "metric": metric_name,
            "status": "insufficient_data",
            "reason": "Historical series contains missing or invalid values.",
            "anomaly": None,
        }

    if len(values) < minimum_history + 1:
        return {
            "metric": metric_name,
            "status": "insufficient_data",
            "reason": "Not enough historical observations for comparison.",
            "anomaly": None,
        }

    baseline = values[:-1]
    latest = values[-1]

    mean = sum(baseline) / len(baseline)
    variance = sum((value - mean) ** 2 for value in baseline) / len(baseline)
    standard_deviation = variance ** 0.5

    if standard_deviation == 0:
        is_anomaly = latest != mean
        score = None
    else:
        score = (latest - mean) / standard_deviation
        is_anomaly = abs(score) >= standard_deviation_threshold

    return {
        "metric": metric_name,
        "status": "anomaly_detected" if is_anomaly else "within_expected_range",
        "baseline_observations": len(baseline),
        "baseline_mean": mean,
        "baseline_standard_deviation": standard_deviation,
        "latest_value": latest,
        "standard_deviation_score": score,
        "anomaly": is_anomaly,
        "direction": (
            "above_baseline" if latest > mean
            else "below_baseline" if latest < mean
            else "unchanged"
        ),
        "method": "historical_mean_standard_deviation_screen",
    }
