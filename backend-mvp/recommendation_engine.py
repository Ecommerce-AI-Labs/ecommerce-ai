from __future__ import annotations

from math import isfinite
from typing import Any


def _rows(value: Any, key: str) -> list[dict[str, Any]]:
    if isinstance(value, list):
        return [row for row in value if isinstance(row, dict)]
    if isinstance(value, dict) and isinstance(value.get(key), list):
        return [row for row in value[key] if isinstance(row, dict)]
    return []


def _number(value: Any) -> float | None:
    if value is None:
        return None
    try:
        result = float(value)
        return result if isfinite(result) else None
    except (TypeError, ValueError, OverflowError):
        return None


def generate_business_recommendations(
    store_data: dict[str, Any],
    product_data: dict[str, Any] | None = None,
    customer_data: dict[str, Any] | None = None,
    historical_snapshots: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """Generate conservative recommendations from observed, known metrics only."""
    products = _rows(product_data, "products")
    customers = _rows(customer_data, "customers")
    summary = (store_data or {}).get("store_summary", store_data or {})
    recommendations: list[dict[str, Any]] = []

    for product in products:
        stock = _number(product.get("current_stock", product.get("inventory")))
        units_sold = _number(product.get("units_sold")) or 0
        if stock is not None and stock <= 5 and units_sold > 0:
            name = product.get("product_name") or product.get("title") or "This product"
            recommendations.append({
                "category": "inventory",
                "priority": "high",
                "recommendation": f"Review replenishment timing for {name}.",
                "reason": "Recorded stock is low and the product has recorded sales.",
                "evidence": {
                    "product_name": name,
                    "current_stock": stock,
                    "units_sold": units_sold,
                },
            })

    known_profit_products = [
        product for product in products
        if _number(product.get("total_profit")) is not None
    ]
    if known_profit_products:
        top = max(known_profit_products, key=lambda row: _number(row.get("total_profit")) or 0)
        profit = _number(top.get("total_profit")) or 0
        if profit > 0:
            name = top.get("product_name") or top.get("title") or "the top profit product"
            recommendations.append({
                "category": "product_growth",
                "priority": "medium",
                "recommendation": f"Review opportunities to grow sales of {name} while monitoring its margin and stock availability.",
                "reason": "It is the highest known product-level profit contributor in the available data.",
                "evidence": {
                    "product_name": name,
                    "total_profit": profit,
                    "profit_margin_percentage": _number(top.get("profit_margin_percentage")),
                },
            })

    one_time = []
    for customer in customers:
        orders = _number(customer.get("total_orders", customer.get("orders")))
        if orders == 1:
            one_time.append(customer)
    if one_time:
        recommendations.append({
            "category": "retention",
            "priority": "medium",
            "recommendation": "Review repeat-purchase opportunities for customers with one recorded order.",
            "reason": "These customers have one recorded order in the available Shopify customer data.",
            "evidence": {"one_time_customer_count": len(one_time)},
        })

    if summary.get("total_profit") is None:
        recommendations.append({
            "category": "data_quality",
            "priority": "high",
            "recommendation": "Complete product cost data before relying on profit or margin analysis.",
            "reason": "At least some order line items do not have a known product cost.",
            "evidence": {
                "costed_line_items": summary.get("costed_line_items", 0),
                "uncosted_line_items": summary.get("uncosted_line_items", 0),
            },
        })

    return recommendations
