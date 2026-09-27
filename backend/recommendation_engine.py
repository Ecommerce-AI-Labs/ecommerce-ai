from typing import Any


# ==========================================
# BUSINESS RECOMMENDATION ENGINE
# ==========================================

def generate_business_recommendations(
    store_data: dict[str, Any],
    product_data: dict[str, Any] | None = None,
    customer_data: dict[str, Any] | None = None,
    historical_snapshots: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:

    product_data = product_data or {}
    customer_data = customer_data or {}
    historical_snapshots = historical_snapshots or []

    products = product_data.get(
        "products",
        []
    )

    customers = customer_data.get(
        "customers",
        []
    )

    store_summary = store_data.get(
        "store_summary",
        {}
    )

    recommendations = []

    # ==========================================
    # COMBINED PRODUCT SIGNAL
    # ==========================================

    if products:

        for product in products:

            product_name = product.get(
                "product_name"
            )

            units_sold = product.get(
                "units_sold",
                0
            )

            current_stock = product.get(
                "current_stock",
                0
            )

            total_profit = product.get(
                "total_profit",
                0
            )

            profit_margin = product.get(
                "profit_margin_percentage",
                0
            )

            if (
                units_sold >= 4
                and current_stock <= 5
                and total_profit > 0
            ):

                recommendations.append({
                    "category": "product_signal",
                    "priority": "high",
                    "recommendation": (
                        f"{product_name} is showing a strong "
                        f"combination of sales activity and "
                        f"profitability while inventory is "
                        f"relatively low. Consider monitoring "
                        f"stock closely and investigating whether "
                        f"additional inventory could support "
                        f"continued sales."
                    ),
                    "reason": (
                        f"{product_name} has sold "
                        f"{units_sold} units, generated "
                        f"{total_profit:.2f} in profit, "
                        f"has a profit margin of "
                        f"{profit_margin:.2f}%, and has only "
                        f"{current_stock} units remaining."
                    ),
                    "evidence": {
                        "product_name": product_name,
                        "units_sold": units_sold,
                        "current_stock": current_stock,
                        "total_profit": total_profit,
                        "profit_margin_percentage": profit_margin,
                    },
                })

    # ==========================================
    # INVENTORY RECOMMENDATION
    # ==========================================

    if products:

        lowest_stock_product = min(
            products,
            key=lambda product: product.get(
                "current_stock",
                0
            )
        )

        lowest_stock = lowest_stock_product.get(
            "current_stock",
            0
        )

        product_signal_exists = any(
            recommendation.get("category") == "product_signal"
            and recommendation.get("evidence", {}).get("product_name")
            == lowest_stock_product.get("product_name")
            for recommendation in recommendations
        )

        if lowest_stock <= 5 and not product_signal_exists:

            recommendations.append({
                "category": "inventory",
                "priority": "high",
                "recommendation": (
                    f"Monitor "
                    f"{lowest_stock_product.get('product_name')} "
                    f"closely because only "
                    f"{lowest_stock} units remain in stock."
                ),
                "reason": (
                    "Low inventory combined with existing sales "
                    "activity may create a risk of running out "
                    "of stock."
                ),
                "evidence": {
                    "product_name":
                        lowest_stock_product.get(
                            "product_name"
                        ),
                    "current_stock":
                        lowest_stock,
                    "units_sold":
                        lowest_stock_product.get(
                            "units_sold",
                            0
                        ),
                    "total_revenue":
                        lowest_stock_product.get(
                            "total_revenue",
                            0
                        ),
                    "total_profit":
                        lowest_stock_product.get(
                            "total_profit",
                            0
                        ),
                },
            })

    # ==========================================
    # HIGH-PROFIT PRODUCT RECOMMENDATION
    # ==========================================

    if products:

        highest_profit_product = max(
            products,
            key=lambda product: product.get(
                "total_profit",
                0
            )
        )

        highest_profit = highest_profit_product.get(
            "total_profit",
            0
        )

        if highest_profit > 0:

            recommendations.append({
                "category": "product_growth",
                "priority": "medium",
                "recommendation": (
                    f"Investigate opportunities to increase "
                    f"sales of "
                    f"{highest_profit_product.get('product_name')} "
                    f"while maintaining its current profitability."
                ),
                "reason": (
                    "This product is currently the largest "
                    "product-level contributor to profit."
                ),
                "evidence": {
                    "product_name":
                        highest_profit_product.get(
                            "product_name"
                        ),
                    "total_revenue":
                        highest_profit_product.get(
                            "total_revenue",
                            0
                        ),
                    "total_profit":
                        highest_profit,
                    "profit_margin_percentage":
                        highest_profit_product.get(
                            "profit_margin_percentage",
                            0
                        ),
                    "units_sold":
                        highest_profit_product.get(
                            "units_sold",
                            0
                        ),
                    "current_stock":
                        highest_profit_product.get(
                            "current_stock",
                            0
                        ),
                },
            })

    # ==========================================
    # CUSTOMER RETENTION RECOMMENDATION
    # ==========================================

    if customers:

        one_time_customers = [
            customer
            for customer in customers
            if customer.get(
                "total_orders",
                0
            ) == 1
        ]

        if one_time_customers:

            recommendations.append({
                "category": "retention",
                "priority": "medium",
                "recommendation": (
                    f"Investigate retention opportunities for "
                    f"{len(one_time_customers)} customer(s) "
                    f"who have only purchased once."
                ),
                "reason": (
                    "Customers with only one purchase may "
                    "represent an opportunity to increase "
                    "repeat purchasing."
                ),
                "evidence": {
                    "one_time_customer_count":
                        len(one_time_customers),
                    "one_time_customers":
                        one_time_customers,
                },
            })

    # ==========================================
    # REVENUE TREND RECOMMENDATION
    # ==========================================

    if len(historical_snapshots) >= 2:

        latest = historical_snapshots[0]
        previous = historical_snapshots[1]

        latest_revenue = latest.get(
            "total_revenue",
            0
        )

        previous_revenue = previous.get(
            "total_revenue",
            0
        )

        if previous_revenue > 0:

            revenue_change_percentage = (
                (
                    latest_revenue -
                    previous_revenue
                )
                /
                previous_revenue
            ) * 100

            if revenue_change_percentage > 0:

                recommendations.append({
                    "category": "growth",
                    "priority": "medium",
                    "recommendation": (
                        "Investigate what is driving the recent "
                        "increase in revenue and whether the "
                        "growth can be sustained."
                    ),
                    "reason": (
                        f"Revenue increased by "
                        f"{revenue_change_percentage:.2f}% "
                        f"between the latest two snapshots."
                    ),
                    "evidence": {
                        "latest_revenue":
                            latest_revenue,
                        "previous_revenue":
                            previous_revenue,
                        "change_percentage":
                            revenue_change_percentage,
                    },
                })

    # ==========================================
    # STORE PERFORMANCE RECOMMENDATION
    # ==========================================

    revenue = store_summary.get(
        "total_revenue",
        0
    )

    profit = store_summary.get(
        "total_profit",
        0
    )

    if revenue > 0:

        profit_margin = (
            profit /
            revenue
        ) * 100

        if profit_margin < 20:

            recommendations.append({
                "category": "profitability",
                "priority": "high",
                "recommendation": (
                    "Investigate product costs and pricing "
                    "because the current store profit margin "
                    "is relatively low."
                ),
                "reason": (
                    f"The current store profit margin is "
                    f"{profit_margin:.2f}%."
                ),
                "evidence": {
                    "total_revenue":
                        revenue,
                    "total_profit":
                        profit,
                    "profit_margin_percentage":
                        profit_margin,
                },
            })

    # ==========================================
    # RECOMMENDATION PRIORITIZATION
    # ==========================================

    priority_order = {
        "high": 1,
        "medium": 2,
        "low": 3,
    }

    recommendations.sort(
        key=lambda recommendation: priority_order.get(
            recommendation.get("priority"),
            99
        )
    )

    return recommendations