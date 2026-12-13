
from __future__ import annotations

from datetime import date, datetime
from typing import Any

from sqlalchemy.orm import Session

from app.models import StoreSnapshotDB


def _snapshot_value(snapshot: StoreSnapshotDB) -> dict[str, Any]:
    return {
        "date": (
            snapshot.snapshot_date.isoformat()
            if snapshot.snapshot_date
            else None
        ),
        "revenue": float(snapshot.total_revenue or 0),
        "cost": (
            float(snapshot.total_cost)
            if snapshot.total_cost is not None
            else None
        ),
        "profit": (
            float(snapshot.total_profit)
            if snapshot.total_profit is not None
            else None
        ),
        "orders": int(snapshot.total_orders or 0),
    }


def _linear_forecast(values: list[float], periods: int) -> list[float]:
    if not values:
        return []

    if len(values) == 1:
        return [round(values[0], 2)] * periods

    count = len(values)
    x_mean = (count - 1) / 2
    y_mean = sum(values) / count

    denominator = sum(
        (index - x_mean) ** 2
        for index in range(count)
    )

    if denominator == 0:
        slope = 0.0
    else:
        slope = sum(
            (index - x_mean) * (value - y_mean)
            for index, value in enumerate(values)
        ) / denominator

    intercept = y_mean - slope * x_mean

    return [
        round(max(0.0, intercept + slope * (count + step)), 2)
        for step in range(periods)
    ]


def forecast_store_snapshots(
    snapshots: list[StoreSnapshotDB],
    periods: int = 6,
) -> dict[str, Any]:
    if periods < 1 or periods > 36:
        raise ValueError("periods must be between 1 and 36")

    ordered = sorted(
        snapshots,
        key=lambda item: item.snapshot_date or date.min,
    )

    if not ordered:
        return {
            "status": "insufficient_data",
            "message": "No historical snapshots are available.",
            "historical_periods": 0,
            "forecast_periods": periods,
            "forecasts": {},
        }

    revenue_values = [
        float(item.total_revenue or 0)
        for item in ordered
    ]

    cost_values = [
        float(item.total_cost)
        for item in ordered
        if item.total_cost is not None
    ]

    profit_values = [
        float(item.total_profit)
        for item in ordered
        if item.total_profit is not None
    ]

    forecasts = {
        "revenue": _linear_forecast(revenue_values, periods),
        "cost": (
            _linear_forecast(cost_values, periods)
            if len(cost_values) == len(ordered)
            else None
        ),
        "profit": (
            _linear_forecast(profit_values, periods)
            if len(profit_values) == len(ordered)
            else None
        ),
    }

    return {
        "status": "success",
        "historical_periods": len(ordered),
        "forecast_periods": periods,
        "last_snapshot_date": (
            ordered[-1].snapshot_date.isoformat()
            if ordered[-1].snapshot_date
            else None
        ),
        "forecasts": forecasts,
        "method": "linear_trend",
        "disclaimer": (
            "Forecasts are estimates based on historical trends, "
            "not guaranteed outcomes."
        ),
    }


def get_business_forecast(
    db: Session,
    store_id: int,
    periods: int = 6,
) -> dict[str, Any]:
    snapshots = (
        db.query(StoreSnapshotDB)
        .filter(StoreSnapshotDB.store_id == store_id)
        .order_by(StoreSnapshotDB.snapshot_date.asc())
        .all()
    )

    result = forecast_store_snapshots(
        snapshots,
        periods=periods,
    )

    result["store_id"] = store_id
    return result
