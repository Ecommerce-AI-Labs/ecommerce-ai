from __future__ import annotations

from typing import Any

from app.services.marketing_intelligence import analyse_marketing_campaigns


def _records(value: Any) -> list[dict[str, Any]]:
    if isinstance(value, list):
        return [item for item in value if isinstance(item, dict)]

    if isinstance(value, dict):
        for key in ("campaigns", "rows", "data", "results"):
            nested = value.get(key)
            if isinstance(nested, list):
                return [item for item in nested if isinstance(item, dict)]

    return []


def _first(record: dict[str, Any], *keys: str) -> Any:
    for key in keys:
        if key in record and record[key] is not None:
            return record[key]
    return None


def normalise_marketing_campaign(
    record: dict[str, Any],
    provider: str,
) -> dict[str, Any]:
    """Convert a provider campaign record into the shared analytics schema."""

    return {
        "provider": provider,
        "campaign_id": _first(record, "campaign_id", "id", "campaignId"),
        "campaign_name": _first(
            record, "campaign_name", "name", "campaignName"
        ),
        "spend": _first(
            record, "spend", "cost", "amount_spent", "ad_spend"
        ),
        "attributed_revenue": _first(
            record,
            "attributed_revenue",
            "revenue",
            "conversion_value",
            "purchase_value",
        ),
        "clicks": _first(record, "clicks", "link_clicks"),
        "impressions": _first(record, "impressions"),
        "conversions": _first(
            record, "conversions", "purchases", "results"
        ),
        "new_customers": _first(
            record, "new_customers", "newCustomers"
        ),
        "currency": _first(record, "currency", "currency_code"),
    }


def analyse_marketing_sources(
    *,
    google_analytics: Any = None,
    google_ads: Any = None,
    meta_ads: Any = None,
    currency: str | None = None,
    period: str | None = None,
) -> dict[str, Any]:
    """
    Analyse already-retrieved marketing provider records.

    Provider API fetching and credential retrieval remain the responsibility
    of the authenticated integration layer.
    """

    campaigns: list[dict[str, Any]] = []

    sources = (
        ("google_analytics", google_analytics),
        ("google_ads", google_ads),
        ("meta_ads", meta_ads),
    )

    for provider, payload in sources:
        for record in _records(payload):
            campaigns.append(
                normalise_marketing_campaign(record, provider)
            )

    result = analyse_marketing_campaigns(
        campaigns,
        currency=currency,
        period=period,
    )

    result["sources"] = {
        provider: len(_records(payload))
        for provider, payload in sources
    }

    result["integration_status"] = (
        "data_received" if campaigns else "no_campaign_data"
    )

    return result
