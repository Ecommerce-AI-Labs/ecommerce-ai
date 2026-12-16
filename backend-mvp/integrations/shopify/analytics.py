
from typing import Any

from sqlalchemy.orm import Session

from app.models import (
    ShopifyProduct,
    ShopifyOrder,
    ShopifyCustomer,
)


def _money(value: Any) -> float:
    try:
        return float(value or 0)
    except (TypeError, ValueError):
        return 0.0


def _variant_cost_map(
    products: list[ShopifyProduct],
) -> dict[str, float]:
    costs: dict[str, float] = {}

    for product in products:
        for variant in product.variants or []:
            variant_id = variant.get("shopify_id")
            raw_cost = variant.get("unit_cost")

            if variant_id and raw_cost is not None:
                costs[str(variant_id)] = _money(raw_cost)

    return costs


def get_shopify_product_analytics(
    db: Session,
    store_id: int,
) -> dict[str, Any]:
    products = (
        db.query(ShopifyProduct)
        .filter(ShopifyProduct.store_id == store_id)
        .order_by(ShopifyProduct.title)
        .all()
    )

    analytics = []

    for product in products:
        variants = product.variants or []

        units_in_stock = 0
        inventory_retail_value = 0.0
        inventory_cost = 0.0
        inventory_cost_complete = True
        has_stock = False
        inventory_complete = bool(variants) and all(
            variant.get("inventory_quantity") is not None
            for variant in variants
        )

        for variant in variants:
            raw_quantity = variant.get("inventory_quantity")
            quantity = int(raw_quantity) if raw_quantity is not None else 0
            price = _money(variant.get("price"))
            raw_unit_cost = variant.get("unit_cost")

            units_in_stock += quantity
            inventory_retail_value += quantity * price

            if quantity > 0:
                has_stock = True
                if raw_unit_cost is None:
                    inventory_cost_complete = False
                else:
                    inventory_cost += quantity * _money(raw_unit_cost)

        # A missing inventory quantity is unknown, not zero stock.
        if not inventory_complete:
            inventory_cost_complete = False
        elif not has_stock:
            inventory_cost_complete = True

        if inventory_cost_complete:
            inventory_value = round(inventory_cost, 2)
            potential_profit = round(
                inventory_retail_value - inventory_cost,
                2,
            )

            margin = (
                ((inventory_retail_value - inventory_cost)
                 / inventory_retail_value) * 100
                if inventory_retail_value > 0
                else 0.0
            )
        else:
            inventory_value = None
            potential_profit = None
            margin = None

        inventory_value_count = (
            units_in_stock
            if inventory_complete
            else product.total_inventory
        )

        analytics.append({
            "shopify_id": product.shopify_id,
            "product_name": product.title,
            "status": product.status,
            "inventory": inventory_value_count,
            "inventory_value": inventory_value,
            "potential_revenue": round(inventory_retail_value, 2),
            "potential_profit": potential_profit,
            "profit_margin_percentage": (
                round(margin, 2)
                if margin is not None
                else None
            ),
            "has_known_cost": inventory_cost_complete,
            "inventory_cost_complete": inventory_cost_complete,
        })

    return {
        "products": analytics,
        "total_products": len(analytics),
    }


def get_shopify_order_analytics(
    db: Session,
    store_id: int,
) -> dict[str, Any]:
    orders = (
        db.query(ShopifyOrder)
        .filter(ShopifyOrder.store_id == store_id)
        .order_by(ShopifyOrder.created_at.desc())
        .all()
    )

    total_revenue = 0.0
    product_sales: dict[str, dict[str, Any]] = {}

    for order in orders:
        total_revenue += _money(order.total_price)

        for item in order.line_items or []:
            product_id = item.get("product_id")
            product_name = (
                item.get("product_title")
                or item.get("title")
                or "Unknown Product"
            )
            variant_id = item.get("variant_id")
            quantity = int(item.get("quantity") or 0)
            price = _money(item.get("price"))

            sales_key = (
                str(product_id)
                if product_id
                else f"name:{product_name}"
            )

            if sales_key not in product_sales:
                product_sales[sales_key] = {
                    "product_id": product_id,
                    "product_name": product_name,
                    "units_sold": 0,
                    "revenue": 0.0,
                    "variants": {},
                }

            sales = product_sales[sales_key]
            sales["units_sold"] += quantity
            sales["revenue"] += quantity * price

            variant_key = (
                str(variant_id)
                if variant_id
                else "unknown"
            )

            if variant_key not in sales["variants"]:
                sales["variants"][variant_key] = {
                    "variant_id": variant_id,
                    "units_sold": 0,
                    "revenue": 0.0,
                }

            variant_sales = sales["variants"][variant_key]
            variant_sales["units_sold"] += quantity
            variant_sales["revenue"] += quantity * price

    formatted_sales = []

    for sales in product_sales.values():
        formatted_sales.append({
            "product_id": sales["product_id"],
            "product_name": sales["product_name"],
            "units_sold": sales["units_sold"],
            "revenue": round(sales["revenue"], 2),
            "variants": [
                {
                    **variant,
                    "revenue": round(variant["revenue"], 2),
                }
                for variant in sales["variants"].values()
            ],
        })

    total_orders = len(orders)
    average_order_value = (
        total_revenue / total_orders
        if total_orders > 0
        else 0.0
    )

    return {
        "total_orders": total_orders,
        "total_revenue": round(total_revenue, 2),
        "average_order_value": round(average_order_value, 2),
        "products": formatted_sales,
    }


def get_shopify_customer_analytics(
    db: Session,
    store_id: int,
) -> dict[str, Any]:
    customers = (
        db.query(ShopifyCustomer)
        .filter(ShopifyCustomer.store_id == store_id)
        .order_by(ShopifyCustomer.last_name)
        .all()
    )

    total_customers = len(customers)
    customers_with_orders = 0
    total_spend = 0.0
    customer_list = []

    for customer in customers:
        orders = int(customer.number_of_orders or 0)
        spend = _money(customer.amount_spent)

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
            "total_spend": round(spend, 2),
            "currency": customer.currency,
        })

    average_customer_spend = (
        total_spend / total_customers
        if total_customers > 0
        else 0.0
    )

    return {
        "total_customers": total_customers,
        "customers_with_orders": customers_with_orders,
        "total_spend": round(total_spend, 2),
        "average_customer_spend": round(
            average_customer_spend,
            2,
        ),
        "customers": customer_list,
    }


def get_shopify_analytics(
    db: Session,
    store_id: int,
) -> dict[str, Any]:
    products = (
        db.query(ShopifyProduct)
        .filter(ShopifyProduct.store_id == store_id)
        .all()
    )

    product_analytics = get_shopify_product_analytics(
        db,
        store_id,
    )
    order_analytics = get_shopify_order_analytics(
        db,
        store_id,
    )
    customer_analytics = get_shopify_customer_analytics(
        db,
        store_id,
    )

    variant_costs = _variant_cost_map(products)

    total_cost = 0.0
    costed_line_items = 0
    uncosted_line_items = 0

    orders = (
        db.query(ShopifyOrder)
        .filter(ShopifyOrder.store_id == store_id)
        .all()
    )

    for order in orders:
        for item in order.line_items or []:
            quantity = int(item.get("quantity") or 0)
            variant_id = item.get("variant_id")

            if not variant_id:
                uncosted_line_items += 1
                continue

            unit_cost = variant_costs.get(str(variant_id))

            if unit_cost is None:
                uncosted_line_items += 1
                continue

            total_cost += quantity * unit_cost
            costed_line_items += 1

    total_revenue = order_analytics["total_revenue"]
    cost_data_complete = uncosted_line_items == 0

    # Do not present partial cost totals as complete profit figures.
    if cost_data_complete:
        reported_total_cost = round(total_cost, 2)
        total_profit = round(total_revenue - total_cost, 2)
        profit_margin = (
            (total_profit / total_revenue) * 100
            if total_revenue > 0
            else 0.0
        )
    else:
        reported_total_cost = None
        total_profit = None
        profit_margin = None

    return {
        "store_id": store_id,
        "store_summary": {
            "total_revenue": round(total_revenue, 2),
            "total_cost": reported_total_cost,
            "total_profit": total_profit,
            "total_orders": order_analytics["total_orders"],
            "total_customers": customer_analytics["total_customers"],
            "average_order_value": order_analytics[
                "average_order_value"
            ],
            "profit_margin_percentage": (
                round(profit_margin, 2)
                if profit_margin is not None
                else None
            ),
            "cost_data_complete": cost_data_complete,
            "costed_line_items": costed_line_items,
            "uncosted_line_items": uncosted_line_items,
        },
        "products": product_analytics,
        "orders": order_analytics,
        "customers": customer_analytics,
    }
