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

        lowest_stock_product = min(
            products,
            key=lambda product: product.get(
                "current_stock",
                0
            )
        )

        return {
            "intent": intent,
            "answer": (
                f"{lowest_stock_product.get('product_name')} "
                f"currently has the lowest stock level, "
                f"with "
                f"{lowest_stock_product.get('current_stock', 0)} "
                f"units remaining. "
                f"It has sold "
                f"{lowest_stock_product.get('units_sold', 0)} "
                f"units and generated "
                f"{lowest_stock_product.get('total_profit', 0):.2f} "
                f"in profit."
            ),
            "evidence": {
                "product_name":
                    lowest_stock_product.get(
                        "product_name"
                    ),
                "current_stock":
                    lowest_stock_product.get(
                        "current_stock",
                        0
                    ),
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

        # ==========================================
        # BASIC CHANGES
        # ==========================================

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

        # ==========================================
        # REVENUE DECOMPOSITION
        #
        # Revenue = Orders × AOV
        #
        # Order effect:
        # change in orders × previous AOV
        #
        # AOV effect:
        # previous orders × change in AOV
        #
        # Interaction:
        # change in orders × change in AOV
        # ==========================================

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

        # ==========================================
        # REVENUE TREND DESCRIPTION
        # ==========================================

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

        # ==========================================
        # REVENUE DRIVER REASONING
        # ==========================================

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

        # ==========================================
        # DRIVER DETAIL
        # ==========================================

        driver_detail = (
            f"The calculated order-volume contribution "
            f"was {order_effect:.2f}, the calculated "
            f"average-order-value contribution was "
            f"{aov_effect:.2f}, and the combined "
            f"interaction effect was "
            f"{combined_effect:.2f}."
        )

        # ==========================================
        # RETURN RESULT
        # ==========================================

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

        latest_revenue = latest.get(
            "total_revenue",
            0
        )

        previous_revenue = previous.get(
            "total_revenue",
            0
        )

        latest_cost = latest.get(
            "total_cost",
            0
        )

        previous_cost = previous.get(
            "total_cost",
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

        latest_margin = (
            (latest_profit / latest_revenue) * 100
            if latest_revenue > 0
            else 0
        )

        previous_margin = (
            (previous_profit / previous_revenue) * 100
            if previous_revenue > 0
            else 0
        )

        # ==========================================
        # CALCULATE CHANGES
        # ==========================================

        profit_change = (
            latest_profit
            - previous_profit
        )

        revenue_change = (
            latest_revenue
            - previous_revenue
        )

        cost_change = (
            latest_cost
            - previous_cost
        )

        orders_change = (
            latest_orders
            - previous_orders
        )

        aov_change = (
            latest_aov
            - previous_aov
        )

        margin_change = (
            latest_margin
            - previous_margin
        )

        # ==========================================
        # REVENUE DRIVER CALCULATION
        # ==========================================

        order_effect = (
            (latest_orders - previous_orders)
            * previous_aov
        )

        aov_effect = (
            previous_orders
            * (latest_aov - previous_aov)
        )

        combined_effect = (
            (latest_orders - previous_orders)
            * (latest_aov - previous_aov)
        )

        # ==========================================
        # PROFIT DRIVER CALCULATION
        # ==========================================

        revenue_effect_on_profit = (
            revenue_change
        )

        cost_effect_on_profit = (
            -cost_change
        )

        net_profit_driver_effect = (
            revenue_effect_on_profit
            + cost_effect_on_profit
        )

        # ==========================================
        # PRODUCT PROFIT CONTRIBUTION
        # ==========================================

        product_profit_contributions = []

        if products:

            for product in products:

                product_profit = product.get(
                    "total_profit",
                    0
                )

                product_revenue = product.get(
                    "total_revenue",
                    0
                )

                product_units = product.get(
                    "units_sold",
                    0
                )

                product_margin = product.get(
                    "profit_margin_percentage",
                    0
                )

                product_profit_contributions.append({
                    "product_name":
                        product.get(
                            "product_name"
                        ),

                    "total_profit":
                        product_profit,

                    "total_revenue":
                        product_revenue,

                    "units_sold":
                        product_units,

                    "profit_margin_percentage":
                        product_margin,
                })

            product_profit_contributions.sort(
                key=lambda product:
                    product.get(
                        "total_profit",
                        0
                    ),
                reverse=True
            )

        # ==========================================
        # TOP PRODUCT PROFIT CONTRIBUTOR
        # ==========================================

        top_product_profit_contributor = None

        if product_profit_contributions:

            top_product_profit_contributor = (
                product_profit_contributions[0]
            )

        # ==========================================
        # PRODUCT PROFIT SHARE
        # ==========================================

        total_product_profit = sum(
            product.get(
                "total_profit",
                0
            )
            for product in product_profit_contributions
        )

        if (
            top_product_profit_contributor
            and total_product_profit != 0
        ):

            top_product_profit_share = (
                top_product_profit_contributor.get(
                    "total_profit",
                    0
                )
                / total_product_profit
            ) * 100

        else:

            top_product_profit_share = 0

        # ==========================================
        # PERCENTAGE CHANGES
        # ==========================================

        profit_change_percentage = (
            (profit_change / previous_profit) * 100
            if previous_profit != 0
            else 0
        )

        revenue_change_percentage = (
            (revenue_change / previous_revenue) * 100
            if previous_revenue != 0
            else 0
        )

        cost_change_percentage = (
            (cost_change / previous_cost) * 100
            if previous_cost != 0
            else 0
        )

        # ==========================================
        # PROFIT TREND DESCRIPTION
        # ==========================================

        if profit_change > 0:

            trend_description = (
                f"Profit increased by "
                f"{profit_change_percentage:.2f}% "
                f"between the latest two snapshots, "
                f"rising from "
                f"{previous_profit:.2f} "
                f"to "
                f"{latest_profit:.2f}. "
            )

        elif profit_change < 0:

            trend_description = (
                f"Profit decreased by "
                f"{abs(profit_change_percentage):.2f}% "
                f"between the latest two snapshots, "
                f"falling from "
                f"{previous_profit:.2f} "
                f"to "
                f"{latest_profit:.2f}. "
            )

        else:

            trend_description = (
                "Profit remained unchanged between "
                "the latest two snapshots. "
            )

        # ==========================================
        # REVENUE DRIVER
        # ==========================================

        if revenue_change > 0:

            if (
                orders_change > 0
                and aov_change > 0
            ):

                revenue_driver = (
                    "Revenue growth was supported by "
                    "both more orders and a higher "
                    "average order value."
                )

            elif orders_change > 0:

                revenue_driver = (
                    "Revenue growth was primarily "
                    "supported by an increase in orders."
                )

            elif aov_change > 0:

                revenue_driver = (
                    "Revenue growth was primarily "
                    "supported by a higher average "
                    "order value."
                )

            else:

                revenue_driver = (
                    "Revenue increased, but the available "
                    "data does not show a clear order or "
                    "average-order-value driver."
                )

        elif revenue_change < 0:

            if (
                orders_change < 0
                and aov_change < 0
            ):

                revenue_driver = (
                    "Revenue declined alongside both "
                    "fewer orders and a lower average "
                    "order value."
                )

            elif orders_change < 0:

                revenue_driver = (
                    "Revenue declined mainly alongside "
                    "a decrease in orders."
                )

            elif aov_change < 0:

                revenue_driver = (
                    "Revenue declined mainly alongside "
                    "a lower average order value."
                )

            else:

                revenue_driver = (
                    "Revenue declined, but the available "
                    "data does not show a clear order or "
                    "average-order-value driver."
                )

        else:

            revenue_driver = (
                "Revenue remained unchanged."
            )

        # ==========================================
        # REVENUE DRIVER DETAIL
        # ==========================================

        if revenue_change != 0:

            revenue_driver_detail = (
                f"The estimated revenue effect from "
                f"the change in order volume was "
                f"{order_effect:.2f}. "
                f"The estimated effect from the change "
                f"in average order value was "
                f"{aov_effect:.2f}. "
                f"The combined interaction effect was "
                f"{combined_effect:.2f}."
            )

        else:

            revenue_driver_detail = (
                "There was no net revenue change to "
                "attribute between the latest two snapshots."
            )

        # ==========================================
        # PROFIT DRIVER
        # ==========================================

        if profit_change > 0:

            if (
                revenue_change > 0
                and cost_change >= 0
                and revenue_change > cost_change
            ):

                profit_driver = (
                    "Profit growth was supported by "
                    "revenue increasing faster than costs."
                )

            elif (
                revenue_change > 0
                and cost_change < 0
            ):

                profit_driver = (
                    "Profit growth was supported by "
                    "higher revenue combined with lower costs."
                )

            elif (
                cost_change < 0
                and revenue_change <= 0
            ):

                profit_driver = (
                    "Profit growth was supported by "
                    "lower costs."
                )

            else:

                profit_driver = (
                    "Profit increased, but the available "
                    "data does not identify one clear "
                    "single driver."
                )

        elif profit_change < 0:

            if (
                cost_change > 0
                and revenue_change >= 0
                and cost_change > revenue_change
            ):

                profit_driver = (
                    "Profit was pressured because costs "
                    "increased faster than revenue."
                )

            elif revenue_change < 0:

                profit_driver = (
                    "Profit was pressured by lower revenue."
                )

            else:

                profit_driver = (
                    "Profit decreased, but the available "
                    "data does not identify one clear "
                    "single driver."
                )

        else:

            profit_driver = (
                "There was no net change in profit."
            )

        # ==========================================
        # PRODUCT PROFIT EXPLANATION
        # ==========================================

        product_profit_explanation = ""

        if top_product_profit_contributor:

            top_product_name = (
                top_product_profit_contributor.get(
                    "product_name"
                )
            )

            top_product_profit = (
                top_product_profit_contributor.get(
                    "total_profit",
                    0
                )
            )

            product_profit_explanation = (
                f"At the product level, "
                f"{top_product_name} is currently "
                f"the largest contributor to total "
                f"product profit, generating "
                f"{top_product_profit:.2f}. "
                f"It represents approximately "
                f"{top_product_profit_share:.2f}% "
                f"of total product-level profit."
            )

        # ==========================================
        # MARGIN ANALYSIS
        # ==========================================

        if margin_change > 0:

            margin_explanation = (
                f"Profit margin improved from "
                f"{previous_margin:.2f}% to "
                f"{latest_margin:.2f}%."
            )

        elif margin_change < 0:

            margin_explanation = (
                f"Profit margin decreased from "
                f"{previous_margin:.2f}% to "
                f"{latest_margin:.2f}%."
            )

        else:

            margin_explanation = (
                "Profit margin remained unchanged."
            )

        # ==========================================
        # ORDER ANALYSIS
        # ==========================================

        if orders_change > 0:

            order_explanation = (
                f"Orders increased from "
                f"{previous_orders} to "
                f"{latest_orders}."
            )

        elif orders_change < 0:

            order_explanation = (
                f"Orders decreased from "
                f"{previous_orders} to "
                f"{latest_orders}."
            )

        else:

            order_explanation = (
                "The number of orders remained unchanged."
            )

        # ==========================================
        # AOV ANALYSIS
        # ==========================================

        if aov_change > 0:

            aov_explanation = (
                f"Average order value increased from "
                f"{previous_aov:.2f} to "
                f"{latest_aov:.2f}."
            )

        elif aov_change < 0:

            aov_explanation = (
                f"Average order value decreased from "
                f"{previous_aov:.2f} to "
                f"{latest_aov:.2f}."
            )

        else:

            aov_explanation = (
                "Average order value remained unchanged."
            )

        # ==========================================
        # MULTI-PERIOD SIGNAL
        # ==========================================

        multi_period_explanation = ""

        overall_profit_change = 0
        overall_revenue_change = 0
        overall_cost_change = 0

        if len(historical_snapshots) >= 3:

            first_snapshot = historical_snapshots[-1]

            first_profit = first_snapshot.get(
                "total_profit",
                0
            )

            first_revenue = first_snapshot.get(
                "total_revenue",
                0
            )

            first_cost = first_snapshot.get(
                "total_cost",
                0
            )

            if first_profit != 0:

                overall_profit_change = (
                    (
                        latest_profit
                        - first_profit
                    )
                    / first_profit
                ) * 100

                if overall_profit_change > 0:

                    multi_period_explanation = (
                        f"Across the available history, "
                        f"profit is up "
                        f"{overall_profit_change:.2f}% "
                        f"from the earliest snapshot."
                    )

                elif overall_profit_change < 0:

                    multi_period_explanation = (
                        f"Across the available history, "
                        f"profit is down "
                        f"{abs(overall_profit_change):.2f}% "
                        f"from the earliest snapshot."
                    )

            if first_revenue != 0:

                overall_revenue_change = (
                    (
                        latest_revenue
                        - first_revenue
                    )
                    / first_revenue
                ) * 100

            if first_cost != 0:

                overall_cost_change = (
                    (
                        latest_cost
                        - first_cost
                    )
                    / first_cost
                ) * 100

        # ==========================================
        # FINAL BUSINESS EXPLANATION
        # ==========================================

        final_answer = (
            trend_description
            + revenue_driver
            + " "
            + revenue_driver_detail
            + " "
            + profit_driver
        )

        if product_profit_explanation:

            final_answer += (
                " "
                + product_profit_explanation
            )

        final_answer += (
            " "
            + margin_explanation
            + " "
            + order_explanation
            + " "
            + aov_explanation
        )

        if multi_period_explanation:

            final_answer += (
                " "
                + multi_period_explanation
            )

        return {
            "intent": intent,
            "answer": final_answer,
            "evidence": {
                "latest_profit":
                    latest_profit,
                "previous_profit":
                    previous_profit,
                "profit_change":
                    profit_change,
                "profit_change_percentage":
                    profit_change_percentage,

                "latest_revenue":
                    latest_revenue,
                "previous_revenue":
                    previous_revenue,
                "revenue_change":
                    revenue_change,
                "revenue_change_percentage":
                    revenue_change_percentage,

                "latest_cost":
                    latest_cost,
                "previous_cost":
                    previous_cost,
                "cost_change":
                    cost_change,
                "cost_change_percentage":
                    cost_change_percentage,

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

                "latest_profit_margin":
                    latest_margin,
                "previous_profit_margin":
                    previous_margin,
                "profit_margin_change":
                    margin_change,

                "order_effect":
                    order_effect,
                "aov_effect":
                    aov_effect,
                "combined_effect":
                    combined_effect,

                "revenue_effect_on_profit":
                    revenue_effect_on_profit,

                "cost_effect_on_profit":
                    cost_effect_on_profit,

                "net_profit_driver_effect":
                    net_profit_driver_effect,

                "product_profit_contributions":
                    product_profit_contributions,

                "top_product_profit_contributor":
                    top_product_profit_contributor,

                "total_product_profit":
                    total_product_profit,

                "top_product_profit_share_percentage":
                    top_product_profit_share,

                "historical_snapshot_count":
                    len(historical_snapshots),

                "overall_profit_change_percentage":
                    overall_profit_change,

                "overall_revenue_change_percentage":
                    overall_revenue_change,

                "overall_cost_change_percentage":
                    overall_cost_change,
            },
        }

    # ==========================================
    # MULTI-FACTOR PROFIT GROWTH + PRODUCTS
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

        latest_revenue = latest.get(
            "total_revenue",
            0
        )

        previous_revenue = previous.get(
            "total_revenue",
            0
        )

        latest_cost = latest.get(
            "total_cost",
            0
        )

        previous_cost = previous.get(
            "total_cost",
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

        profit_change = (
            latest_profit
            - previous_profit
        )

        revenue_change = (
            latest_revenue
            - previous_revenue
        )

        cost_change = (
            latest_cost
            - previous_cost
        )

        orders_change = (
            latest_orders
            - previous_orders
        )

        aov_change = (
            latest_aov
            - previous_aov
        )

        profit_change_percentage = (
            (profit_change / previous_profit) * 100
            if previous_profit != 0
            else 0
        )

        revenue_change_percentage = (
            (revenue_change / previous_revenue) * 100
            if previous_revenue != 0
            else 0
        )

        cost_change_percentage = (
            (cost_change / previous_cost) * 100
            if previous_cost != 0
            else 0
        )

        # ==========================================
        # REVENUE DECOMPOSITION
        # ==========================================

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

        # ==========================================
        # PROFIT DECOMPOSITION
        # ==========================================

        revenue_effect_on_profit = revenue_change

        cost_effect_on_profit = -cost_change

        net_profit_driver_effect = (
            revenue_effect_on_profit
            + cost_effect_on_profit
        )

        # ==========================================
        # PRODUCT CONTRIBUTIONS
        # ==========================================

        product_profit_contributions = []

        for product in products:

            product_profit_contributions.append({
                "product_name":
                    product.get(
                        "product_name"
                    ),
                "total_profit":
                    product.get(
                        "total_profit",
                        0
                    ),
                "total_revenue":
                    product.get(
                        "total_revenue",
                        0
                    ),
                "units_sold":
                    product.get(
                        "units_sold",
                        0
                    ),
                "profit_margin_percentage":
                    product.get(
                        "profit_margin_percentage",
                        0
                    ),
            })

        product_profit_contributions.sort(
            key=lambda product:
                product.get(
                    "total_profit",
                    0
                ),
            reverse=True
        )

        top_product = (
            product_profit_contributions[0]
            if product_profit_contributions
            else None
        )

        total_product_profit = sum(
            product.get(
                "total_profit",
                0
            )
            for product in product_profit_contributions
        )

        top_product_profit_share = (
            (
                top_product.get(
                    "total_profit",
                    0
                )
                / total_product_profit
            ) * 100
            if top_product
            and total_product_profit != 0
            else 0
        )

        # ==========================================
        # GROWTH DESCRIPTION
        # ==========================================

        if profit_change > 0:

            growth_description = (
                f"Profit increased by "
                f"{profit_change_percentage:.2f}% "
                f"from {previous_profit:.2f} "
                f"to {latest_profit:.2f}."
            )

        elif profit_change < 0:

            growth_description = (
                f"Profit decreased by "
                f"{abs(profit_change_percentage):.2f}% "
                f"from {previous_profit:.2f} "
                f"to {latest_profit:.2f}."
            )

        else:

            growth_description = (
                "Profit remained unchanged between "
                "the latest two snapshots."
            )

        # ==========================================
        # REVENUE DRIVER
        # ==========================================

        if orders_change > 0 and aov_change < 0:

            revenue_driver = (
                f"Revenue increased by "
                f"{revenue_change:.2f}, primarily because "
                f"order volume increased by "
                f"{orders_change}, while average order "
                f"value decreased by "
                f"{abs(aov_change):.2f}."
            )

        elif orders_change > 0 and aov_change > 0:

            revenue_driver = (
                f"Revenue increased by "
                f"{revenue_change:.2f}, supported by both "
                f"higher order volume and higher average "
                f"order value."
            )

        elif orders_change < 0 and aov_change > 0:

            revenue_driver = (
                f"Revenue changed by "
                f"{revenue_change:.2f}, with fewer orders "
                f"partly offset by a higher average "
                f"order value."
            )

        else:

            revenue_driver = (
                f"Revenue changed by "
                f"{revenue_change:.2f} between the latest "
                f"two snapshots."
            )

        # ==========================================
        # COST / PROFIT DRIVER
        # ==========================================

        if (
            revenue_change > 0
            and revenue_change > cost_change
        ):

            profit_driver = (
                f"Revenue increased by "
                f"{revenue_change:.2f}, while costs "
                f"increased by "
                f"{cost_change:.2f}. "
                f"The calculated net profit change "
                f"was {net_profit_driver_effect:.2f}."
            )

        elif cost_change < 0:

            profit_driver = (
                f"Costs decreased by "
                f"{abs(cost_change):.2f}, supporting "
                f"the change in profit."
            )

        else:

            profit_driver = (
                "The available revenue and cost data "
                "does not identify a single product-level "
                "cause of the profit change."
            )

        # ==========================================
        # PRODUCT EXPLANATION
        # ==========================================

        if top_product:

            product_explanation = (
                f"At the product level, "
                f"{top_product.get('product_name')} "
                f"currently contributes the most total "
                f"product profit at "
                f"{top_product.get('total_profit', 0):.2f}. "
                f"This represents approximately "
                f"{top_product_profit_share:.2f}% "
                f"of total product-level profit."
            )

        else:

            product_explanation = (
                "There is not enough product-level "
                "information to identify the leading "
                "profit contributor."
            )

        # ==========================================
        # FINAL ANSWER
        # ==========================================

        final_answer = (
            growth_description
            + " "
            + revenue_driver
            + " "
            + profit_driver
            + " "
            + product_explanation
        )

        return {
            "intent": intent,
            "answer": final_answer,
            "evidence": {
                "latest_profit":
                    latest_profit,
                "previous_profit":
                    previous_profit,
                "profit_change":
                    profit_change,
                "profit_change_percentage":
                    profit_change_percentage,

                "latest_revenue":
                    latest_revenue,
                "previous_revenue":
                    previous_revenue,
                "revenue_change":
                    revenue_change,
                "revenue_change_percentage":
                    revenue_change_percentage,

                "latest_cost":
                    latest_cost,
                "previous_cost":
                    previous_cost,
                "cost_change":
                    cost_change,
                "cost_change_percentage":
                    cost_change_percentage,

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

                "revenue_effect_on_profit":
                    revenue_effect_on_profit,

                "cost_effect_on_profit":
                    cost_effect_on_profit,

                "net_profit_driver_effect":
                    net_profit_driver_effect,

                "product_profit_contributions":
                    product_profit_contributions,

                "top_product_profit_contributor":
                    top_product,

                "total_product_profit":
                    total_product_profit,

                "top_product_profit_share_percentage":
                    top_product_profit_share,

                "historical_snapshot_count":
                    len(historical_snapshots),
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