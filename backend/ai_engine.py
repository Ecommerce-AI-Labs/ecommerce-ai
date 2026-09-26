def generate_insights(store_data, product_data=None, customer_data=None):
    insights = []
    recommendations = []

    summary = store_data["store_summary"]

    total_revenue = summary["total_revenue"]
    total_cost = summary["total_cost"]
    total_profit = summary["total_profit"]
    total_orders = summary["total_orders"]
    total_customers = summary["total_customers"]
    average_order_value = summary["average_order_value"]
    profit_margin = summary["profit_margin_percentage"]

    # =========================
    # STORE PROFIT ANALYSIS
    # =========================

    if total_profit > 0:
        insights.append(
            f"Your store is currently profitable, generating "
            f"{total_profit:.2f} in total profit."
        )

    elif total_profit < 0:
        insights.append(
            f"Your store is currently operating at a loss of "
            f"{abs(total_profit):.2f}."
        )

        recommendations.append(
            "Review product costs and pricing to identify the main "
            "causes of the current loss."
        )

    else:
        insights.append(
            "Your store is currently breaking even."
        )

        recommendations.append(
            "Look for ways to increase average order value or reduce "
            "costs so the store can move into positive profit."
        )

    # =========================
    # PROFIT MARGIN
    # =========================

    if profit_margin >= 50:
        insights.append(
            f"Your profit margin is {profit_margin:.1f}%, "
            "indicating strong profitability."
        )

    elif profit_margin >= 30:
        insights.append(
            f"Your profit margin is {profit_margin:.1f}%, "
            "giving the store a reasonable profitability base."
        )

        recommendations.append(
            "Look for opportunities to reduce product costs or "
            "increase prices without negatively affecting demand."
        )

    elif profit_margin > 0:
        insights.append(
            f"Your profit margin is {profit_margin:.1f}%, "
            "so there may be room to improve profitability."
        )

        recommendations.append(
            "Investigate your highest-cost products and evaluate "
            "whether pricing or supplier costs can be improved."
        )

    else:
        insights.append(
            "Your current profit margin is not positive."
        )

        recommendations.append(
            "Prioritize identifying products or expenses that are "
            "causing negative margins."
        )

    # =========================
    # ORDER ANALYSIS
    # =========================

    if total_orders > 0:
        insights.append(
            f"The store has generated {total_orders} orders "
            f"with an average order value of "
            f"{average_order_value:.2f}."
        )

        if average_order_value < 500:
            recommendations.append(
                "Consider testing bundles, cross-selling, or "
                "upselling strategies to increase average order value."
            )

    else:
        insights.append(
            "The store has not generated any orders yet."
        )

        recommendations.append(
            "Focus on acquiring the first customers and identifying "
            "which products generate the strongest demand."
        )

    # =========================
    # CUSTOMER ANALYSIS
    # =========================

    if total_customers > 0:

        revenue_per_customer = (
            total_revenue / total_customers
        )

        insights.append(
            f"The store currently has {total_customers} customers, "
            f"with approximately {revenue_per_customer:.2f} "
            "in revenue per customer."
        )

        if total_orders > total_customers:
            insights.append(
                "The number of orders is higher than the number of "
                "customers, which suggests that some customers "
                "have placed multiple orders."
            )

            recommendations.append(
                "Identify returning customers and consider loyalty "
                "offers or personalized campaigns to encourage "
                "additional purchases."
            )

    else:
        insights.append(
            "The store does not have any customers recorded yet."
        )

    # =========================
    # COST ANALYSIS
    # =========================

    if total_revenue > 0:

        cost_percentage = (
            total_cost / total_revenue
        ) * 100

        insights.append(
            f"Total costs currently represent approximately "
            f"{cost_percentage:.1f}% of revenue."
        )

        if cost_percentage > 60:
            recommendations.append(
                "Costs are consuming a large portion of revenue. "
                "Review product costs, supplier pricing, shipping, "
                "and other operating expenses."
            )

    # =========================
    # PRODUCT INTELLIGENCE
    # =========================

    if product_data:

        products = product_data.get("products", [])

        if products:

            highest_profit_product = max(
                products,
                key=lambda product: product["total_profit"]
            )

            highest_margin_product = max(
                products,
                key=lambda product: product["profit_margin_percentage"]
            )

            highest_revenue_product = max(
                products,
                key=lambda product: product["total_revenue"]
            )

            insights.append(
                f"{highest_profit_product['product_name']} is currently "
                f"generating the highest total profit at "
                f"{highest_profit_product['total_profit']:.2f}."
            )

            insights.append(
                f"{highest_margin_product['product_name']} has the "
                f"highest profit margin at "
                f"{highest_margin_product['profit_margin_percentage']:.1f}%."
            )

            insights.append(
                f"{highest_revenue_product['product_name']} is currently "
                f"the highest-revenue product, generating "
                f"{highest_revenue_product['total_revenue']:.2f}."
            )

            low_margin_products = [
                product
                for product in products
                if product["profit_margin_percentage"] < 20
            ]

            for product in low_margin_products:
                recommendations.append(
                    f"Review the pricing or costs of "
                    f"{product['product_name']}, which currently has "
                    f"a profit margin of "
                    f"{product['profit_margin_percentage']:.1f}%."
                )

    # =========================
    # PRODUCT COMPARISON INTELLIGENCE
    # =========================

    if product_data:

        products = product_data.get("products", [])

        if len(products) >= 2:

            highest_revenue_product = max(
                products,
                key=lambda product: product["total_revenue"]
            )

            highest_profit_product = max(
                products,
                key=lambda product: product["total_profit"]
            )

            highest_margin_product = max(
                products,
                key=lambda product: product["profit_margin_percentage"]
            )

            if (
                highest_revenue_product["product_name"]
                != highest_profit_product["product_name"]
            ):
                insights.append(
                    f"{highest_revenue_product['product_name']} generates "
                    f"the highest revenue, while "
                    f"{highest_profit_product['product_name']} generates "
                    f"the highest total profit. This means the product "
                    f"with the most sales revenue is not necessarily the "
                    f"product generating the most profit."
                )

            profit_difference = (
                highest_profit_product["total_profit"]
                - highest_margin_product["total_profit"]
            )

            if profit_difference > 0:
                insights.append(
                    f"{highest_profit_product['product_name']} generates "
                    f"more total profit than "
                    f"{highest_margin_product['product_name']} despite "
                    f"{highest_margin_product['product_name']} having "
                    f"the highest profit margin."
                )

            recommendations.append(
                "Compare product revenue, total profit, profit margin, "
                "and units sold together rather than relying on a single "
                "metric when evaluating product performance."
            )

    # =========================
    # CUSTOMER INTELLIGENCE
    # =========================

    if customer_data:

        customers = customer_data.get("customers", [])

        if customers:

            customers_with_orders = [
                customer
                for customer in customers
                if customer["total_orders"] > 0
            ]

            if customers_with_orders:

                highest_spending_customer = max(
                    customers_with_orders,
                    key=lambda customer: customer["total_spend"]
                )

                highest_profit_customer = max(
                    customers_with_orders,
                    key=lambda customer: customer["total_profit"]
                )

                highest_aov_customer = max(
                    customers_with_orders,
                    key=lambda customer: customer["average_order_value"]
                )

                insights.append(
                    f"{highest_spending_customer['name']} currently "
                    f"has the highest total customer spend at "
                    f"{highest_spending_customer['total_spend']:.2f}."
                )

                insights.append(
                    f"{highest_profit_customer['name']} currently "
                    f"generates the highest customer profit at "
                    f"{highest_profit_customer['total_profit']:.2f}."
                )

                insights.append(
                    f"{highest_aov_customer['name']} currently has "
                    f"the highest average order value at "
                    f"{highest_aov_customer['average_order_value']:.2f}."
                )

                returning_customers = [
                    customer
                    for customer in customers
                    if customer["total_orders"] > 1
                ]

                if returning_customers:
                    insights.append(
                        f"The store currently has "
                        f"{len(returning_customers)} returning customer"
                        f"{'s' if len(returning_customers) != 1 else ''}."
                    )

                    recommendations.append(
                        "Continue monitoring returning customers and "
                        "their purchasing behavior to understand "
                        "repeat-purchase patterns."
                    )

                one_time_customers = [
                    customer
                    for customer in customers
                    if customer["total_orders"] == 1
                ]

                if one_time_customers:
                    insights.append(
                        f"{len(one_time_customers)} customer"
                        f"{'s' if len(one_time_customers) != 1 else ''} "
                        "currently has only one recorded order."
                    )

                    recommendations.append(
                        "Analyze one-time customers to identify "
                        "opportunities to encourage repeat purchases."
                    )

    # =========================
    # GENERAL RECOMMENDATION
    # =========================

    if total_orders > 0 and total_customers > 0:
        recommendations.append(
            "Continue tracking revenue, profitability, customer "
            "behavior, product performance, and order value over time "
            "to identify meaningful trends."
        )

    return {
        "summary": {
            "revenue": total_revenue,
            "cost": total_cost,
            "profit": total_profit,
            "orders": total_orders,
            "customers": total_customers,
            "average_order_value": average_order_value,
            "profit_margin_percentage": profit_margin
        },
        "insights": insights,
        "recommendations": recommendations
    }