from __future__ import annotations

from statistics import mean
from typing import Iterable


def linear_forecast(values: Iterable[float], periods: int = 6) -> dict:
    """Simple least-squares trend forecast; returns no forecast for insufficient data."""
    points = [float(value) for value in values]
    if periods < 1 or periods > 36:
        raise ValueError("periods must be between 1 and 36")
    if len(points) < 3:
        return {"method": "linear_trend", "available": False,
                "reason": "At least three historical observations are required",
                "history": points, "forecast": []}

    x_mean = mean(range(len(points)))
    y_mean = mean(points)
    denominator = sum((x - x_mean) ** 2 for x in range(len(points)))
    slope = sum((x - x_mean) * (y - y_mean) for x in range(len(points))) / denominator
    intercept = y_mean - slope * x_mean
    forecast = [round(max(0.0, intercept + slope * x), 2)
                for x in range(len(points), len(points) + periods)]
    return {
        "method": "linear_trend",
        "available": True,
        "observations": len(points),
        "trend_per_period": round(slope, 4),
        "forecast": forecast,
        "disclaimer": "Directional estimate based on historical values, not a guarantee.",
    }


def forecast_store_snapshots(snapshots: list, periods: int = 6) -> dict:
    ordered = sorted(snapshots, key=lambda row: row.snapshot_date)
    return {
        "revenue": linear_forecast([row.total_revenue for row in ordered], periods),
        "profit": linear_forecast([row.total_profit for row in ordered], periods),
        "orders": linear_forecast([row.total_orders for row in ordered], periods),
    }
