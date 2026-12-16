
from typing import Any


def _number(value: Any, default: float = 0.0) -> float:
    """Convert a value to a number without treating None as valid data."""
    if value is None:
        return default
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _optional_number(value: Any) -> float | None:
    """Return None when a financial value is unknown."""
    if value is None:
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _money(value: Any) -> str:
    number = _optional_number(value)
    return "unavailable" if number is None else f"{number:.2f}"


def _customer_orders(customer: dict[str, Any]) -> int:
    return int(
        _number(
            customer.get(
                "total_orders",
                customer.get("orders", 0),
            )
        )
    )


def _not_enough(intent: str, message: str) -> dict[str, Any]:
    return {
        "intent": intent,
        "answer": message,
        "evidence": {},
    }


def answer_business_question(
    intent: str,
    selected_data: dict[str, Any] | None = None,
) -> dict[str, Any]:

    selected_data = selected_data or {}

    # Support both the older "store" key and the newer
    # Shopify adapter's "store_summary" structure.
    store_summary = selected_data.get("store") or {}
    if not store_summary:
        store_summary = selected_data.get("store_summary") or {}

    products = selected_data.get("products") or []
    customers = selected_data.get("customers") or []
    historical_snapshots = selected_data.get("historical_snapshots") or []

    # Some callers pass product_data={"products": [...]}
    # and customer_data={"customers": [...]}.
    if isinstance(products, dict):
        products = products.get("products") or []
    if isinstance(customers, dict):
        customers = customers.get("customers") or []

    # STORE REVENUE
    if intent == "store_revenue":
        revenue = _optional_number(store_summary.get("total_revenue"))
        orders = int(_number(store_summary.get("total_orders")))
        profit = _optional_number(store_summary.get("total_profit"))

        answer = (
            f"The store has generated {_money(revenue)} in total revenue "
            f"from {orders} orders. "
        )
        answer += (
            f"Total profit is {_money(profit)}."
            if profit is not None
            else "Total profit is unavailable because cost data is incomplete."
        )

        return {
            "intent": intent,
            "answer": answer,
            "evidence": {
                "total_revenue": revenue,
                "total_orders": orders,
                "total_profit": profit,
            },
        }

    # CUSTOMER COUNT
    if intent == "customer_count":
        customer_count = selected_data.get("customer_count")
        if customer_count is None:
            customer_count = store_summary.get("total_customers")
        if customer_count is None:
            customer_count = len(customers)

        customer_count = int(_number(customer_count))

        return {
            "intent": intent,
            "answer": f"The store currently has {customer_count} customers.",
            "evidence": {"total_customers": customer_count},
        }

    # AVERAGE ORDER VALUE
    if intent == "average_order_value":
        average_order_value = _optional_number(
            store_summary.get("average_order_value")
        )
        orders = int(_number(store_summary.get("total_orders")))
        revenue = _optional_number(store_summary.get("total_revenue"))

        if average_order_value is None and revenue is not None and orders > 0:
            average_order_value = revenue / orders

        return {
            "intent": intent,
            "answer": (
                f"The current average order value is {_money(average_order_value)}. "
                f"This is based on {orders} orders and {_money(revenue)} in total revenue."
            ),
            "evidence": {
                "average_order_value": average_order_value,
                "total_orders": orders,
                "total_revenue": revenue,
            },
        }

    # PRODUCT PROFITABILITY
    if intent in {"product_profitability", "profit_growth_product_analysis"}:
        products_with_profit = [
            product for product in products
            if _optional_number(product.get("total_profit")) is not None
        ]

        if not products:
            return _not_enough(
                intent,
                "There is not enough product data to answer this question.",
            )

        if not products_with_profit:
            return _not_enough(
                intent,
                "Product sales data is available, but product cost data is incomplete. "
                "I cannot reliably identify the most profitable product.",
            )

        top_product = max(
            products_with_profit,
            key=lambda product: _number(product.get("total_profit")),
        )

        product_name = top_product.get("product_name") or top_product.get("title") or "The selected product"
        profit = _optional_number(top_product.get("total_profit"))
        revenue = _optional_number(top_product.get("total_revenue"))
        cost = _optional_number(top_product.get("total_cost"))
        margin = _optional_number(top_product.get("profit_margin_percentage"))
        units_sold = int(_number(top_product.get("units_sold")))
        stock = top_product.get("current_stock")

        if intent == "profit_growth_product_analysis":
            if len(historical_snapshots) < 2:
                return _not_enough(
                    intent,
                    "There is not enough historical snapshot data to analyze profit growth.",
                )

            latest_profit = _optional_number(
                historical_snapshots[0].get("total_profit")
            )
            previous_profit = _optional_number(
                historical_snapshots[1].get("total_profit")
            )

            if latest_profit is None or previous_profit is None:
                return _not_enough(
                    intent,
                    "Historical profit data is incomplete, so profit growth cannot be calculated reliably.",
                )

            change = latest_profit - previous_profit
            percentage = (
                (change / previous_profit) * 100
                if previous_profit != 0
                else None
            )

            percentage_text = (
                f" ({percentage:.2f}%)" if percentage is not None
                else " (percentage change unavailable because previous profit was zero)"
            )

            return {
                "intent": intent,
                "answer": (
                    f"Store profit changed by {change:.2f}{percentage_text}, "
                    f"from {previous_profit:.2f} to {latest_profit:.2f}. "
                    f"{product_name} is currently the largest product-level "
                    f"profit contributor among products with known costs, "
                    f"generating {profit:.2f} in profit."
                ),
                "evidence": {
                    "latest_profit": latest_profit,
                    "previous_profit": previous_profit,
                    "profit_change": change,
                    "profit_change_percentage": percentage,
                    "top_product": top_product,
                },
            }

        margin_text = (
            f"{margin:.2f}%" if margin is not None else "unavailable"
        )
        stock_text = (
            f"{int(_number(stock))}" if stock is not None else "unavailable"
        )

        return {
            "intent": intent,
            "answer": (
                f"{product_name} is currently generating the most known "
                f"product-level profit, with {profit:.2f} in profit. "
                f"It generated {_money(revenue)} in revenue from {units_sold} "
                f"units sold. Its profit margin is {margin_text}, and current "
                f"stock is {stock_text} units."
            ),
            "evidence": {
                "product_name": product_name,
                "total_revenue": revenue,
                "total_cost": cost,
                "total_profit": profit,
                "profit_margin_percentage": margin,
                "units_sold": units_sold,
                "current_stock": stock,
            },
        }

    # PRODUCT REVENUE
    if intent == "product_revenue":
        if not products:
            return _not_enough(
                intent,
                "There is not enough product data to answer this question.",
            )

        top_product = max(
            products,
            key=lambda product: _number(product.get("total_revenue")),
        )

        product_name = top_product.get("product_name") or top_product.get("title") or "The selected product"
        revenue = _optional_number(top_product.get("total_revenue"))
        profit = _optional_number(top_product.get("total_profit"))
        units_sold = int(_number(top_product.get("units_sold")))
        stock = top_product.get("current_stock")

        profit_text = (
            f"{profit:.2f}" if profit is not None
            else "unavailable because cost data is incomplete"
        )
        stock_text = (
            str(int(_number(stock))) if stock is not None else "unavailable"
        )

        return {
            "intent": intent,
            "answer": (
                f"{product_name} is currently generating the most revenue, "
                f"with {_money(revenue)} from {units_sold} units sold. "
                f"Its profit is {profit_text}, and it currently has "
                f"{stock_text} units in stock."
            ),
            "evidence": {
                "product_name": product_name,
                "total_revenue": revenue,
                "total_profit": profit,
                "units_sold": units_sold,
                "current_stock": stock,
            },
        }

    # INVENTORY
    if intent == "inventory":
        if not products:
            return _not_enough(
                intent,
                "There is not enough inventory data to answer this question.",
            )

        # Unknown inventory must not be treated as zero stock.
        products_with_known_stock = [
            product for product in products
            if _optional_number(product.get("current_stock")) is not None
        ]
        if not products_with_known_stock:
            return _not_enough(
                intent,
                "Inventory quantities are unavailable for the products in this store.",
            )

        direction = selected_data.get("direction", "lowest")
        selected_product = (
            max(products_with_known_stock, key=lambda product: _number(product.get("current_stock")))
            if direction == "highest"
            else min(products_with_known_stock, key=lambda product: _number(product.get("current_stock")))
        )

        product_name = selected_product.get("product_name") or selected_product.get("title") or "The selected product"
        stock = selected_product.get("current_stock")
        units_sold = int(_number(selected_product.get("units_sold")))
        profit = _optional_number(selected_product.get("total_profit"))

        stock_text = (
            f"{int(_number(stock))} units"
            if stock is not None else "an unknown number of units"
        )
        profit_text = (
            f"{profit:.2f}" if profit is not None
            else "unavailable because cost data is incomplete"
        )

        description = "the highest" if direction == "highest" else "the lowest"

        return {
            "intent": intent,
            "answer": (
                f"{product_name} currently has {description} stock level, "
                f"with {stock_text} remaining. It has sold {units_sold} units "
                f"and generated {profit_text} in profit."
            ),
            "evidence": {
                "product_name": product_name,
                "current_stock": stock,
                "units_sold": units_sold,
                "total_revenue": _optional_number(selected_product.get("total_revenue")),
                "total_profit": profit,
            },
        }

    # CUSTOMER VALUE
    if intent == "customer_value":
        if not customers:
            return _not_enough(
                intent,
                "There is not enough customer data to answer this question.",
            )

        top_customer = max(
            customers,
            key=lambda customer: _number(
                customer.get("total_revenue", customer.get("amount_spent"))
            ),
        )

        name = top_customer.get("name")
        if not name:
            name = " ".join(
                part for part in [
                    top_customer.get("first_name"),
                    top_customer.get("last_name"),
                ] if part
            ) or "The selected customer"

        revenue = _optional_number(
            top_customer.get("total_revenue", top_customer.get("amount_spent"))
        )
        orders = _customer_orders(top_customer)
        average_order_value = _optional_number(
            top_customer.get("average_order_value")
        )
        if average_order_value is None and revenue is not None and orders > 0:
            average_order_value = revenue / orders

        profit = _optional_number(top_customer.get("total_profit"))

        profit_text = (
            f"{profit:.2f}" if profit is not None
            else "unavailable because customer-level cost attribution is not available"
        )

        return {
            "intent": intent,
            "answer": (
                f"{name} has generated the most customer revenue, with "
                f"{_money(revenue)} from {orders} orders. Their total profit "
                f"contribution is {profit_text}, and their average order value "
                f"is {_money(average_order_value)}."
            ),
            "evidence": {
                "customer_id": top_customer.get("customer_id", top_customer.get("shopify_id")),
                "name": name,
                "total_revenue": revenue,
                "total_profit": profit,
                "total_orders": orders,
                "average_order_value": average_order_value,
            },
        }

    # STORE PROFITABILITY
    if intent == "store_profitability":
        revenue = _optional_number(store_summary.get("total_revenue"))
        profit = _optional_number(store_summary.get("total_profit"))

        if revenue is None or profit is None:
            return _not_enough(
                intent,
                "Store profitability cannot be calculated reliably because revenue or cost data is incomplete.",
            )

        margin = (profit / revenue) * 100 if revenue > 0 else 0.0

        return {
            "intent": intent,
            "answer": (
                f"The store currently has a profit margin of {margin:.2f}%, "
                f"based on {revenue:.2f} in revenue and {profit:.2f} in profit."
            ),
            "evidence": {
                "total_revenue": revenue,
                "total_profit": profit,
                "profit_margin_percentage": margin,
            },
        }

    # STORE PERFORMANCE
    if intent == "store_performance":
        revenue = _optional_number(store_summary.get("total_revenue"))
        profit = _optional_number(store_summary.get("total_profit"))
        orders = int(_number(store_summary.get("total_orders")))
        average_order_value = _optional_number(
            store_summary.get("average_order_value")
        )

        return {
            "intent": intent,
            "answer": (
                f"The store has generated {_money(revenue)} in revenue from "
                f"{orders} orders, producing {_money(profit)} in profit. "
                f"The average order value is {_money(average_order_value)}."
            ),
            "evidence": {
                "total_revenue": revenue,
                "total_profit": profit,
                "total_orders": orders,
                "average_order_value": average_order_value,
            },
        }

    # REVENUE TREND
    if intent == "revenue_trend":
        if len(historical_snapshots) < 2:
            return _not_enough(
                intent,
                "There is not enough historical snapshot data to analyze the revenue trend and its drivers.",
            )

        latest, previous = historical_snapshots[0], historical_snapshots[1]

        latest_revenue = _optional_number(latest.get("total_revenue"))
        previous_revenue = _optional_number(previous.get("total_revenue"))
        latest_orders = _optional_number(latest.get("total_orders"))
        previous_orders = _optional_number(previous.get("total_orders"))
        latest_aov = _optional_number(latest.get("average_order_value"))
        previous_aov = _optional_number(previous.get("average_order_value"))

        if any(value is None for value in (
            latest_revenue, previous_revenue, latest_orders,
            previous_orders, latest_aov, previous_aov
        )):
            return _not_enough(
                intent,
                "Some historical revenue, order, or average-order-value data is missing, so the trend cannot be calculated reliably.",
            )

        revenue_change = latest_revenue - previous_revenue
        orders_change = latest_orders - previous_orders
        aov_change = latest_aov - previous_aov

        percentage = (
            (revenue_change / previous_revenue) * 100
            if previous_revenue != 0 else None
        )

        percentage_text = (
            f"{percentage:.2f}%" if percentage is not None
            else "not calculable because previous revenue was zero"
        )

        order_effect = orders_change * previous_aov
        aov_effect = previous_orders * aov_change
        combined_effect = orders_change * aov_change

        if revenue_change > 0:
            trend = f"Revenue increased by {percentage_text}, from {previous_revenue:.2f} to {latest_revenue:.2f}."
        elif revenue_change < 0:
            trend = f"Revenue decreased by {percentage_text}, from {previous_revenue:.2f} to {latest_revenue:.2f}."
        else:
            trend = "Revenue remained unchanged between the latest two snapshots."

        if orders_change > 0 and aov_change > 0:
            drivers = "Both higher order volume and higher average order value supported revenue."
        elif orders_change > 0 and aov_change < 0:
            drivers = "Higher order volume supported revenue, while lower average order value offset some of the increase."
        elif orders_change < 0 and aov_change > 0:
            drivers = "Higher average order value helped offset the decline in order volume."
        elif orders_change < 0 and aov_change < 0:
            drivers = "Both lower order volume and lower average order value put downward pressure on revenue."
        elif orders_change > 0:
            drivers = "Order volume increased while average order value remained unchanged."
        elif orders_change < 0:
            drivers = "Order volume decreased while average order value remained unchanged."
        elif aov_change > 0:
            drivers = "Average order value increased while order volume remained unchanged."
        elif aov_change < 0:
            drivers = "Average order value decreased while order volume remained unchanged."
        else:
            drivers = "Neither order volume nor average order value changed."

        return {
            "intent": intent,
            "answer": (
                f"{trend} {drivers} The calculated order-volume contribution "
                f"was {order_effect:.2f}, the average-order-value contribution "
                f"was {aov_effect:.2f}, and the interaction effect was "
                f"{combined_effect:.2f}."
            ),
            "evidence": {
                "latest_revenue": latest_revenue,
                "previous_revenue": previous_revenue,
                "revenue_change": revenue_change,
                "revenue_change_percentage": percentage,
                "latest_orders": latest_orders,
                "previous_orders": previous_orders,
                "orders_change": orders_change,
                "latest_average_order_value": latest_aov,
                "previous_average_order_value": previous_aov,
                "average_order_value_change": aov_change,
                "order_effect": order_effect,
                "aov_effect": aov_effect,
                "combined_effect": combined_effect,
            },
        }

    # PROFIT TREND
    if intent == "profit_trend":
        if len(historical_snapshots) < 2:
            return _not_enough(
                intent,
                "There is not enough historical snapshot data to analyze the profit trend.",
            )

        latest_profit = _optional_number(historical_snapshots[0].get("total_profit"))
        previous_profit = _optional_number(historical_snapshots[1].get("total_profit"))

        if latest_profit is None or previous_profit is None:
            return _not_enough(
                intent,
                "Historical profit data is incomplete, so the profit trend cannot be calculated reliably.",
            )

        change = latest_profit - previous_profit
        percentage = (
            (change / previous_profit) * 100
            if previous_profit != 0 else None
        )

        if change > 0:
            answer = f"Profit increased from {previous_profit:.2f} to {latest_profit:.2f}, a change of {change:.2f}."
        elif change < 0:
            answer = f"Profit decreased from {previous_profit:.2f} to {latest_profit:.2f}, a change of {change:.2f}."
        else:
            answer = "Profit remained unchanged between the latest two snapshots."

        if percentage is not None:
            answer += f" This represents a {percentage:.2f}% change."

        return {
            "intent": intent,
            "answer": answer,
            "evidence": {
                "latest_profit": latest_profit,
                "previous_profit": previous_profit,
                "profit_change": change,
                "profit_change_percentage": percentage,
            },
        }

    return {
        "intent": intent,
        "answer": "I could not determine how to answer this business question yet.",
        "evidence": {},
    }
