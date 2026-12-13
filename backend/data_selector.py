
from __future__ import annotations

from typing import Any


def _as_list(value: Any, key: str) -> list[dict[str, Any]]:
    """
    Accept either a list or a wrapped structure such as
    {"products": [...]} or {"customers": [...]}.
    """
    if isinstance(value, list):
        return value

    if isinstance(value, dict):
        nested = value.get(key, [])
        return nested if isinstance(nested, list) else []

    return []


def _as_dict(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def select_relevant_data(
    intent: str,
    store_data: dict[str, Any],
    product_data: dict[str, Any] | None = None,
    customer_data: dict[str, Any] | None = None,
    historical_snapshots: list[dict[str, Any]] | None = None,
    direction: str | None = None,
) -> dict[str, Any]:
    """
    Select only the data needed to answer a recognized business intent.

    The function accepts both the original data structures and the
    wrapped structures returned by the Shopify AI adapter.
    """

    store_data = _as_dict(store_data)
    product_data = _as_dict(product_data)
    customer_data = _as_dict(customer_data)

    historical_snapshots = (
        historical_snapshots
        if isinstance(historical_snapshots, list)
        else []
    )

    store_summary = _as_dict(
        store_data.get("store_summary", store_data)
    )

    products = _as_list(product_data, "products")
    customers = _as_list(customer_data, "customers")

    selected_data: dict[str, Any] = {}

    store_intents = {
        "store_performance",
        "store_profitability",
        "store_revenue",
        "average_order_value",
        "profit_trend",
        "revenue_trend",
        "profit_growth_product_analysis",
    }

    product_intents = {
        "product_profitability",
        "product_revenue",
        "inventory",
        "profit_trend",
        "profit_growth_product_analysis",
    }

    customer_intents = {
        "customer_value",
        "customer_count",
    }

    historical_intents = {
        "revenue_trend",
        "profit_trend",
        "profit_growth_product_analysis",
    }

    if intent in store_intents:
        selected_data["store"] = store_summary

    if intent in product_intents:
        selected_data["products"] = products

    if intent in customer_intents:
        selected_data["customers"] = customers

    if intent == "customer_count":
        total_customers = customer_data.get("total_customers")

        if total_customers is None:
            total_customers = store_summary.get(
                "total_customers",
                len(customers),
            )

        selected_data["customer_count"] = total_customers

    if intent in historical_intents:
        selected_data["historical_snapshots"] = historical_snapshots

    if intent == "inventory":
        selected_data["direction"] = direction or "lowest"

    if intent == "unknown":
        selected_data = {
            "store": store_summary,
            "products": products,
            "customers": customers,
            "historical_snapshots": historical_snapshots,
        }

    return selected_data
