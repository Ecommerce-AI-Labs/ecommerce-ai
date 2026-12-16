from __future__ import annotations

from datetime import date, datetime
from math import isfinite
from typing import Any


def _value(snapshot: Any, name: str, fallback: str | None = None) -> Any:
    if isinstance(snapshot, dict):
        metrics = snapshot.get("metrics") if isinstance(snapshot.get("metrics"), dict) else {}
        if name in snapshot:
            return snapshot.get(name)
        if name in metrics:
            return metrics.get(name)
        return snapshot.get(fallback) if fallback else None
    return getattr(snapshot, name, None)


def _finite_number(value: Any) -> float | None:
    if value is None:
        return None
    try:
        number = float(value)
        return number if isfinite(number) else None
    except (TypeError, ValueError, OverflowError):
        return None


def _snapshot_date(snapshot: Any) -> Any:
    return _value(snapshot, "snapshot_date", "date")


def _linear_forecast(values: list[float], periods: int) -> list[float]:
    if not values:
        return []
    if len(values) == 1:
        return [round(values[0], 2)] * periods

    count = len(values)
    x_mean = (count - 1) / 2
    y_mean = sum(values) / count
    denominator = sum((index - x_mean) ** 2 for index in range(count))
    slope = (
        sum((index - x_mean) * (value - y_mean) for index, value in enumerate(values)) / denominator
        if denominator else 0.0
    )
    intercept = y_mean - slope * x_mean
    return [round(max(0.0, intercept + slope * (count + step)), 2) for step in range(periods)]


def forecast_store_snapshots(
    snapshots: list[Any],
    periods: int = 6,
) -> dict[str, Any]:
    if periods < 1 or periods > 36:
        raise ValueError("periods must be between 1 and 36")

    ordered = sorted(snapshots, key=lambda item: _snapshot_date(item) or date.min)
    if not ordered:
        return {
            "status": "insufficient_data",
            "message": "No historical snapshots are available. Sync the store regularly to build forecast history.",
            "historical_periods": 0,
            "forecast_periods": periods,
            "forecasts": {},
        }

    revenue_values = [_finite_number(_value(item, "total_revenue", "revenue")) for item in ordered]
    cost_values = [_finite_number(_value(item, "total_cost", "cost")) for item in ordered]
    profit_values = [_finite_number(_value(item, "total_profit", "profit")) for item in ordered]

    # Revenue is only forecast where every historical point is known.
    revenue_forecast = (
        _linear_forecast([value for value in revenue_values if value is not None], periods)
        if all(value is not None for value in revenue_values) else None
    )
    forecasts = {
        "revenue": revenue_forecast,
        "cost": _linear_forecast([value for value in cost_values if value is not None], periods)
        if all(value is not None for value in cost_values) else None,
        "profit": _linear_forecast([value for value in profit_values if value is not None], periods)
        if all(value is not None for value in profit_values) else None,
    }

    last_date = _snapshot_date(ordered[-1])
    if isinstance(last_date, (date, datetime)):
        last_date = last_date.isoformat()
    elif last_date is not None:
        last_date = str(last_date)

    return {
        "status": "success",
        "historical_periods": len(ordered),
        "forecast_periods": periods,
        "last_snapshot_date": last_date,
        "forecasts": forecasts,
        "method": "linear_trend",
        "disclaimer": (
            "Forecasts are directional estimates based on recorded historical snapshots. "
            "They are not guaranteed outcomes and may be unreliable with sparse or seasonal data."
        ),
    }


def get_business_forecast(db, store_id: int, periods: int = 6) -> dict[str, Any]:
    from app.services.analytics_snapshots import get_store_snapshots

    snapshots = get_store_snapshots(db, store_id, limit=90)
    result = forecast_store_snapshots(snapshots, periods=periods)
    result["store_id"] = store_id
    return result
