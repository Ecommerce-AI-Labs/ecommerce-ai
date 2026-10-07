from typing import Any


# ==========================================
# BUSINESS QUERY ENGINE
# ==========================================

def answer_business_question(
    intent: str,
    selected_data: dict[str, Any] | None = None,
) -> dict[str, Any]:

    selected_data = selected_data or {}

    store_summary = selected_data.get(
        "store",
        {}
    )

    products = selected_data.get(
        "products",
        []
    )

    customers = selected_data.get(
        "customers",
        []
    )

    historical_snapshots = selected_data.get(
        "historical_snapshots",
        []
    )

    # ==========================================
    # STORE REVENUE
    # ==========================================

    if intent == "store_revenue":

        revenue = store_summary.get(
            "total_revenue",
            0
        )

        orders = store_summary.get(
            "total_orders",
            0
        )

        profit = store_summary.get(
            "total_profit",
            0
        )

        return {
            "intent": intent,
            "answer": (
                f"The store has generated "
                f"{revenue:.2f} in total revenue "
                f"from {orders} orders. "
                f"Total profit is currently "
                f"{profit:.2f}."
            ),
            "evidence": {
                "total_revenue": revenue,
                "total_orders": orders,
                "total_profit": profit,
            },
        }

    # ==========================================
    # CUSTOMER COUNT
    # ==========================================

    if intent == "customer_count":

        customer_count = selected_data.get(
            "customer_count",
            0
        )

        # If the selector did not provide the count,
        # fall back to the store summary.
        if customer_count == 0:

            customer_count = store_summary.get(
                "total_customers",
                0
            )

        # If that is still unavailable, count
        # the customer records that were selected.
        if customer_count == 0 and customers:

            customer_count = len(customers)

        return {
            "intent": intent,
            "answer": (
                f"The store currently has "
                f"{customer_count} customers."
            ),
            "evidence": {
                "total_customers": customer_count,
            },
        }

    # ==========================================
    # AVERAGE ORDER VALUE
    # ==========================================

    if intent == "average_order_value":

        average_order_value = store_summary.get(
            "average_order_value",
            0
        )

        orders = store_summary.get(
            "total_orders",
            0
        )

        revenue = store_summary.get(
            "total_revenue",
            0
        )

        return {
            "intent": intent,
            "answer": (
                f"The current average order value "
                f"is {average_order_value:.2f}. "
                f"This is based on {orders} orders "
                f"and {revenue:.2f} in total revenue."
            ),
            "evidence": {
                "average_order_value":
                    average_order_value,
                "total_orders":
                    orders,
                "total_revenue":
                    revenue,
            },
        }

    # ==========================================
    # PRODUCT PROFITABILITY
    # ==========================================

    if intent == "product_profitability":

        if not products:
            return {
                "intent": intent,
                "answer": (
                    "There is not enough product data "
                    "to answer this question."
                ),
                "evidence": {},
            }

        highest_profit_product = max(
            products,
            key=lambda product: product.get(
                "total_profit",
                0
            )
        )

        return {
            "intent": intent,
            "answer": (
                f"{highest_profit_product.get('product_name')} "
                f"is currently generating the most "
                f"product-level profit, with "
                f"{highest_profit_product.get('total_profit', 0):.2f} "
                f"in profit from "
                f"{highest_profit_product.get('units_sold', 0)} "
                f"units sold. "
                f"It generated "
                f"{highest_profit_product.get('total_revenue', 0):.2f} "
                f"in revenue and has a profit margin of "
                f"{highest_profit_product.get('profit_margin_percentage', 0):.2f}%. "
                f"There are currently "
                f"{highest_profit_product.get('current_stock', 0)} "
                f"units in stock."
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
                "total_cost":
                    highest_profit_product.get(
                        "total_cost",
                        0
                    ),
                "total_profit":
                    highest_profit_product.get(
                        "total_profit",
                        0
                    ),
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
        }

    # ==========================================
    # PRODUCT REVENUE
    # ==========================================

    if intent == "product_revenue":

        if not products:
            return {
                "intent": intent,
                "answer": (
                    "There is not enough product data "
                    "to answer this question."
                ),
                "evidence": {},
            }

        highest_revenue_product = max(
            products,
            key=lambda product: product.get(
                "total_revenue",
                0
            )
        )

        return {
            "intent": intent,
            "answer": (
                f"{highest_revenue_product.get('product_name')} "
                f"is currently generating the most revenue, "
                f"with "
                f"{highest_revenue_product.get('total_revenue', 0):.2f} "
                f"in revenue from "
                f"{highest_revenue_product.get('units_sold', 0)} "
                f"units sold. "
                f"It generated "
                f"{highest_revenue_product.get('total_profit', 0):.2f} "
                f"in profit and currently has "
                f"{highest_revenue_product.get('current_stock', 0)} "
                f"units in stock."
            ),
            "evidence": {
                "product_name":
                    highest_revenue_product.get(
                        "product_name"
                    ),
                "total_revenue":
                    highest_revenue_product.get(
                        "total_revenue",
                        0
                    ),
                "total_profit":
                    highest_revenue_product.get(
                        "total_profit",
                        0
                    ),
                "units_sold":
                    highest_revenue_product.get(
                        "units_sold",
                        0
                    ),
                "current_stock":
                    highest_revenue_product.get(
                        "current_stock",
                        0
                    ),
            },
        }

    # ==========================================
    # INVENTORY
    # ==========================================

    if intent == "inventory":

        if not products:
            return {
                "intent": intent,
                "answer": (
                    "There is not enough inventory data "
                    "to answer this question."
                ),
                "evidence": {},
            }

        # The question engine adds "direction":
        # highest / lowest / default.
        #
        # However, older selected_data may not contain
        # direction, so default to lowest to preserve
        # the previous inventory behavior.

        direction = selected_data.get(
            "direction",
            "lowest"
        )

        if direction == "highest":

            selected_product = max(
                products,
                key=lambda product: product.get(
                    "current_stock",
                    0
                )
            )

            stock_description = "the highest stock level"

        else:

            selected_product = min(
                products,
                key=lambda product: product.get(
                    "current_stock",
                    0
                )
            )

            stock_description = "the lowest stock level"

        product_name = selected_product.get(
            "product_name"
        )

        current_stock = selected_product.get(
            "current_stock",
            0
        )

        units_sold = selected_product.get(
            "units_sold",
            0
        )

        total_profit = selected_product.get(
            "total_profit",
            0
        )

        return {
            "intent": intent,
            "answer": (
                f"{product_name} currently has "
                f"{stock_description}, with "
                f"{current_stock} units remaining. "
                f"It has sold {units_sold} units "
                f"and generated {total_profit:.2f} "
                f"in profit."
            ),
            "evidence": {
                "product_name":
                    product_name,
                "current_stock":
                    current_stock,
                "units_sold":
                    units_sold,
                "total_revenue":
                    selected_product.get(
                        "total_revenue",
                        0
                    ),
                "total_profit":
                    total_profit,
            },
        }

    # ==========================================
    # CUSTOMER VALUE
    # ==========================================

    if intent == "customer_value":

        if not customers:
            return {
                "intent": intent,
                "answer": (
                    "There is not enough customer data "
                    "to answer this question."
                ),
                "evidence": {},
            }

        highest_value_customer = max(
            customers,
            key=lambda customer: customer.get(
                "total_revenue",
                0
            )
        )

        return {
            "intent": intent,
            "answer": (
                f"{highest_value_customer.get('name')} "
                f"has generated the most customer revenue, "
                f"with "
                f"{highest_value_customer.get('total_revenue', 0):.2f} "
                f"in total revenue from "
                f"{highest_value_customer.get('total_orders', 0)} "
                f"orders. "
                f"Their total profit contribution is "
                f"{highest_value_customer.get('total_profit', 0):.2f}, "
                f"with an average order value of "
                f"{highest_value_customer.get('average_order_value', 0):.2f}."
            ),
            "evidence": {
                "customer_id":
                    highest_value_customer.get(
                        "customer_id"
                    ),
                "name":
                    highest_value_customer.get(
                        "name"
                    ),
                "total_revenue":
                    highest_value_customer.get(
                        "total_revenue",
                        0
                    ),
                "total_profit":
                    highest_value_customer.get(
                        "total_profit",
                        0
                    ),
                "total_orders":
                    highest_value_customer.get(
                        "total_orders",
                        0
                    ),
                "average_order_value":
                    highest_value_customer.get(
                        "average_order_value",
                        0
                    ),
            },
        }

    # ==========================================
    # STORE PROFITABILITY
    # ==========================================

    if intent == "store_profitability":

        revenue = store_summary.get(
            "total_revenue",
            0
        )

        profit = store_summary.get(
            "total_profit",
            0
        )

        profit_margin = (
            (profit / revenue) * 100
            if revenue > 0
            else 0
        )

        return {
            "intent": intent,
            "answer": (
                f"The store currently has a profit margin "
                f"of {profit_margin:.2f}%, based on "
                f"{revenue:.2f} in revenue and "
                f"{profit:.2f} in profit."
            ),
            "evidence": {
                "total_revenue":
                    revenue,
                "total_profit":
                    profit,
                "profit_margin_percentage":
                    profit_margin,
            },
        }

    # ==========================================
    # STORE PERFORMANCE
    # ==========================================

    if intent == "store_performance":

        revenue = store_summary.get(
            "total_revenue",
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

        average_order_value = store_summary.get(
            "average_order_value",
            0
        )

        return {
            "intent": intent,
            "answer": (
                f"The store has generated "
                f"{revenue:.2f} in revenue from "
                f"{orders} orders, producing "
                f"{profit:.2f} in profit. "
                f"The average order value is "
                f"{average_order_value:.2f}."
            ),
            "evidence": {
                "total_revenue":
                    revenue,
                "total_profit":
                    profit,
                "total_orders":
                    orders,
                "average_order_value":
                    average_order_value,
            },
        }

    # ==========================================
    # REVENUE TREND + REVENUE DRIVER ANALYSIS
    # ==========================================

    if intent == "revenue_trend":

        if len(historical_snapshots) < 2:
            return {
                "intent": intent,
                "answer": (
                    "There is not enough historical "
                    "snapshot data to analyze the "
                    "revenue trend and its drivers."
                ),
                "evidence": {},
            }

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

        latest_orders = latest.get(
            "total_orders",
            0
        )

        previous_orders = previous.get(
            "total_orders",
            0
        )

        latest_aov = latest.get(
            "average_order_value",
            0
        )

        previous_aov = previous.get(
            "average_order_value",
            0
        )

        revenue_change = (
            latest_revenue
            - previous_revenue
        )

        orders_change = (
            latest_orders
            - previous_orders
        )

        aov_change = (
            latest_aov
            - previous_aov
        )

        revenue_change_percentage = (
            (
                revenue_change
                / previous_revenue
            ) * 100
            if previous_revenue != 0
            else 0
        )

        order_effect = (
            orders_change
            * previous_aov
        )

        aov_effect = (
            previous_orders
            * aov_change
        )

        combined_effect = (
            orders_change
            * aov_change
        )

        if revenue_change > 0:

            trend_description = (
                f"Revenue increased by "
                f"{revenue_change_percentage:.2f}% "
                f"between the latest two snapshots. "
                f"Revenue rose from "
                f"{previous_revenue:.2f} "
                f"to "
                f"{latest_revenue:.2f}, "
                f"an increase of "
                f"{revenue_change:.2f}."
            )

        elif revenue_change < 0:

            trend_description = (
                f"Revenue decreased by "
                f"{abs(revenue_change_percentage):.2f}% "
                f"between the latest two snapshots. "
                f"Revenue fell from "
                f"{previous_revenue:.2f} "
                f"to "
                f"{latest_revenue:.2f}, "
                f"a decrease of "
                f"{abs(revenue_change):.2f}."
            )

        else:

            trend_description = (
                "Revenue remained unchanged between "
                "the latest two snapshots."
            )

        if orders_change > 0 and aov_change > 0:

            driver_description = (
                "Revenue growth was supported by both "
                "higher order volume and a higher "
                "average order value."
            )

        elif orders_change > 0 and aov_change < 0:

            driver_description = (
                "Revenue growth was supported primarily "
                "by higher order volume, while the lower "
                "average order value partially offset "
                "that growth."
            )

        elif orders_change < 0 and aov_change > 0:

            driver_description = (
                "The higher average order value helped "
                "offset the decline in order volume."
            )

        elif orders_change < 0 and aov_change < 0:

            driver_description = (
                "Both order volume and average order "
                "value decreased, putting downward "
                "pressure on revenue."
            )

        elif orders_change > 0:

            driver_description = (
                "Revenue movement was associated with "
                "higher order volume while average "
                "order value remained unchanged."
            )

        elif orders_change < 0:

            driver_description = (
                "Revenue movement was associated with "
                "lower order volume while average "
                "order value remained unchanged."
            )

        elif aov_change > 0:

            driver_description = (
                "Revenue movement was associated with "
                "a higher average order value while "
                "order volume remained unchanged."
            )

        elif aov_change < 0:

            driver_description = (
                "Revenue movement was associated with "
                "a lower average order value while "
                "order volume remained unchanged."
            )

        else:

            driver_description = (
                "Neither order volume nor average order "
                "value changed between the latest "
                "two snapshots."
            )

        driver_detail = (
            f"The calculated order-volume contribution "
            f"was {order_effect:.2f}, the calculated "
            f"average-order-value contribution was "
            f"{aov_effect:.2f}, and the combined "
            f"interaction effect was "
            f"{combined_effect:.2f}."
        )

        final_answer = (
            trend_description
            + " "
            + driver_description
            + " "
            + driver_detail
        )

        return {
            "intent": intent,
            "answer": final_answer,
            "evidence": {
                "latest_revenue":
                    latest_revenue,
                "previous_revenue":
                    previous_revenue,
                "revenue_change":
                    revenue_change,
                "revenue_change_percentage":
                    revenue_change_percentage,
                "latest_orders":
                    latest_orders,
                "previous_orders":
                    previous_orders,
                "orders_change":
                    orders_change,
                "latest_average_order_value":
                    latest_aov,
                "previous_average_order_value":
                    previous_aov,
                "average_order_value_change":
                    aov_change,
                "order_effect":
                    order_effect,
                "aov_effect":
                    aov_effect,
                "combined_effect":
                    combined_effect,
            },
        }

    # ==========================================
    # PROFIT TREND
    # ==========================================

    if intent == "profit_trend":

        if len(historical_snapshots) < 2:
            return {
                "intent": intent,
                "answer": (
                    "There is not enough historical "
                    "snapshot data to analyze the "
                    "profit trend."
                ),
                "evidence": {},
            }

        latest = historical_snapshots[0]
        previous = historical_snapshots[1]

        latest_profit = latest.get(
            "total_profit",
            0
        )

        previous_profit = previous.get(
            "total_profit",
            0
        )

        profit_change = (
            latest_profit
            - previous_profit
        )

        profit_change_percentage = (
            (profit_change / previous_profit) * 100
            if previous_profit != 0
            else 0
        )

        if profit_change > 0:

            trend_description = (
                f"Profit increased by "
                f"{profit_change_percentage:.2f}% "
                f"between the latest two snapshots, "
                f"rising from "
                f"{previous_profit:.2f} "
                f"to "
                f"{latest_profit:.2f}."
            )

        elif profit_change < 0:

            trend_description = (
                f"Profit decreased by "
                f"{abs(profit_change_percentage):.2f}% "
                f"between the latest two snapshots, "
                f"falling from "
                f"{previous_profit:.2f} "
                f"to "
                f"{latest_profit:.2f}."
            )

        else:

            trend_description = (
                "Profit remained unchanged between "
                "the latest two snapshots."
            )

        return {
            "intent": intent,
            "answer": trend_description,
            "evidence": {
                "latest_profit":
                    latest_profit,
                "previous_profit":
                    previous_profit,
                "profit_change":
                    profit_change,
                "profit_change_percentage":
                    profit_change_percentage,
            },
        }

    # ==========================================
    # PROFIT GROWTH PRODUCT ANALYSIS
    # ==========================================

    if intent == "profit_growth_product_analysis":

        if len(historical_snapshots) < 2:
            return {
                "intent": intent,
                "answer": (
                    "There is not enough historical "
                    "snapshot data to analyze profit "
                    "growth and product contribution."
                ),
                "evidence": {},
            }

        if not products:
            return {
                "intent": intent,
                "answer": (
                    "There is enough historical data to "
                    "analyze profit growth, but there is "
                    "not enough product data to identify "
                    "product-level contributors."
                ),
                "evidence": {},
            }

        latest = historical_snapshots[0]
        previous = historical_snapshots[1]

        latest_profit = latest.get(
            "total_profit",
            0
        )

        previous_profit = previous.get(
            "total_profit",
            0
        )

        profit_change = (
            latest_profit
            - previous_profit
        )

        profit_change_percentage = (
            (profit_change / previous_profit) * 100
            if previous_profit != 0
            else 0
        )

        top_product = max(
            products,
            key=lambda product: product.get(
                "total_profit",
                0
            )
        )

        return {
            "intent": intent,
            "answer": (
                f"Profit changed by "
                f"{profit_change:.2f}, from "
                f"{previous_profit:.2f} to "
                f"{latest_profit:.2f}. "
                f"{top_product.get('product_name')} "
                f"is currently the largest product-level "
                f"profit contributor, generating "
                f"{top_product.get('total_profit', 0):.2f} "
                f"in profit."
            ),
            "evidence": {
                "latest_profit":
                    latest_profit,
                "previous_profit":
                    previous_profit,
                "profit_change":
                    profit_change,
                "profit_change_percentage":
                    profit_change_percentage,
                "top_product":
                    top_product,
            },
        }

    # ==========================================
    # UNKNOWN
    # ==========================================

    return {
        "intent": intent,
        "answer": (
            "I could not determine how to answer "
            "this business question yet."
        ),
        "evidence": {},
    }