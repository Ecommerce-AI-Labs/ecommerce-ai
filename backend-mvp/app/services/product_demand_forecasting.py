from __future__ import annotations

from collections import defaultdict
from datetime import date, datetime, timedelta
from typing import Any


def _parse_date(value: Any) -> date | None:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        try:
            return datetime.fromisoformat(
                value.replace("Z", "+00:00")
            ).date()
        except ValueError:
            return None
    return None


def forecast_product_demand(
    sales_history: list[dict[str, Any]],
    *,
    forecast_days: int = 30,
    minimum_observations: int = 7,
) -> dict[str, Any]:
    """
    Forecast product demand using dated daily unit-sales observations.

    This is a simple average-rate baseline, not a seasonal model.
    Missing dates are treated as zero only when the caller supplies
    a complete daily observation series.
    """
    if forecast_days <= 0:
        raise ValueError("forecast_days must be positive")

    if minimum_observations < 2:
        raise ValueError("minimum_observations must be at least 2")

    grouped: dict[str, list[tuple[date, float]]] = defaultdict(list)

    for row in sales_history:
        if not isinstance(row, dict):
            continue

        product_id = row.get("product_id")
        observed_date = _parse_date(
            row.get("date", row.get("created_at"))
        )

        units = row.get("units_sold")

        if product_id is None or observed_date is None:
            continue

        if isinstance(units, bool):
            continue

        try:
            units_value = float(units)
        except (TypeError, ValueError, OverflowError):
            continue

        if units_value < 0 or not units_value < float("inf"):
            continue

        grouped[str(product_id)].append(
            (observed_date, units_value)
        )

    forecasts = []

    for product_id, observations in grouped.items():
        observations.sort(key=lambda item: item[0])

        # Combine multiple records for the same calendar day.
        daily: dict[date, float] = defaultdict(float)
        for observed_date, units in observations:
            daily[observed_date] += units

        dates = sorted(daily)
        if len(dates) < minimum_observations:
            forecasts.append({
                "product_id": product_id,
                "status": "insufficient_history",
                "observations": len(dates),
                "forecast_units": None,
            })
            continue

        first_day = dates[0]
        last_day = dates[-1]
        elapsed_days = (last_day - first_day).days + 1

        if elapsed_days < minimum_observations:
            forecasts.append({
                "product_id": product_id,
                "status": "insufficient_history",
                "observations": len(dates),
                "forecast_units": None,
            })
            continue

        # This calculation assumes the supplied history covers
        # every calendar day in its date range.
        if len(dates) != elapsed_days:
            forecasts.append({
                "product_id": product_id,
                "status": "incomplete_daily_history",
                "observations": len(dates),
                "forecast_units": None,
            })
            continue

        total_units = sum(daily.values())
        average_daily_units = total_units / elapsed_days

        forecasts.append({
            "product_id": product_id,
            "status": "baseline_estimate",
            "observations": len(dates),
            "history_start": first_day.isoformat(),
            "history_end": last_day.isoformat(),
            "average_daily_units": round(average_daily_units, 3),
            "forecast_days": forecast_days,
            "forecast_units": round(
                average_daily_units * forecast_days,
                2,
            ),
            "method": "historical_daily_average",
            "limitations": [
                "Not a seasonal forecast.",
                "Assumes historical daily demand is representative.",
                "Does not account for promotions or future stock constraints.",
            ],
        })

    return {
        "status": "completed",
        "method": "historical_daily_average",
        "products": forecasts,
    }
