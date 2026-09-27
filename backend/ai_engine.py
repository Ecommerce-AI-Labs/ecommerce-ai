from typing import Any


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def calculate_percentage_change(
    current: float,
    previous: float
) -> float | None:
    """Calculate percentage change between two values."""

    if previous == 0:
        if current == 0:
            return 0

        return None

    return ((current - previous) / previous) * 100


def format_money(value: float) -> str:
    """Format a number as money."""

    return f"{value:,.2f}"


# ==========================================
# MULTI-PERIOD TREND INTELLIGENCE
# ==========================================

def detect_multi_period_trend(
    snapshots: list[dict[str, Any]],
    metric: str,
    label: str,
) -> dict[str, Any] | None:
    """
    Detect a trend across three or more snapshots.

    Snapshots are expected to be ordered
    from newest to oldest.
    """

    if len(snapshots) < 3:
        return None

    values = [
        snapshot.get(metric)
        for snapshot in snapshots
    ]

    if any(value is None for value in values):
        return None

    # Reverse so we analyze
    # oldest -> newest
    values = list(reversed(values))

    increases = 0
    decreases = 0
    unchanged = 0

    for previous, current in zip(values, values[1:]):

        if current > previous:
            increases += 1

        elif current < previous:
            decreases += 1

        else:
            unchanged += 1

    total_changes = increases + decreases

    # ==========================================
    # COMPLETELY STABLE
    # ==========================================

    if total_changes == 0:

        return {
            "metric": label,
            "direction": "stable",
            "pattern": "→",
            "periods": len(values),
            "values": values,
        }

    # ==========================================
    # CONSISTENT INCREASE
    # ==========================================

    if increases == total_changes:

        return {
            "metric": label,
            "direction": "increasing",
            "pattern": "↗",
            "periods": len(values),
            "values": values,
        }

    # ==========================================
    # CONSISTENT DECREASE
    # ==========================================

    if decreases == total_changes:

        return {
            "metric": label,
            "direction": "decreasing",
            "pattern": "↘",
            "periods": len(values),
            "values": values,
        }

    # ==========================================
    # MIXED TREND
    # ==========================================

    return {
        "metric": label,
        "direction": "mixed",
        "pattern": "↗ ↘",
        "periods": len(values),
        "values": values,
    }


# ==========================================
# TREND MAGNITUDE
# ==========================================

def calculate_trend_magnitude(
    snapshots: list[dict[str, Any]],
    metric: str,
    label: str,
) -> dict[str, Any] | None:
    """
    Calculate the first-to-latest magnitude of change.

    Snapshots are expected to be ordered
    from newest to oldest.
    """

    if len(snapshots) < 2:
        return None

    values = [
        snapshot.get(metric)
        for snapshot in snapshots
    ]

    if any(value is None for value in values):
        return None

    # Because snapshots are newest -> oldest,
    # the last value is the oldest and the
    # first value is the newest.
    first_value = values[-1]
    latest_value = values[0]

    absolute_change = latest_value - first_value

    if first_value == 0:

        if latest_value == 0:
            percentage_change = 0
        else:
            percentage_change = None

    else:

        percentage_change = (
            (latest_value - first_value)
            / first_value
        ) * 100

    if latest_value > first_value:

        direction = "increased"

    elif latest_value < first_value:

        direction = "decreased"

    else:

        direction = "unchanged"

    return {
        "metric": label,
        "first_value": first_value,
        "latest_value": latest_value,
        "absolute_change": absolute_change,
        "percentage_change": percentage_change,
        "direction": direction,
        "periods": len(snapshots),
    }


def analyze_trend_magnitudes(
    snapshots: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    """
    Calculate first-to-latest magnitude for
    the main business metrics.
    """

    if len(snapshots) < 2:
        return []

    metrics = [
        ("total_revenue", "Revenue"),
        ("total_profit", "Profit"),
        ("total_orders", "Orders"),
        ("average_order_value", "Average order value"),
        ("total_cost", "Costs"),
    ]

    magnitudes = []

    for metric, label in metrics:

        magnitude = calculate_trend_magnitude(
            snapshots=snapshots,
            metric=metric,
            label=label,
        )

        if magnitude is not None:
            magnitudes.append(magnitude)

    return magnitudes


def analyze_multi_period_trends(
    snapshots: list[dict[str, Any]]
) -> dict[str, Any]:
    """
    Analyze multiple business metrics across
    three or more historical snapshots.
    """

    if len(snapshots) < 3:

        return {
            "periods_analyzed": len(snapshots),
            "trends": [],
            "signals": [],
        }

    metrics = [
        ("total_revenue", "Revenue"),
        ("total_profit", "Profit"),
        ("total_orders", "Orders"),
        ("average_order_value", "Average order value"),
        ("total_cost", "Costs"),
    ]

    trends = []

    for metric, label in metrics:

        trend = detect_multi_period_trend(
            snapshots=snapshots,
            metric=metric,
            label=label,
        )

        if trend is not None:
            trends.append(trend)

    signals = []

    for trend in trends:

        metric = trend["metric"]
        direction = trend["direction"]

        if direction == "increasing":

            signals.append(
                f"{metric} has shown a consistent "
                f"increasing trend across the "
                f"periods analyzed."
            )

        elif direction == "decreasing":

            signals.append(
                f"{metric} has shown a consistent "
                f"decreasing trend across the "
                f"periods analyzed."
            )

        elif direction == "stable":

            signals.append(
                f"{metric} has remained stable "
                f"across the periods analyzed."
            )

    return {
        "periods_analyzed": len(snapshots),
        "trends": trends,
        "signals": signals,
    }


# ==========================================
# MAIN AI INSIGHT ENGINE
# ==========================================

def generate_insights(
    store_data: dict[str, Any],
    product_data: dict[str, Any] | None = None,
    customer_data: dict[str, Any] | None = None,
    comparison_data: dict[str, Any] | None = None,
    historical_snapshots: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:

    # ==========================================
    # NORMALIZE DATA
    # ==========================================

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

    # ==========================================
    # STORE METRICS
    # ==========================================

    revenue = store_summary.get(
        "total_revenue",
        0
    )

    cost = store_summary.get(
        "total_cost",
        0
    )

    profit = store_summary.get(
        "total_profit",
        0
    )

    orders = store_summary.get(
        "total_orders",
        0
    )

    total_customers = store_summary.get(
        "total_customers",
        0
    )

    average_order_value = store_summary.get(
        "average_order_value",
        0
    )

    profit_margin = store_summary.get(
        "profit_margin_percentage",
        0
    )

    # ==========================================
    # INTERNAL COLLECTIONS
    # ==========================================

    strengths = []
    attention_items = []

    product_insights = []
    inventory_insights = []
    customer_insights = []
    trend_insights = []

    critical_items = []
    high_priority_items = []
    medium_priority_items = []

    opportunities = []
    recommendations = []

    # ==========================================
    # STORE HEALTH
    # ==========================================

    if profit > 0:

        strengths.append(
            f"Your store is currently profitable, "
            f"generating {format_money(profit)} "
            f"in total profit."
        )

    elif profit < 0:

        attention_items.append(
            f"Your store is currently operating at a "
            f"loss of {format_money(abs(profit))}."
        )

        critical_items.append(
            f"The store is currently operating at a "
            f"loss of {format_money(abs(profit))}."
        )

        recommendations.append(
            "Investigate the main drivers of the store's "
            "loss, including product costs, pricing, "
            "order volume, and operating expenses."
        )

    else:

        attention_items.append(
            "Your store is currently breaking even."
        )

        medium_priority_items.append(
            "The store is currently breaking even."
        )

        recommendations.append(
            "Monitor pricing, product costs, and order "
            "volume closely because the store is currently "
            "generating no overall profit."
        )

    # ==========================================
    # PROFIT MARGIN
    # ==========================================

    if revenue > 0:

        if profit_margin >= 40:

            strengths.append(
                f"Your current profit margin is "
                f"{profit_margin:.1f}%, indicating "
                f"strong profitability."
            )

        elif profit_margin >= 20:

            strengths.append(
                f"Your current profit margin is "
                f"{profit_margin:.1f}%."
            )

        else:

            attention_items.append(
                f"Your current profit margin is only "
                f"{profit_margin:.1f}%."
            )

            high_priority_items.append(
                f"Profit margin is currently only "
                f"{profit_margin:.1f}%."
            )

            recommendations.append(
                "Review product pricing and supplier costs "
                "because relatively small changes in costs "
                "or pricing can significantly affect profit."
            )

    # ==========================================
    # ORDERS AND AOV
    # ==========================================

    if orders > 0:

        strengths.append(
            f"The store has generated {orders} orders "
            f"with an average order value of "
            f"{format_money(average_order_value)}."
        )

    # ==========================================
    # COST ANALYSIS
    # ==========================================

    if revenue > 0:

        cost_percentage = (
            cost / revenue
        ) * 100

        if cost_percentage >= 70:

            attention_items.append(
                f"Tracked costs represent "
                f"{cost_percentage:.1f}% of revenue."
            )

            high_priority_items.append(
                f"Tracked costs are consuming "
                f"{cost_percentage:.1f}% of revenue."
            )

            recommendations.append(
                "Review supplier costs, product margins, "
                "pricing, and operating expenses."
            )

        elif cost_percentage < 50:

            strengths.append(
                f"Tracked costs currently represent "
                f"only {cost_percentage:.1f}% of revenue."
            )

    # ==========================================
    # PROFIT PER ORDER
    # ==========================================

    if orders > 0:

        profit_per_order = (
            profit / orders
        )

        strengths.append(
            f"The store is generating approximately "
            f"{format_money(profit_per_order)} "
            f"in profit per order."
        )

    # ==========================================
    # PRODUCT ANALYSIS
    # ==========================================

    if products:

        highest_profit_product = max(
            products,
            key=lambda product: product.get(
                "total_profit",
                0
            )
        )

        highest_revenue_product = max(
            products,
            key=lambda product: product.get(
                "total_revenue",
                0
            )
        )

        highest_margin_product = max(
            products,
            key=lambda product: product.get(
                "profit_margin_percentage",
                0
            )
        )

        highest_units_product = max(
            products,
            key=lambda product: product.get(
                "units_sold",
                0
            )
        )

        lowest_margin_product = min(
            products,
            key=lambda product: product.get(
                "profit_margin_percentage",
                0
            )
        )

        product_insights.append(
            f"{highest_profit_product.get('product_name')} "
            f"is generating the highest total profit at "
            f"{format_money(highest_profit_product.get('total_profit', 0))}."
        )

        product_insights.append(
            f"{highest_revenue_product.get('product_name')} "
            f"is the highest-revenue product, generating "
            f"{format_money(highest_revenue_product.get('total_revenue', 0))}."
        )

        product_insights.append(
            f"{highest_margin_product.get('product_name')} "
            f"has the highest profit margin at "
            f"{highest_margin_product.get('profit_margin_percentage', 0):.1f}%."
        )

        product_insights.append(
            f"{highest_units_product.get('product_name')} "
            f"has the highest unit sales with "
            f"{highest_units_product.get('units_sold', 0)} units sold."
        )

        if len(products) > 1:

            lowest_margin_name = (
                lowest_margin_product.get(
                    "product_name",
                    "Unknown product"
                )
            )

            lowest_margin_value = (
                lowest_margin_product.get(
                    "profit_margin_percentage",
                    0
                )
            )

            attention_items.append(
                f"{lowest_margin_name} has the lowest "
                f"product profit margin at "
                f"{lowest_margin_value:.1f}%."
            )

            high_priority_items.append(
                f"{lowest_margin_name} has the lowest "
                f"product profit margin at "
                f"{lowest_margin_value:.1f}%."
            )

            recommendations.append(
                f"Investigate the pricing, supplier cost, "
                f"and demand for {lowest_margin_name}."
            )

        # ==========================================
        # PRODUCT PERFORMANCE
        # ==========================================

        for product in products:

            product_name = product.get(
                "product_name",
                "Unknown product"
            )

            units_sold = product.get(
                "units_sold",
                0
            )

            product_revenue = product.get(
                "total_revenue",
                0
            )

            product_profit = product.get(
                "total_profit",
                0
            )

            product_margin = product.get(
                "profit_margin_percentage",
                0
            )

            if (
                product_margin >= 40
                and product_profit > 0
            ):

                product_insights.append(
                    f"{product_name} is showing strong "
                    f"profitability with a "
                    f"{product_margin:.1f}% profit margin."
                )

            if (
                units_sold > 0
                and product_profit < profit
                and product_margin < profit_margin
            ):

                recommendations.append(
                    f"Review {product_name} because it "
                    f"is contributing to sales but has a "
                    f"lower margin than the overall store."
                )

            if (
                product_revenue > 0
                and product_margin < 30
            ):

                attention_items.append(
                    f"{product_name} is generating "
                    f"{format_money(product_revenue)} "
                    f"in revenue but has a relatively "
                    f"low profit margin of "
                    f"{product_margin:.1f}%."
                )

                high_priority_items.append(
                    f"{product_name} has a relatively "
                    f"low profit margin of "
                    f"{product_margin:.1f}%."
                )

    # ==========================================
    # INVENTORY ANALYSIS
    # ==========================================

    if products:

        total_inventory_units = sum(
            product.get("current_stock", 0)
            for product in products
        )

        total_inventory_value = sum(
            product.get("inventory_value", 0)
            for product in products
        )

        if total_inventory_units > 0:

            inventory_insights.append(
                f"The store currently has "
                f"{total_inventory_units} units "
                f"of inventory remaining."
            )

            inventory_insights.append(
                f"Current inventory represents "
                f"approximately "
                f"{format_money(total_inventory_value)} "
                f"in product cost value."
            )

        for product in products:

            product_name = product.get(
                "product_name",
                "Unknown product"
            )

            current_stock = product.get(
                "current_stock",
                0
            )

            units_sold = product.get(
                "units_sold",
                0
            )

            potential_revenue = product.get(
                "potential_revenue",
                0
            )

            potential_profit = product.get(
                "potential_profit",
                0
            )

            # ======================================
            # OUT OF STOCK
            # ======================================

            if current_stock <= 0:

                attention_items.append(
                    f"{product_name} is currently out of stock."
                )

                critical_items.append(
                    f"{product_name} is currently out of stock."
                )

                recommendations.append(
                    f"Consider restocking {product_name}."
                )

            # ======================================
            # LOW STOCK
            # ======================================

            elif (
                current_stock <= 5
                and units_sold > 0
            ):

                attention_items.append(
                    f"{product_name} currently has low stock "
                    f"with only {current_stock} units remaining."
                )

                high_priority_items.append(
                    f"{product_name} currently has only "
                    f"{current_stock} units remaining."
                )

                recommendations.append(
                    f"Monitor the inventory level of "
                    f"{product_name} closely because only "
                    f"{current_stock} units remain."
                )

            # ======================================
            # HIGH SALES VS STOCK
            # ======================================

            if (
                units_sold > 0
                and current_stock > 0
            ):

                stock_to_sales_ratio = (
                    current_stock / units_sold
                )

                if stock_to_sales_ratio <= 1:

                    attention_items.append(
                        f"{product_name} has sold "
                        f"{units_sold} units while only "
                        f"{current_stock} units remain, "
                        f"indicating relatively high "
                        f"inventory pressure."
                    )

                    high_priority_items.append(
                        f"{product_name} has high inventory "
                        f"pressure because sales volume is "
                        f"high relative to remaining stock."
                    )

                    recommendations.append(
                        f"Prioritize inventory monitoring "
                        f"for {product_name} because sales "
                        f"volume is high relative to "
                        f"remaining stock."
                    )

            # ======================================
            # HIGH STOCK / LOW SALES
            # ======================================

            if (
                current_stock >= 10
                and units_sold <= 2
            ):

                attention_items.append(
                    f"{product_name} has relatively high "
                    f"remaining stock of {current_stock} units "
                    f"compared with {units_sold} units sold."
                )

                medium_priority_items.append(
                    f"{product_name} has relatively high "
                    f"inventory compared with current sales."
                )

                recommendations.append(
                    f"Review the sales performance of "
                    f"{product_name} because inventory "
                    f"levels are relatively high compared "
                    f"with current unit sales."
                )

            # ======================================
            # INVENTORY OPPORTUNITY
            # ======================================

            if (
                current_stock > 0
                and potential_profit > 0
            ):

                inventory_insights.append(
                    f"{product_name} has {current_stock} units "
                    f"remaining, representing approximately "
                    f"{format_money(potential_revenue)} "
                    f"in potential revenue and "
                    f"{format_money(potential_profit)} "
                    f"in potential profit at current pricing."
                )

                opportunities.append(
                    f"{product_name} has "
                    f"{format_money(potential_profit)} "
                    f"in potential profit remaining "
                    f"within current inventory at current pricing."
                )

    # ==========================================
    # CUSTOMER ANALYSIS
    # ==========================================

    if customers:

        highest_spending_customer = max(
            customers,
            key=lambda customer: customer.get(
                "total_spend",
                0
            )
        )

        highest_profit_customer = max(
            customers,
            key=lambda customer: customer.get(
                "total_profit",
                0
            )
        )

        highest_aov_customer = max(
            customers,
            key=lambda customer: customer.get(
                "average_order_value",
                0
            )
        )

        customer_insights.append(
            f"{highest_spending_customer.get('name')} "
            f"has the highest total customer spend at "
            f"{format_money(highest_spending_customer.get('total_spend', 0))}."
        )

        customer_insights.append(
            f"{highest_profit_customer.get('name')} "
            f"generates the highest customer profit at "
            f"{format_money(highest_profit_customer.get('total_profit', 0))}."
        )

        customer_insights.append(
            f"{highest_aov_customer.get('name')} "
            f"has the highest average order value at "
            f"{format_money(highest_aov_customer.get('average_order_value', 0))}."
        )

        returning_customers = [
            customer
            for customer in customers
            if customer.get("total_orders", 0) > 1
        ]

        one_time_customers = [
            customer
            for customer in customers
            if customer.get("total_orders", 0) == 1
        ]

        customer_insights.append(
            f"The store currently has "
            f"{len(returning_customers)} returning customers "
            f"and {len(one_time_customers)} one-time customers."
        )

        if returning_customers:

            highest_frequency_customer = max(
                returning_customers,
                key=lambda customer: customer.get(
                    "total_orders",
                    0
                )
            )

            customer_insights.append(
                f"{highest_frequency_customer.get('name')} "
                f"has placed the most orders with "
                f"{highest_frequency_customer.get('total_orders', 0)} orders."
            )

            recommendations.append(
                "Monitor returning customers closely because "
                "repeat purchases can provide an important "
                "source of ongoing revenue."
            )

        for customer in customers:

            customer_name = customer.get(
                "name",
                "Unknown customer"
            )

            customer_orders = customer.get(
                "total_orders",
                0
            )

            customer_spend = customer.get(
                "total_spend",
                0
            )

            if (
                customer_orders > 1
                and customer_spend > average_order_value
            ):

                customer_insights.append(
                    f"{customer_name} is a high-value "
                    f"returning customer with "
                    f"{customer_orders} orders and "
                    f"{format_money(customer_spend)} "
                    f"in total spend."
                )

            if customer_orders == 1:

                opportunities.append(
                    f"{customer_name} may be an opportunity "
                    f"for a repeat purchase."
                )

                recommendations.append(
                    f"Consider ways to encourage "
                    f"{customer_name} to make a repeat purchase."
                )

        # ==========================================
        # CUSTOMER CONCENTRATION
        # ==========================================

        if revenue > 0:

            top_customer_revenue_share = (
                highest_spending_customer.get(
                    "total_spend",
                    0
                ) / revenue
            ) * 100

            if top_customer_revenue_share >= 50:

                attention_items.append(
                    f"{highest_spending_customer.get('name')} "
                    f"accounts for approximately "
                    f"{top_customer_revenue_share:.1f}% "
                    f"of total store revenue."
                )

                high_priority_items.append(
                    f"A single customer accounts for "
                    f"{top_customer_revenue_share:.1f}% "
                    f"of total store revenue."
                )

                recommendations.append(
                    "Monitor customer concentration because "
                    "a large share of revenue coming from one "
                    "customer can create dependency on that customer."
                )

    # ==========================================
    # CUSTOMER COUNT
    # ==========================================

    if total_customers > 0:

        revenue_per_customer = (
            revenue / total_customers
        )

        customer_insights.append(
            f"The store currently has "
            f"{total_customers} customers, generating "
            f"approximately "
            f"{format_money(revenue_per_customer)} "
            f"in revenue per customer."
        )

    # ==========================================
    # SINGLE SNAPSHOT COMPARISON
    # ==========================================

    if comparison_data:

        changes = comparison_data.get(
            "changes",
            {}
        )

        percentage_changes = comparison_data.get(
            "percentage_changes",
            {}
        )

        revenue_change = changes.get(
            "revenue_change"
        )

        revenue_percentage = percentage_changes.get(
            "revenue_percentage_change"
        )

        cost_change = changes.get(
            "cost_change"
        )

        cost_percentage = percentage_changes.get(
            "cost_percentage_change"
        )

        profit_change = changes.get(
            "profit_change"
        )

        profit_percentage = percentage_changes.get(
            "profit_percentage_change"
        )

        orders_change = changes.get(
            "orders_change"
        )

        orders_percentage = percentage_changes.get(
            "orders_percentage_change"
        )

        aov_change = changes.get(
            "average_order_value_change"
        )

        aov_percentage = percentage_changes.get(
            "average_order_value_percentage_change"
        )

        # ==========================================
        # REVENUE TREND
        # ==========================================

        if (
            revenue_change is not None
            and revenue_percentage is not None
        ):

            if revenue_change > 0:

                trend_insights.append(
                    f"Revenue increased by "
                    f"{revenue_percentage:.1f}% "
                    f"compared with the previous snapshot."
                )

            elif revenue_change < 0:

                trend_insights.append(
                    f"Revenue decreased by "
                    f"{abs(revenue_percentage):.1f}% "
                    f"compared with the previous snapshot."
                )

        # ==========================================
        # PROFIT TREND
        # ==========================================

        if (
            profit_change is not None
            and profit_percentage is not None
        ):

            if profit_change > 0:

                trend_insights.append(
                    f"Profit increased by "
                    f"{profit_percentage:.1f}% "
                    f"compared with the previous snapshot."
                )

            elif profit_change < 0:

                trend_insights.append(
                    f"Profit decreased by "
                    f"{abs(profit_percentage):.1f}% "
                    f"compared with the previous snapshot."
                )

        # ==========================================
        # COST TREND
        # ==========================================

        if (
            cost_change is not None
            and cost_percentage is not None
        ):

            if cost_change > 0:

                trend_insights.append(
                    f"Costs increased by "
                    f"{cost_percentage:.1f}% "
                    f"compared with the previous snapshot."
                )

            elif cost_change < 0:

                trend_insights.append(
                    f"Costs decreased by "
                    f"{abs(cost_percentage):.1f}% "
                    f"compared with the previous snapshot."
                )

        # ==========================================
        # ORDER TREND
        # ==========================================

        if (
            orders_change is not None
            and orders_percentage is not None
        ):

            if orders_change > 0:

                trend_insights.append(
                    f"Orders increased by "
                    f"{orders_percentage:.1f}% "
                    f"compared with the previous snapshot."
                )

            elif orders_change < 0:

                trend_insights.append(
                    f"Orders decreased by "
                    f"{abs(orders_percentage):.1f}% "
                    f"compared with the previous snapshot."
                )

        # ==========================================
        # AOV TREND
        # ==========================================

        if (
            aov_change is not None
            and aov_percentage is not None
        ):

            if aov_change > 0:

                trend_insights.append(
                    f"Average order value increased by "
                    f"{aov_percentage:.1f}% "
                    f"compared with the previous snapshot."
                )

            elif aov_change < 0:

                trend_insights.append(
                    f"Average order value decreased by "
                    f"{abs(aov_percentage):.1f}% "
                    f"compared with the previous snapshot."
                )

        # ==========================================
        # REVENUE VS AOV
        # ==========================================

        if (
            revenue_change is not None
            and aov_change is not None
        ):

            if (
                revenue_change > 0
                and aov_change < 0
            ):

                trend_insights.append(
                    "Revenue is increasing while average "
                    "order value is decreasing. This suggests "
                    "growth is being driven more by order volume "
                    "than larger orders."
                )

                medium_priority_items.append(
                    "Revenue is growing while average "
                    "order value is declining."
                )

                recommendations.append(
                    "Investigate which products and customer "
                    "segments are driving order volume, then "
                    "test bundles or complementary products "
                    "to increase average order value."
                )

        # ==========================================
        # PROFITABILITY EFFICIENCY
        # ==========================================

        if (
            revenue_percentage is not None
            and profit_percentage is not None
            and cost_percentage is not None
        ):

            if (
                revenue_percentage > 0
                and profit_percentage > revenue_percentage
            ):

                trend_insights.append(
                    "Profit is growing faster than revenue, "
                    "which indicates improving profitability "
                    "efficiency."
                )

                opportunities.append(
                    "Profitability efficiency is improving "
                    "because profit is growing faster than revenue."
                )

                recommendations.append(
                    "Continue monitoring the factors improving "
                    "profitability because profit is currently "
                    "growing faster than revenue."
                )

            elif (
                revenue_percentage > 0
                and profit_percentage > 0
                and cost_percentage > revenue_percentage
            ):

                attention_items.append(
                    "Revenue and profit are increasing, but "
                    "costs are increasing faster than revenue."
                )

                high_priority_items.append(
                    "Costs are increasing faster than revenue."
                )

                recommendations.append(
                    "Investigate the increase in costs because "
                    "continued cost growth above revenue growth "
                    "could put pressure on future profit margins."
                )

            elif (
                revenue_percentage > 0
                and profit_percentage < 0
            ):

                attention_items.append(
                    "Revenue is increasing while profit is "
                    "declining, indicating that additional "
                    "revenue is not currently translating "
                    "into higher profitability."
                )

                high_priority_items.append(
                    "Revenue is increasing while profit is declining."
                )

                recommendations.append(
                    "Investigate rising costs, discounts, "
                    "product mix, and pricing."
                )

            elif (
                revenue_percentage < 0
                and profit_percentage < 0
            ):

                attention_items.append(
                    "Both revenue and profit have declined "
                    "compared with the previous snapshot."
                )

                high_priority_items.append(
                    "Both revenue and profit have declined "
                    "compared with the previous snapshot."
                )

                recommendations.append(
                    "Investigate changes in order volume, "
                    "product performance, pricing, and "
                    "customer activity."
                )

    # ==========================================
    # MULTI-PERIOD TREND ANALYSIS
    # ==========================================

    multi_period_analysis = analyze_multi_period_trends(
        historical_snapshots
    )

    # ==========================================
    # TREND MAGNITUDE ANALYSIS
    # ==========================================

    trend_magnitude_analysis = analyze_trend_magnitudes(
        historical_snapshots
    )

    # ==========================================
    # MULTI-PERIOD TREND INSIGHTS
    # ==========================================

    if len(historical_snapshots) >= 3:

        for trend in multi_period_analysis.get(
            "trends",
            []
        ):

            metric = trend.get(
                "metric"
            )

            direction = trend.get(
                "direction"
            )

            pattern = trend.get(
                "pattern"
            )

            periods = trend.get(
                "periods"
            )

            trend_insights.append(
                f"{metric}: {pattern} "
                f"across {periods} snapshots."
            )

            # ======================================
            # CONSISTENT REVENUE GROWTH
            # ======================================

            if (
                metric == "Revenue"
                and direction == "increasing"
            ):

                opportunities.append(
                    "Revenue has increased consistently "
                    "across multiple snapshots."
                )

                recommendations.append(
                    "Investigate which products, customers, "
                    "and order patterns are contributing to "
                    "the consistent revenue growth."
                )

            # ======================================
            # CONSISTENT PROFIT GROWTH
            # ======================================

            if (
                metric == "Profit"
                and direction == "increasing"
            ):

                opportunities.append(
                    "Profit has increased consistently "
                    "across multiple snapshots."
                )

            # ======================================
            # CONSISTENT ORDER GROWTH
            # ======================================

            if (
                metric == "Orders"
                and direction == "increasing"
            ):

                opportunities.append(
                    "Order volume has increased consistently "
                    "across multiple snapshots."
                )

                recommendations.append(
                    "Monitor inventory and fulfillment capacity "
                    "because consistent order growth can increase "
                    "pressure on available stock."
                )

            # ======================================
            # CONSISTENT AOV DECLINE
            # ======================================

            if (
                metric == "Average order value"
                and direction == "decreasing"
            ):

                attention_items.append(
                    "Average order value has declined "
                    "consistently across multiple snapshots."
                )

                high_priority_items.append(
                    "Average order value is showing a "
                    "consistent downward trend."
                )

                recommendations.append(
                    "Investigate product mix, customer behavior, "
                    "discounting, and opportunities for bundles "
                    "or complementary products to improve "
                    "average order value."
                )

            # ======================================
            # CONSISTENT COST GROWTH
            # ======================================

            if (
                metric == "Costs"
                and direction == "increasing"
            ):

                attention_items.append(
                    "Costs have increased consistently "
                    "across multiple snapshots."
                )

                recommendations.append(
                    "Monitor cost growth closely and investigate "
                    "whether supplier costs or operating expenses "
                    "are increasing faster than revenue."
                )

    # ==========================================
    # TREND MAGNITUDE INSIGHTS
    # ==========================================

    if len(historical_snapshots) >= 2:

        magnitude_map = {
            item.get("metric"): item
            for item in trend_magnitude_analysis
        }

        revenue_magnitude = magnitude_map.get(
            "Revenue"
        )

        profit_magnitude = magnitude_map.get(
            "Profit"
        )

        orders_magnitude = magnitude_map.get(
            "Orders"
        )

        aov_magnitude = magnitude_map.get(
            "Average order value"
        )

        cost_magnitude = magnitude_map.get(
            "Costs"
        )

        # ==========================================
        # REVENUE MAGNITUDE
        # ==========================================

        if revenue_magnitude:

            percentage = revenue_magnitude.get(
                "percentage_change"
            )

            absolute_change = revenue_magnitude.get(
                "absolute_change",
                0
            )

            direction = revenue_magnitude.get(
                "direction"
            )

            if percentage is not None:

                if direction == "increased":

                    trend_insights.append(
                        f"Revenue increased by "
                        f"{percentage:.1f}% "
                        f"from the earliest to the latest "
                        f"snapshot."
                    )

                elif direction == "decreased":

                    trend_insights.append(
                        f"Revenue decreased by "
                        f"{abs(percentage):.1f}% "
                        f"from the earliest to the latest "
                        f"snapshot."
                    )

            if (
                direction == "increased"
                and absolute_change > 0
            ):

                opportunities.append(
                    f"Revenue has increased by "
                    f"{format_money(absolute_change)} "
                    f"from the earliest to the latest "
                    f"snapshot."
                )

        # ==========================================
        # PROFIT MAGNITUDE
        # ==========================================

        if profit_magnitude:

            percentage = profit_magnitude.get(
                "percentage_change"
            )

            direction = profit_magnitude.get(
                "direction"
            )

            if percentage is not None:

                if direction == "increased":

                    trend_insights.append(
                        f"Profit increased by "
                        f"{percentage:.1f}% "
                        f"from the earliest to the latest "
                        f"snapshot."
                    )

                elif direction == "decreased":

                    trend_insights.append(
                        f"Profit decreased by "
                        f"{abs(percentage):.1f}% "
                        f"from the earliest to the latest "
                        f"snapshot."
                    )

        # ==========================================
        # ORDER MAGNITUDE
        # ==========================================

        if orders_magnitude:

            percentage = orders_magnitude.get(
                "percentage_change"
            )

            direction = orders_magnitude.get(
                "direction"
            )

            if percentage is not None:

                if direction == "increased":

                    trend_insights.append(
                        f"Order volume increased by "
                        f"{percentage:.1f}% "
                        f"from the earliest to the latest "
                        f"snapshot."
                    )

                elif direction == "decreased":

                    trend_insights.append(
                        f"Order volume decreased by "
                        f"{abs(percentage):.1f}% "
                        f"from the earliest to the latest "
                        f"snapshot."
                    )

        # ==========================================
        # AOV MAGNITUDE
        # ==========================================

        if aov_magnitude:

            percentage = aov_magnitude.get(
                "percentage_change"
            )

            direction = aov_magnitude.get(
                "direction"
            )

            if percentage is not None:

                if direction == "increased":

                    trend_insights.append(
                        f"Average order value increased by "
                        f"{percentage:.1f}% "
                        f"from the earliest to the latest "
                        f"snapshot."
                    )

                elif direction == "decreased":

                    trend_insights.append(
                        f"Average order value decreased by "
                        f"{abs(percentage):.1f}% "
                        f"from the earliest to the latest "
                        f"snapshot."
                    )

        # ==========================================
        # COST MAGNITUDE
        # ==========================================

        if cost_magnitude:

            percentage = cost_magnitude.get(
                "percentage_change"
            )

            direction = cost_magnitude.get(
                "direction"
            )

            if percentage is not None:

                if direction == "increased":

                    trend_insights.append(
                        f"Costs increased by "
                        f"{percentage:.1f}% "
                        f"from the earliest to the latest "
                        f"snapshot."
                    )

                elif direction == "decreased":

                    trend_insights.append(
                        f"Costs decreased by "
                        f"{abs(percentage):.1f}% "
                        f"from the earliest to the latest "
                        f"snapshot."
                    )

        # ==========================================
        # BUSINESS SIGNAL:
        # REVENUE + ORDERS + AOV
        # ==========================================

        if (
            revenue_magnitude
            and orders_magnitude
            and aov_magnitude
        ):

            revenue_change_pct = (
                revenue_magnitude.get(
                    "percentage_change"
                )
            )

            orders_change_pct = (
                orders_magnitude.get(
                    "percentage_change"
                )
            )

            aov_change_pct = (
                aov_magnitude.get(
                    "percentage_change"
                )
            )

            if (
                revenue_change_pct is not None
                and orders_change_pct is not None
                and aov_change_pct is not None
            ):

                if (
                    revenue_change_pct > 0
                    and orders_change_pct > 0
                    and aov_change_pct < 0
                ):

                    trend_insights.append(
                        f"Revenue has increased by "
                        f"{revenue_change_pct:.1f}% "
                        f"while orders increased by "
                        f"{orders_change_pct:.1f}% "
                        f"and average order value decreased by "
                        f"{abs(aov_change_pct):.1f}%. "
                        f"This suggests revenue growth is being "
                        f"driven primarily by higher order volume."
                    )

                    medium_priority_items.append(
                        "Revenue growth is being driven primarily "
                        "by higher order volume while average "
                        "order value is declining."
                    )

                    recommendations.append(
                        "Investigate ways to increase basket size "
                        "through bundles, complementary products, "
                        "cross-selling, and appropriate upselling."
                    )

        # ==========================================
        # BUSINESS SIGNAL:
        # REVENUE + PROFIT
        # ==========================================

        if (
            revenue_magnitude
            and profit_magnitude
        ):

            revenue_change_pct = (
                revenue_magnitude.get(
                    "percentage_change"
                )
            )

            profit_change_pct = (
                profit_magnitude.get(
                    "percentage_change"
                )
            )

            if (
                revenue_change_pct is not None
                and profit_change_pct is not None
            ):

                if (
                    revenue_change_pct > 0
                    and profit_change_pct > revenue_change_pct
                ):

                    opportunities.append(
                        "Profit is growing faster than revenue "
                        "across the analyzed snapshots, suggesting "
                        "improving profitability efficiency."
                    )

                elif (
                    revenue_change_pct > 0
                    and profit_change_pct < 0
                ):

                    attention_items.append(
                        "Revenue has increased across the analyzed "
                        "snapshots while profit has declined."
                    )

                    high_priority_items.append(
                        "Revenue growth is not translating into "
                        "profit growth."
                    )

                    recommendations.append(
                        "Investigate pricing, product margins, "
                        "supplier costs, discounting, and operating "
                        "expenses."
                    )

        # ==========================================
        # BUSINESS SIGNAL:
        # REVENUE + COSTS
        # ==========================================

        if (
            revenue_magnitude
            and cost_magnitude
        ):

            revenue_change_pct = (
                revenue_magnitude.get(
                    "percentage_change"
                )
            )

            cost_change_pct = (
                cost_magnitude.get(
                    "percentage_change"
                )
            )

            if (
                revenue_change_pct is not None
                and cost_change_pct is not None
            ):

                if (
                    revenue_change_pct > 0
                    and cost_change_pct > revenue_change_pct
                ):

                    attention_items.append(
                        "Costs have grown faster than revenue "
                        "across the analyzed snapshots."
                    )

                    high_priority_items.append(
                        "Cost growth is outpacing revenue growth."
                    )

                    recommendations.append(
                        "Investigate supplier pricing, operating "
                        "expenses, product margins, and other "
                        "cost drivers before cost growth puts "
                        "further pressure on profitability."
                    )

    # ==========================================
    # MULTI-PERIOD COMBINED SIGNALS
    # ==========================================

    trend_map = {
        trend.get("metric"): trend.get("direction")
        for trend in multi_period_analysis.get(
            "trends",
            []
        )
    }

    revenue_trend = trend_map.get(
        "Revenue"
    )

    profit_trend = trend_map.get(
        "Profit"
    )

    orders_trend = trend_map.get(
        "Orders"
    )

    aov_trend = trend_map.get(
        "Average order value"
    )

    cost_trend = trend_map.get(
        "Costs"
    )

    # ==========================================
    # GROWTH + AOV PRESSURE
    # ==========================================

    if (
        revenue_trend == "increasing"
        and orders_trend == "increasing"
        and aov_trend == "decreasing"
    ):

        trend_insights.append(
            "Revenue and order volume are consistently "
            "increasing while average order value is "
            "consistently decreasing."
        )

        medium_priority_items.append(
            "Growth is being driven by increasing "
            "order volume while average order value "
            "is declining."
        )

    # ==========================================
    # REVENUE GROWTH + PROFIT DECLINE
    # ==========================================

    if (
        revenue_trend == "increasing"
        and profit_trend == "decreasing"
    ):

        attention_items.append(
            "Revenue is consistently increasing while "
            "profit is consistently decreasing."
        )

        high_priority_items.append(
            "Revenue growth is not translating into "
            "profit growth."
        )

        recommendations.append(
            "Investigate product margins, supplier costs, "
            "discounting, and operating expenses because "
            "revenue growth is not currently translating "
            "into higher profit."
        )

    # ==========================================
    # REVENUE + PROFIT GROWTH
    # ==========================================

    if (
        revenue_trend == "increasing"
        and profit_trend == "increasing"
    ):

        opportunities.append(
            "Revenue and profit are both showing "
            "consistent growth across multiple snapshots."
        )

    # ==========================================
    # COSTS GROWING FASTER THAN REVENUE
    # ==========================================

    if (
        revenue_trend == "increasing"
        and cost_trend == "increasing"
        and profit_trend != "increasing"
    ):

        attention_items.append(
            "Revenue and costs are both increasing, "
            "but profit is not showing consistent growth."
        )

        high_priority_items.append(
            "Cost growth may be putting pressure "
            "on profitability."
        )

    # ==========================================
    # GENERAL OPPORTUNITY
    # ==========================================

    if revenue > 0 and orders > 0:

        opportunities.append(
            "Use product, customer, and order data together "
            "to identify opportunities to increase revenue "
            "and profitability."
        )

    # ==========================================
    # GENERAL RECOMMENDATIONS
    # ==========================================

    recommendations.append(
        "Continue tracking revenue, profitability, "
        "customer behavior, product performance, "
        "inventory levels, and order value over time."
    )

    # ==========================================
    # REMOVE DUPLICATES
    # ==========================================

    strengths = list(
        dict.fromkeys(strengths)
    )

    attention_items = list(
        dict.fromkeys(attention_items)
    )

    product_insights = list(
        dict.fromkeys(product_insights)
    )

    inventory_insights = list(
        dict.fromkeys(inventory_insights)
    )

    customer_insights = list(
        dict.fromkeys(customer_insights)
    )

    trend_insights = list(
        dict.fromkeys(trend_insights)
    )

    critical_items = list(
        dict.fromkeys(critical_items)
    )

    high_priority_items = list(
        dict.fromkeys(high_priority_items)
    )

    medium_priority_items = list(
        dict.fromkeys(medium_priority_items)
    )

    opportunities = list(
        dict.fromkeys(opportunities)
    )

    recommendations = list(
        dict.fromkeys(recommendations)
    )

    # ==========================================
    # FINAL STRUCTURED RESPONSE
    # ==========================================

    return {

        "summary": {

            "revenue":
                revenue,

            "cost":
                cost,

            "profit":
                profit,

            "orders":
                orders,

            "customers":
                total_customers,

            "average_order_value":
                average_order_value,

            "profit_margin_percentage":
                profit_margin
        },

        "store_health": {

            "strengths":
                strengths,

            "attention_items":
                attention_items
        },

        "priority_analysis": {

            "critical":
                critical_items,

            "high":
                high_priority_items,

            "medium":
                medium_priority_items
        },

        "product_analysis":
            product_insights,

        "inventory_analysis":
            inventory_insights,

        "customer_analysis":
            customer_insights,

        "trend_analysis":
            trend_insights,

        "multi_period_analysis":
            multi_period_analysis,

        "trend_magnitude_analysis":
            trend_magnitude_analysis,

        "opportunities":
            opportunities,

        "recommendations":
            recommendations
    }