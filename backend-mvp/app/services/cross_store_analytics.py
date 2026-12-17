from __future__ import annotations

from typing import Any


SUPPORTED_PLATFORMS = {"shopify"}


def _number(value: Any) -> float | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if result == result and abs(result) != float("inf") else None


def _aggregate_known(values: list[Any]) -> dict[str, Any]:
    parsed = [_number(value) for value in values]
    known = [value for value in parsed if value is not None]

    return {
        "total": round(sum(known), 2) if known else None,
        "known_partial": round(sum(known), 2) if known else None,
        "records_total": len(parsed),
        "records_known": len(known),
        "records_missing": len(parsed) - len(known),
        "complete": bool(parsed) and len(known) == len(parsed),
    }


def aggregate_business_stores(
    store_results: list[dict[str, Any]],
    *,
    expected_store_count: int | None = None,
    currency: str | None = None,
) -> dict[str, Any]:
    """
    Aggregate analytics from stores already selected by an authorised
    business-level caller.

    Each item must contain:
      store_id, store_name, platform, store_summary

    Optional item fields:
      products: list of product records
      customers: list of customer records

    This service does not perform database queries or authorise store IDs.
    The calling endpoint must obtain stores through the authorised business.
    """

    included: list[dict[str, Any]] = []
    skipped: list[dict[str, Any]] = []

    for item in store_results:
        if not isinstance(item, dict):
            continue

        platform = str(item.get("platform") or "").lower()
        store_id = item.get("store_id")

        if platform not in SUPPORTED_PLATFORMS:
            skipped.append({
                "store_id": store_id,
                "reason": "unsupported_platform",
            })
            continue

        summary = item.get("store_summary")
        if not isinstance(summary, dict):
            skipped.append({
                "store_id": store_id,
                "reason": "missing_store_summary",
            })
            continue

        included.append(item)

    summaries = [item["store_summary"] for item in included]

    revenue = _aggregate_known(
        [summary.get("total_revenue") for summary in summaries]
    )
    costs = _aggregate_known(
        [summary.get("total_cost") for summary in summaries]
    )
    orders = _aggregate_known(
        [summary.get("total_orders") for summary in summaries]
    )

    revenue_complete = revenue["complete"]
    costs_complete = costs["complete"]

    total_revenue = revenue["total"] if revenue_complete else None
    total_cost = costs["total"] if costs_complete else None

    total_profit = (
        round(total_revenue - total_cost, 2)
        if total_revenue is not None and total_cost is not None
        else None
    )

    order_count = (
        int(orders["total"])
        if orders["complete"] and orders["total"] is not None
        else None
    )

    average_order_value = (
        round(total_revenue / order_count, 2)
        if total_revenue is not None and order_count
        else None
    )

    products: list[dict[str, Any]] = []
    customers: list[dict[str, Any]] = []

    for item in included:
        store_id = item.get("store_id")
        store_name = item.get("store_name")

        product_payload = item.get("products") or {}
        product_rows = (
            product_payload.get("products", [])
            if isinstance(product_payload, dict)
            else product_payload
        )

        if isinstance(product_rows, list):
            for product in product_rows:
                if isinstance(product, dict):
                    products.append({
                        **product,
                        "store_id": store_id,
                        "store_name": store_name,
                    })

        customer_payload = item.get("customers") or {}
        customer_rows = (
            customer_payload.get("customers", [])
            if isinstance(customer_payload, dict)
            else customer_payload
        )

        if isinstance(customer_rows, list):
            for customer in customer_rows:
                if isinstance(customer, dict):
                    customers.append({
                        **customer,
                        "store_id": store_id,
                        "store_name": store_name,
                    })

    included_count = len(included)
    expected_count = (
        expected_store_count
        if expected_store_count is not None
        else len(store_results)
    )

    return {
        "status": "completed" if included else "insufficient_data",
        "currency": currency,
        "store_count": included_count,
        "expected_store_count": expected_count,
        "stores_skipped": skipped,
        "store_summaries": [
            {
                "store_id": item.get("store_id"),
                "store_name": item.get("store_name"),
                "platform": item.get("platform"),
                "summary": item["store_summary"],
            }
            for item in included
        ],
        "metrics": {
            "total_revenue": total_revenue,
            "known_revenue_partial": revenue["known_partial"],
            "total_cost": total_cost,
            "known_cost_partial": costs["known_partial"],
            "total_profit": total_profit,
            "total_orders": order_count,
            "average_order_value": average_order_value,
        },
        "products": products,
        "customers": customers,
        "data_quality": {
            "revenue": revenue,
            "cost": costs,
            "orders": orders,
            "cost_data_complete": costs_complete,
            "all_expected_stores_included": (
                included_count == expected_count and not skipped
            ),
            "customer_records_are_store_scoped": True,
            "customer_deduplication_performed": False,
        },
    }
