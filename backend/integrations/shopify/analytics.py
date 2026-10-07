from typing import Any

from sqlalchemy.orm import Session

from app.models import ShopifyProduct


def get_shopify_product_analytics(
    db: Session,
) -> dict[str, Any]:
    products = (
        db.query(ShopifyProduct)
        .order_by(ShopifyProduct.title)
        .all()
    )

    analytics = []

    for product in products:
        variants = product.variants or []

        units_in_stock = 0
        product_revenue = 0.0
        product_cost = 0.0

        has_known_cost = False

        for variant in variants:
            quantity = variant.get("inventory_quantity") or 0
            price = float(variant.get("price") or 0)

            raw_unit_cost = variant.get("unit_cost")

            if raw_unit_cost is not None:
                unit_cost = float(raw_unit_cost)
                has_known_cost = True
            else:
                unit_cost = 0.0

            units_in_stock += quantity

            product_revenue += quantity * price

            if raw_unit_cost is not None:
                product_cost += quantity * unit_cost

        # We only calculate inventory value and potential profit
        # when Shopify has provided a known product cost.
        if has_known_cost:
            inventory_value = round(product_cost, 2)
            potential_profit = round(
                product_revenue - product_cost,
                2,
            )

            margin = (
                ((product_revenue - product_cost) / product_revenue) * 100
                if product_revenue > 0
                else 0
            )
        else:
            inventory_value = None
            potential_profit = None
            margin = None

        analytics.append({
            "shopify_id": product.shopify_id,
            "product_name": product.title,
            "status": product.status,
            "inventory": units_in_stock,
            "inventory_value": inventory_value,
            "potential_revenue": round(
                product_revenue,
                2,
            ),
            "potential_profit": potential_profit,
            "profit_margin_percentage": (
                round(margin, 2)
                if margin is not None
                else None
            ),
        })

    return {
        "products": analytics,
        "total_products": len(analytics),
    }


def get_shopify_order_analytics(
    db: Session,
) -> dict[str, Any]:
    from app.models import ShopifyOrder

    orders = (
        db.query(ShopifyOrder)
        .order_by(ShopifyOrder.created_at.desc())
        .all()
    )

    total_revenue = 0.0
    total_orders = len(orders)

    product_sales = {}

    for order in orders:
        total_revenue += order.total_price or 0

        for item in order.line_items or []:
            product_name = (
                item.get("product_title")
                or item.get("title")
                or "Unknown Product"
            )

            quantity = int(
                item.get("quantity") or 0
            )

            price = float(
                item.get("price") or 0
            )

            if product_name not in product_sales:
                product_sales[product_name] = {
                    "product_name": product_name,
                    "units_sold": 0,
                    "revenue": 0.0,
                }

            product_sales[product_name]["units_sold"] += quantity

            product_sales[product_name]["revenue"] += (
                quantity * price
            )

    average_order_value = (
        total_revenue / total_orders
        if total_orders > 0
        else 0
    )

    return {
        "total_orders": total_orders,
        "total_revenue": round(
            total_revenue,
            2,
        ),
        "average_order_value": round(
            average_order_value,
            2,
        ),
        "products": list(
            product_sales.values()
        ),
    }


def get_shopify_customer_analytics(
    db: Session,
) -> dict[str, Any]:
    from app.models import ShopifyCustomer

    customers = (
        db.query(ShopifyCustomer)
        .order_by(ShopifyCustomer.last_name)
        .all()
    )

    total_customers = len(customers)

    customers_with_orders = 0
    total_spend = 0.0

    customer_list = []

    for customer in customers:
        orders = customer.number_of_orders or 0
        spend = customer.amount_spent or 0.0

        if orders > 0:
            customers_with_orders += 1

        total_spend += spend

        customer_list.append({
            "shopify_id": customer.shopify_id,
            "name": (
                f"{customer.first_name or ''} "
                f"{customer.last_name or ''}"
            ).strip(),
            "email": customer.email,
            "orders": orders,
            "total_spend": round(
                spend,
                2,
            ),
            "currency": customer.currency,
        })

    average_customer_spend = (
        total_spend / total_customers
        if total_customers > 0
        else 0
    )

    return {
        "total_customers": total_customers,
        "customers_with_orders": customers_with_orders,
        "total_spend": round(
            total_spend,
            2,
        ),
        "average_customer_spend": round(
            average_customer_spend,
            2,
        ),
        "customers": customer_list,
    }


def get_shopify_analytics(
    db: Session,
) -> dict[str, Any]:
    product_analytics = get_shopify_product_analytics(db)
    order_analytics = get_shopify_order_analytics(db)
    customer_analytics = get_shopify_customer_analytics(db)

    total_revenue = order_analytics["total_revenue"]
    total_orders = order_analytics["total_orders"]

    total_cost = 0.0

    sold_products = {
        item["product_name"]: item
        for item in order_analytics["products"]
    }

    for product in product_analytics["products"]:
        product_name = product["product_name"]

        if product_name not in sold_products:
            continue

        units_sold = sold_products[
            product_name
        ]["units_sold"]

        shopify_product = (
            db.query(ShopifyProduct)
            .filter(
                ShopifyProduct.shopify_id
                == product["shopify_id"]
            )
            .first()
        )

        if shopify_product:
            for variant in shopify_product.variants or []:
                raw_unit_cost = variant.get("unit_cost")

                if raw_unit_cost is not None:
                    unit_cost = float(raw_unit_cost)

                    total_cost += (
                        units_sold * unit_cost
                    )

    total_profit = total_revenue - total_cost

    profit_margin = (
        (total_profit / total_revenue) * 100
        if total_revenue > 0
        else 0
    )

    return {
        "store_summary": {
            "total_revenue": round(
                total_revenue,
                2,
            ),
            "total_cost": round(
                total_cost,
                2,
            ),
            "total_profit": round(
                total_profit,
                2,
            ),
            "total_orders": total_orders,
            "total_customers": customer_analytics[
                "total_customers"
            ],
            "average_order_value": round(
                order_analytics[
                    "average_order_value"
                ],
                2,
            ),
            "profit_margin_percentage": round(
                profit_margin,
                2,
            ),
        },
        "products": product_analytics,
        "orders": order_analytics,
        "customers": customer_analytics,
    }