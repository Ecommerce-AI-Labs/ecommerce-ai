from __future__ import annotations

from math import isfinite
from typing import Any


def _number(value: Any) -> float | None:
    if value is None:
        return None
    try:
        result = float(value)
        return result if isfinite(result) else None
    except (TypeError, ValueError, OverflowError):
        return None


def _rows(value: Any, key: str) -> list[dict[str, Any]]:
    if isinstance(value, list):
        return [item for item in value if isinstance(item, dict)]
    if isinstance(value, dict) and isinstance(value.get(key), list):
        return [item for item in value[key] if isinstance(item, dict)]
    return []


def calculate_percentage_change(current: float, previous: float) -> float | None:
    current_number = _number(current)
    previous_number = _number(previous)
    if current_number is None or previous_number is None or previous_number == 0:
        return 0.0 if current_number == 0 and previous_number == 0 else None
    return ((current_number - previous_number) / previous_number) * 100


def format_money(value: float | None) -> str:
    number = _number(value)
    return "unavailable" if number is None else f"{number:,.2f}"


def detect_multi_period_trend(
    snapshots: list[dict[str, Any]], metric: str, label: str
) -> dict[str, Any] | None:
    if len(snapshots) < 3:
        return None
    values = [_number(item.get(metric)) for item in snapshots]
    if any(value is None for value in values):
        return None
    ordered = list(reversed(values))
    increases = sum(1 for old, new in zip(ordered, ordered[1:]) if new > old)
    decreases = sum(1 for old, new in zip(ordered, ordered[1:]) if new < old)
    if increases == 0 and decreases == 0:
        direction, pattern = "stable", "→"
    elif increases == len(ordered) - 1:
        direction, pattern = "increasing", "↗"
    elif decreases == len(ordered) - 1:
        direction, pattern = "decreasing", "↘"
    else:
        direction, pattern = "mixed", "↗ ↘"
    return {
        "metric": label,
        "direction": direction,
        "pattern": pattern,
        "periods": len(ordered),
        "values": ordered,
    }


def calculate_trend_magnitude(
    snapshots: list[dict[str, Any]], metric: str, label: str
) -> dict[str, Any] | None:
    if len(snapshots) < 2:
        return None
    values = [_number(item.get(metric)) for item in snapshots]
    if any(value is None for value in values):
        return None
    earliest, latest = values[-1], values[0]
    change = latest - earliest
    return {
        "metric": label,
        "first_value": earliest,
        "latest_value": latest,
        "absolute_change": change,
        "percentage_change": calculate_percentage_change(latest, earliest),
        "direction": "increased" if change > 0 else "decreased" if change < 0 else "unchanged",
        "periods": len(values),
    }


def analyze_trend_magnitudes(snapshots: list[dict[str, Any]]) -> list[dict[str, Any]]:
    metrics = [
        ("total_revenue", "Revenue"),
        ("total_profit", "Profit"),
        ("total_orders", "Orders"),
        ("average_order_value", "Average order value"),
        ("total_cost", "Costs"),
    ]
    return [
        result for key, label in metrics
        if (result := calculate_trend_magnitude(snapshots, key, label)) is not None
    ]


def analyze_multi_period_trends(snapshots: list[dict[str, Any]]) -> dict[str, Any]:
    metrics = [
        ("total_revenue", "Revenue"),
        ("total_profit", "Profit"),
        ("total_orders", "Orders"),
        ("average_order_value", "Average order value"),
        ("total_cost", "Costs"),
    ]
    trends = [
        result for key, label in metrics
        if (result := detect_multi_period_trend(snapshots, key, label)) is not None
    ]
    signals = [
        f"{trend['metric']} has shown a consistent {trend['direction']} trend across the periods analyzed."
        for trend in trends
        if trend["direction"] in {"increasing", "decreasing"}
    ]
    return {"periods_analyzed": len(snapshots), "trends": trends, "signals": signals}


def generate_insights(
    store_data: dict[str, Any],
    product_data: dict[str, Any] | None = None,
    customer_data: dict[str, Any] | None = None,
    comparison_data: dict[str, Any] | None = None,
    historical_snapshots: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Build evidence-led business insights without coercing unknowns to zero."""
    summary = (store_data or {}).get("store_summary", store_data or {})
    products = _rows(product_data, "products")
    customers = _rows(customer_data, "customers")
    snapshots = historical_snapshots or []

    revenue = _number(summary.get("total_revenue"))
    cost = _number(summary.get("total_cost"))
    profit = _number(summary.get("total_profit"))
    orders = _number(summary.get("total_orders"))
    customer_count = _number(summary.get("total_customers"))
    aov = _number(summary.get("average_order_value"))
    margin = _number(summary.get("profit_margin_percentage"))

    strengths: list[str] = []
    attention: list[str] = []
    critical: list[str] = []
    high: list[str] = []
    medium: list[str] = []
    product_insights: list[str] = []
    inventory_insights: list[str] = []
    customer_insights: list[str] = []
    opportunities: list[str] = []

    if profit is None:
        attention.append("Store profit is unavailable because cost data is incomplete.")
        high.append("Complete product cost data before relying on profit analysis.")
    elif profit > 0:
        strengths.append(f"The store has recorded {format_money(profit)} in profit.")
    elif profit < 0:
        attention.append(f"The store has recorded a loss of {format_money(abs(profit))}.")
        critical.append("Investigate the drivers of the recorded store loss.")
    else:
        attention.append("The store is currently at break-even based on recorded product costs.")
        medium.append("Review pricing and product costs because recorded profit is zero.")

    if margin is not None:
        if margin < 20:
            attention.append(f"Recorded profit margin is {margin:.1f}%.")
            high.append("Review pricing and supplier costs to understand margin pressure.")
        else:
            strengths.append(f"Recorded profit margin is {margin:.1f}%.")

    if revenue is not None and orders and orders > 0:
        derived_aov = aov if aov is not None else revenue / orders
        strengths.append(f"The store has recorded {int(orders)} orders and an average order value of {format_money(derived_aov)}.")

    if revenue is not None and cost is not None and revenue > 0:
        cost_share = cost / revenue * 100
        if cost_share >= 70:
            attention.append(f"Tracked product costs represent {cost_share:.1f}% of revenue.")
            high.append("Review product costs and pricing because tracked costs are a large share of revenue.")

    known_profit = [p for p in products if _number(p.get("total_profit")) is not None]
    known_revenue = [p for p in products if _number(p.get("total_revenue")) is not None]
    known_margin = [p for p in products if _number(p.get("profit_margin_percentage")) is not None]
    if known_profit:
        top = max(known_profit, key=lambda p: _number(p.get("total_profit")) or 0)
        product_insights.append(
            f"{top.get('product_name') or top.get('title') or 'A product'} is the largest known product-level profit contributor at {format_money(_number(top.get('total_profit')))}."
        )
    if known_revenue:
        top = max(known_revenue, key=lambda p: _number(p.get("total_revenue")) or 0)
        product_insights.append(
            f"{top.get('product_name') or top.get('title') or 'A product'} has the highest recorded product revenue at {format_money(_number(top.get('total_revenue')))}."
        )
    if known_margin:
        top = max(known_margin, key=lambda p: _number(p.get("profit_margin_percentage")) or 0)
        product_insights.append(
            f"{top.get('product_name') or top.get('title') or 'A product'} has the highest known product margin at {(_number(top.get('profit_margin_percentage')) or 0):.1f}%."
        )

    known_stock = [p for p in products if _number(p.get("current_stock", p.get("inventory"))) is not None]
    if known_stock:
        total_stock = sum(_number(p.get("current_stock", p.get("inventory"))) or 0 for p in known_stock)
        inventory_insights.append(f"{total_stock:g} units of stock are recorded across {len(known_stock)} products with known inventory.")
        for product in known_stock:
            stock = _number(product.get("current_stock", product.get("inventory")))
            units_sold = _number(product.get("units_sold")) or 0
            if stock is not None and stock <= 5 and units_sold > 0:
                name = product.get("product_name") or product.get("title") or "A product"
                attention.append(f"{name} has {stock:g} recorded units remaining after {units_sold:g} units sold.")
                high.append(f"Review stock availability for {name}.")
    else:
        inventory_insights.append("Inventory quantities are unavailable for the current product set.")

    if customers:
        one_time = sum(
            1 for customer in customers
            if _number(customer.get("orders", customer.get("total_orders"))) == 1
        )
        customer_insights.append(f"{len(customers)} customer records are available for analysis.")
        if one_time:
            customer_insights.append(f"{one_time} customers have one recorded order.")
            opportunities.append("Review repeat-purchase opportunities for customers with one recorded order.")

    multi_period = analyze_multi_period_trends(snapshots)
    magnitudes = analyze_trend_magnitudes(snapshots)
    trend_insights = list(multi_period["signals"])
    if not snapshots:
        trend_insights.append("Historical trend analysis is unavailable until daily snapshots accumulate.")

    if revenue is not None and revenue > 0 and orders is not None and orders > 0:
        opportunities.append("Compare product, customer and order patterns to identify the strongest observed revenue drivers.")

    recommendations = []
    # Keep the recommendation engine as the single source of recommendation rules.
    try:
        from recommendation_engine import generate_business_recommendations
        recommendations = generate_business_recommendations(
            store_data=store_data,
            product_data=product_data,
            customer_data=customer_data,
            historical_snapshots=snapshots,
        )
    except Exception:
        recommendations = []

    unique = lambda values: list(dict.fromkeys(values))
    return {
        "summary": {
            "revenue": revenue,
            "cost": cost,
            "profit": profit,
            "orders": orders,
            "customers": customer_count if customer_count is not None else len(customers) if customers else None,
            "average_order_value": aov,
            "profit_margin_percentage": margin,
        },
        "store_health": {"strengths": unique(strengths), "attention_items": unique(attention)},
        "priority_analysis": {"critical": unique(critical), "high": unique(high), "medium": unique(medium)},
        "product_analysis": unique(product_insights),
        "inventory_analysis": unique(inventory_insights),
        "customer_analysis": unique(customer_insights),
        "trend_analysis": unique(trend_insights),
        "multi_period_analysis": multi_period,
        "trend_magnitude_analysis": magnitudes,
        "opportunities": unique(opportunities),
        "recommendations": recommendations,
    }
