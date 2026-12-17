from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from app.services.data_normalizer import optional_number, rows


def _sum_known(values: list[float | None]) -> tuple[float | None, int, int]:
    known = [value for value in values if value is not None]
    if not known:
        return None, 0, len(values)
    return sum(known), len(known), len(values) - len(known)


def calculate_store_metrics(
    orders: Any,
    *,
    currency: str | None = None,
    period: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Calculate store totals while reporting incomplete source data."""
    records = rows(orders)

    revenues = [
        optional_number(
            record.get("revenue", record.get("total_price", record.get("amount")))
        )
        for record in records
    ]
    costs = [
        optional_number(record.get("cost", record.get("total_cost")))
        for record in records
    ]

    revenue, revenue_known, revenue_missing = _sum_known(revenues)
    cost, cost_known, cost_missing = _sum_known(costs)

    complete_revenue = revenue_missing == 0
    complete_cost = cost_missing == 0

    order_count = len(records)
    aov = (
        revenue / order_count
        if revenue is not None and order_count > 0 and complete_revenue
        else None
    )

    profit = (
        revenue - cost
        if revenue is not None and cost is not None
        and complete_revenue and complete_cost
        else None
    )

    margin = (
        profit / revenue * 100
        if profit is not None and revenue not in (None, 0)
        else None
    )

    return {
        "order_count": order_count,
        "revenue": revenue if complete_revenue else None,
        "revenue_known_partial": revenue,
        "revenue_records_known": revenue_known,
        "revenue_records_missing": revenue_missing,
        "cost": cost if complete_cost else None,
        "cost_known_partial": cost,
        "cost_records_known": cost_known,
        "cost_records_missing": cost_missing,
        "profit": profit,
        "profit_margin_percent": margin,
        "average_order_value": aov,
        "currency": currency,
        "period": dict(period) if period else None,
        "completeness": {
            "revenue_complete": complete_revenue,
            "cost_complete": complete_cost,
        },
    }


def calculate_product_metrics(products: Any) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []

    for product in rows(products):
        revenue = optional_number(product.get("revenue"))
        cost = optional_number(product.get("cost"))
        units = optional_number(
            product.get("quantity_sold", product.get("units_sold"))
        )
        inventory = optional_number(
            product.get("inventory", product.get("stock"))
        )

        profit = (
            revenue - cost * units
            if revenue is not None and cost is not None and units is not None
            else optional_number(product.get("profit"))
        )

        margin = (
            profit / revenue * 100
            if profit is not None and revenue not in (None, 0)
            else None
        )

        results.append({
            "product_id": product.get("id", product.get("product_id")),
            "product_name": product.get("name", product.get("title", "Unnamed product")),
            "revenue": revenue,
            "unit_cost": cost,
            "units_sold": units,
            "inventory": inventory,
            "profit": profit,
            "profit_margin_percent": margin,
            "cost_data_available": cost is not None,
            "inventory_data_available": inventory is not None,
        })

    return results


def calculate_customer_metrics(customers: Any) -> dict[str, Any]:
    records = rows(customers)
    spend_values = [
        optional_number(
            record.get("total_spend", record.get("total_revenue", record.get("amount_spent")))
        )
        for record in records
    ]

    total_spend, known, missing = _sum_known(spend_values)

    return {
        "customer_count": len(records),
        "customers_with_spend_data": known,
        "customers_missing_spend_data": missing,
        "total_customer_spend": total_spend if missing == 0 else None,
        "known_customer_spend_partial": total_spend,
        "spend_data_complete": missing == 0,
    }
