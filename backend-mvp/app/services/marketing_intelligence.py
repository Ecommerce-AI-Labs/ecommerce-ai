from __future__ import annotations

from typing import Any


def _number(value: Any) -> float | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        result = float(value)
    except (TypeError, ValueError, OverflowError):
        return None
    if result != result or result in (float("inf"), float("-inf")):
        return None
    return result


def _sum_known(records: list[dict[str, Any]], key: str) -> dict[str, Any]:
    values = [_number(row.get(key)) for row in records]
    known = [value for value in values if value is not None]

    return {
        "total": round(sum(known), 2) if known else None,
        "known_records": len(known),
        "missing_records": len(values) - len(known),
        "complete": bool(values) and len(known) == len(values),
    }


def _ratio(numerator: dict[str, Any], denominator: dict[str, Any], *, multiplier: float = 1.0, digits: int = 2) -> float | None:
    if not numerator["complete"] or not denominator["complete"]:
        return None

    top = numerator["total"]
    bottom = denominator["total"]

    if top is None or bottom is None or bottom <= 0:
        return None

    return round((top / bottom) * multiplier, digits)


def analyse_marketing_campaigns(
    campaigns: list[dict[str, Any]],
    currency: str | None = None,
    period: str | None = None,
) -> dict[str, Any]:
    """Calculate campaign metrics without treating missing values as zero."""
    if not isinstance(campaigns, list):
        raise ValueError("campaigns must be a list")

    rows = [row for row in campaigns if isinstance(row, dict)]

    spend = _sum_known(rows, "spend")
    revenue = _sum_known(rows, "attributed_revenue")
    clicks = _sum_known(rows, "clicks")
    impressions = _sum_known(rows, "impressions")
    conversions = _sum_known(rows, "conversions")
    new_customers = _sum_known(rows, "new_customers")

    return {
        "campaign_count": len(rows),
        "currency": currency,
        "period": period,
        "metrics": {
            "spend": spend,
            "attributed_revenue": revenue,
            "roas": _ratio(revenue, spend, digits=3),
            "clicks": clicks,
            "impressions": impressions,
            "conversions": conversions,
            "new_customers": new_customers,
            "cost_per_click": _ratio(spend, clicks),
            "cost_per_acquisition": _ratio(spend, new_customers),
            "click_through_rate_percentage": _ratio(clicks, impressions, multiplier=100),
            "conversion_rate_percentage": _ratio(conversions, clicks, multiplier=100),
        },
        "limitations": [
            "ROAS uses attributed revenue supplied by the source records.",
            "ROAS is not the same as profit or overall business return.",
            "Ratios are withheld when required campaign source values are incomplete.",
            "Customer acquisition cost requires complete new-customer counts.",
            "Missing source values are not treated as zero.",
            "No cross-channel attribution is inferred.",
        ],
    }
