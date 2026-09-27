from typing import Any


# ==========================================
# BUSINESS ANSWER ENGINE
# ==========================================

def generate_business_answers(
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

    average_order_value = store_summary.get(
        "average_order_value",
        0
    )

    answers = []

    # ==========================================
    # STORE PERFORMANCE
    # ==========================================

    answers.append({
        "category": "store_summary",
        "question": "How is the store performing?",
        "answer": (
            f"The store generated {revenue:.2f} in revenue "
            f"from {orders} orders, with {profit:.2f} in profit."
        ),
        "evidence": {
            "revenue": revenue,
            "cost": cost,
            "profit": profit,
            "orders": orders,
            "average_order_value": average_order_value,
        },
    })

    # ==========================================
    # PROFITABILITY
    # ==========================================

    if revenue > 0:

        profit_margin = (
            profit / revenue
        ) * 100

        answers.append({
            "category": "profitability",
            "question": "How profitable is the store?",
            "answer": (
                f"The store currently has a profit margin "
                f"of {profit_margin:.2f}%. "
                f"For every 100 in revenue, approximately "
                f"{profit_margin:.2f} is profit."
            ),
            "evidence": {
                "revenue": revenue,
                "profit": profit,
                "profit_margin_percentage": profit_margin,
            },
        })

    # ==========================================
    # PRODUCT ANALYSIS
    # ==========================================

    if products:

        highest_revenue_product = max(
            products,
            key=lambda product:
                product.get(
                    "total_revenue",
                    0
                )
        )

        highest_profit_product = max(
            products,
            key=lambda product:
                product.get(
                    "total_profit",
                    0
                )
        )

        highest_margin_product = max(
            products,
            key=lambda product:
                product.get(
                    "profit_margin_percentage",
                    0
                )
        )

        highest_units_product = max(
            products,
            key=lambda product:
                product.get(
                    "units_sold",
                    0
                )
        )

        revenue_product_name = (
            highest_revenue_product.get(
                "product_name"
            )
        )

        profit_product_name = (
            highest_profit_product.get(
                "product_name"
            )
        )

        margin_product_name = (
            highest_margin_product.get(
                "product_name"
            )
        )

        units_product_name = (
            highest_units_product.get(
                "product_name"
            )
        )

        if revenue_product_name == profit_product_name:

            product_answer = (
                f"{revenue_product_name} is currently "
                f"the strongest overall product by both "
                f"revenue and profit."
            )

        else:

            product_answer = (
                f"{revenue_product_name} generates the most "
                f"revenue, while {profit_product_name} "
                f"generates the most profit."
            )

        answers.append({
            "category": "products",
            "question": (
                "Which products are performing strongest?"
            ),
            "answer": (
                f"{product_answer} "
                f"{margin_product_name} has the highest "
                f"profit margin, while {units_product_name} "
                f"has the highest units sold."
            ),
            "evidence": {
                "highest_revenue_product":
                    highest_revenue_product,

                "highest_profit_product":
                    highest_profit_product,

                "highest_margin_product":
                    highest_margin_product,

                "highest_units_sold_product":
                    highest_units_product,
            },
        })

    # ==========================================
    # INVENTORY
    # ==========================================

    if products:

        lowest_stock_product = min(
            products,
            key=lambda product:
                product.get(
                    "current_stock",
                    0
                )
        )

        highest_stock_product = max(
            products,
            key=lambda product:
                product.get(
                    "current_stock",
                    0
                )
        )

        lowest_stock = lowest_stock_product.get(
            "current_stock",
            0
        )

        inventory_answer = (
            f"{lowest_stock_product.get('product_name')} "
            f"currently has the lowest inventory at "
            f"{lowest_stock} units."
        )

        if lowest_stock <= 5:

            inventory_answer += (
                " This product may deserve closer "
                "inventory monitoring because its "
                "current stock level is relatively low."
            )

        answers.append({
            "category": "inventory",
            "question": (
                "Which products need inventory attention?"
            ),
            "answer": inventory_answer,
            "evidence": {
                "lowest_stock_product":
                    lowest_stock_product,

                "highest_stock_product":
                    highest_stock_product,
            },
        })

    # ==========================================
    # CUSTOMER ANALYSIS
    # ==========================================

    if customers:

        highest_value_customer = max(
            customers,
            key=lambda customer:
                customer.get(
                    "total_revenue",
                    0
                )
        )

        highest_profit_customer = max(
            customers,
            key=lambda customer:
                customer.get(
                    "total_profit",
                    0
                )
        )

        answers.append({
            "category": "customers",
            "question": (
                "Which customers are most valuable?"
            ),
            "answer": (
                f"{highest_value_customer.get('name')} "
                f"has generated the most revenue. "
                f"{highest_profit_customer.get('name')} "
                f"has generated the most profit."
            ),
            "evidence": {
                "highest_revenue_customer":
                    highest_value_customer,

                "highest_profit_customer":
                    highest_profit_customer,
            },
        })

    # ==========================================
    # REVENUE TREND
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

        revenue_change = (
            latest_revenue -
            previous_revenue
        )

        if previous_revenue != 0:

            revenue_change_percentage = (
                revenue_change /
                previous_revenue
            ) * 100

        else:

            revenue_change_percentage = 0

        if revenue_change > 0:

            trend_description = (
                f"Revenue increased by "
                f"{revenue_change_percentage:.2f}% "
                f"between the latest two snapshots."
            )

        elif revenue_change < 0:

            trend_description = (
                f"Revenue decreased by "
                f"{abs(revenue_change_percentage):.2f}% "
                f"between the latest two snapshots."
            )

        else:

            trend_description = (
                "Revenue remained unchanged between "
                "the latest two snapshots."
            )

        answers.append({
            "category": "trends",
            "question": (
                "How has revenue changed recently?"
            ),
            "answer": trend_description,
            "evidence": {
                "latest_revenue":
                    latest_revenue,

                "previous_revenue":
                    previous_revenue,

                "change":
                    revenue_change,

                "change_percentage":
                    revenue_change_percentage,
            },
        })

    # ==========================================
    # BUSINESS OPPORTUNITY
    # ==========================================

    if products:

        highest_profit_product = max(
            products,
            key=lambda product:
                product.get(
                    "total_profit",
                    0
                )
        )

        opportunity_product = (
            highest_profit_product.get(
                "product_name"
            )
        )

        opportunity_profit = (
            highest_profit_product.get(
                "total_profit",
                0
            )
        )

        answers.append({
            "category": "opportunity",
            "question": (
                "Where is there a potential business opportunity?"
            ),
            "answer": (
                f"{opportunity_product} is currently the "
                f"largest product-level profit contributor, "
                f"generating {opportunity_profit:.2f} in profit. "
                f"Its sales and inventory performance could "
                f"be investigated further to understand "
                f"whether there is an opportunity to increase "
                f"sales while maintaining profitability."
            ),
            "evidence": {
                "product":
                    highest_profit_product,
            },
        })

    return answers