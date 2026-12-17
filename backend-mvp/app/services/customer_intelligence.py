from __future__ import annotations

from typing import Any

from app.services.data_normalizer import optional_number, rows


def analyse_customers(customers: Any) -> dict[str, Any]:
    """Summarise customer value and repeat purchasing from available records."""
    records = rows(customers)
    results: list[dict[str, Any]] = []

    repeat_count = 0
    known_spend_count = 0
    spend_total = 0.0

    for item in records:
        orders = optional_number(
            item.get("orders_count", item.get("orders"))
        )
        spend = optional_number(
            item.get("total_spend", item.get("total_revenue", item.get("amount_spent")))
        )
        aov = optional_number(
            item.get("average_order_value", item.get("aov"))
        )

        if aov is None and spend is not None and orders is not None and orders > 0:
            aov = spend / orders

        is_repeat = orders > 1 if orders is not None else None

        if is_repeat:
            repeat_count += 1

        if spend is not None:
            known_spend_count += 1
            spend_total += spend

        results.append({
            "customer_id": item.get("id", item.get("customer_id")),
            "customer_name": item.get("name") or "Unknown customer",
            "orders_count": orders,
            "total_spend": spend,
            "average_order_value": aov,
            "is_repeat_customer": is_repeat,
        })

    ranked = [
        customer for customer in results
        if customer["total_spend"] is not None
    ]
    ranked.sort(key=lambda customer: customer["total_spend"], reverse=True)

    repeat_rate = (
        repeat_count / sum(1 for customer in results if customer["is_repeat_customer"] is not None) * 100
        if any(customer["is_repeat_customer"] is not None for customer in results)
        else None
    )

    return {
        "customers": results,
        "summary": {
            "customer_count": len(results),
            "customers_with_order_history": sum(
                1 for customer in results if customer["orders_count"] is not None
            ),
            "repeat_customer_count": repeat_count,
            "repeat_customer_rate_percent": repeat_rate,
            "customers_with_spend_data": known_spend_count,
            "total_customer_spend": (
                spend_total if known_spend_count == len(results) else None
            ),
            "known_customer_spend_partial": spend_total,
            "top_customers_by_known_spend": ranked[:10],
        },
        "privacy": {
            "email_addresses_included": False,
        },
    }
