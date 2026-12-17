from __future__ import annotations

from typing import Any

from app.services.anomaly_detection import detect_metric_anomalies


def generate_automated_insights(
    analytics: dict[str, Any],
    *,
    historical_metrics: dict[str, list[Any]] | None = None,
) -> dict[str, Any]:
    """Generate concise, evidence-backed observations from calculated metrics."""
    insights: list[dict[str, Any]] = []

    store = analytics.get("store_metrics") or {}
    products = analytics.get("product_metrics") or []
    customers = analytics.get("customer_metrics") or {}

    if store.get("revenue") is not None:
        insights.append({
            "type": "metric_observation",
            "priority": "normal",
            "title": "Revenue data available",
            "message": "Revenue has been calculated from the supplied order records.",
            "evidence": {
                "revenue": store["revenue"],
                "currency": store.get("currency"),
                "order_count": store.get("order_count"),
            },
        })
    elif store.get("revenue_known_partial") is not None:
        insights.append({
            "type": "data_quality",
            "priority": "high",
            "title": "Revenue data is incomplete",
            "message": "Some order records do not contain revenue values. A complete revenue total cannot be confirmed.",
            "evidence": {
                "known_partial_revenue": store["revenue_known_partial"],
                "missing_records": store.get("revenue_records_missing"),
            },
        })

    if store.get("profit") is None and store.get("revenue") is not None:
        insights.append({
            "type": "data_quality",
            "priority": "high",
            "title": "Profit cannot yet be confirmed",
            "message": "Complete cost data is required before total profit can be calculated.",
            "evidence": {
                "cost_records_missing": store.get("cost_records_missing"),
            },
        })

    low_stock = [
        product for product in products
        if product.get("inventory") is not None
        and product["inventory"] <= 5
    ]

    for product in low_stock:
        insights.append({
            "type": "inventory",
            "priority": "high" if product["inventory"] <= 0 else "normal",
            "title": "Inventory requires attention",
            "message": f"{product.get('product_name', 'A product')} has low recorded inventory.",
            "evidence": {
                "product_id": product.get("product_id"),
                "inventory": product["inventory"],
            },
        })

    if customers.get("repeat_customer_rate_percent") is not None:
        insights.append({
            "type": "customer_observation",
            "priority": "normal",
            "title": "Repeat customer activity measured",
            "message": "A repeat-customer rate has been calculated from customer order counts.",
            "evidence": {
                "repeat_customer_rate_percent": customers["repeat_customer_rate_percent"],
                "customer_count": customers.get("customer_count"),
            },
        })

    anomaly_results = []
    for metric_name, values in (historical_metrics or {}).items():
        result = detect_metric_anomalies(
            values,
            metric_name=metric_name,
        )
        anomaly_results.append(result)

        if result.get("anomaly") is True:
            insights.append({
                "type": "historical_anomaly",
                "priority": "high",
                "title": f"Unusual {metric_name} movement",
                "message": (
                    f"The latest {metric_name} value differs from its "
                    "historical comparison baseline."
                ),
                "evidence": result,
            })

    return {
        "insights": insights,
        "summary": {
            "insight_count": len(insights),
            "high_priority_count": sum(
                1 for insight in insights if insight["priority"] == "high"
            ),
            "anomaly_count": sum(
                1 for item in anomaly_results if item.get("anomaly") is True
            ),
        },
        "anomaly_checks": anomaly_results,
        "source": "deterministic_analytics",
    }
