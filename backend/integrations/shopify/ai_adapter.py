
from __future__ import annotations

from typing import Any

from sqlalchemy.orm import Session

from app.models import ShopifyProduct
from integrations.shopify.analytics import get_shopify_analytics


def _to_float(value: Any, default: float = 0.0) -> float:
    try:
        if value is None:
            return default
        return float(value)
    except (TypeError, ValueError):
        return default


def _to_int(value: Any, default: int = 0) -> int:
    try:
        if value is None:
            return default
        return int(value)
    except (TypeError, ValueError):
        return default


def get_shopify_ai_data(
    db: Session,
    store_id: int,
) -> dict[str, Any]:
    """
    Prepare store-scoped Shopify analytics for the AI engines.

    Unknown product costs remain None. Partial cost information is
    never presented as a complete profit calculation.
    """

    analytics = get_shopify_analytics(db, store_id)

    summary = analytics["store_summary"]
    product_rows = analytics["products"].get("products", [])
    sales_rows = analytics["orders"].get("products", [])
    customer_rows = analytics["customers"].get("customers", [])

    database_products = (
        db.query(ShopifyProduct)
        .filter(ShopifyProduct.store_id == store_id)
        .all()
    )

    products_by_id = {
        str(product.shopify_id): product
        for product in database_products
    }

    sales_by_id = {
        str(row["product_id"]): row
        for row in sales_rows
        if row.get("product_id") is not None
    }

    product_data = []

    for product in product_rows:
        shopify_id = str(product["shopify_id"])
        sales = sales_by_id.get(shopify_id, {})
        database_product = products_by_id.get(shopify_id)

        variants = (
            database_product.variants or []
            if database_product
            else []
        )

        costs_by_variant = {
            str(variant["shopify_id"]): _to_float(
                variant["unit_cost"]
            )
            for variant in variants
            if variant.get("shopify_id") is not None
            and variant.get("unit_cost") is not None
        }

        units_sold = _to_int(sales.get("units_sold"))
        revenue = _to_float(sales.get("revenue"))

        total_cost = 0.0
        cost_data_complete = True

        for variant_sale in sales.get("variants", []):
            variant_id = variant_sale.get("variant_id")
            quantity = _to_int(
                variant_sale.get("units_sold")
            )

            if variant_id is None:
                cost_data_complete = False
                continue

            unit_cost = costs_by_variant.get(str(variant_id))

            if unit_cost is None:
                cost_data_complete = False
                continue

            total_cost += unit_cost * quantity

        if cost_data_complete:
            reported_cost = round(total_cost, 2)
            profit = round(revenue - total_cost, 2)
            margin = (
                round((profit / revenue) * 100, 2)
                if revenue > 0
                else 0.0
            )
        else:
            reported_cost = None
            profit = None
            margin = None

        product_data.append({
            "shopify_id": shopify_id,
            "product_name": product["product_name"],
            "status": product.get("status"),
            "units_sold": units_sold,
            "current_stock": _to_int(product.get("inventory")),
            "total_revenue": round(revenue, 2),
            "total_cost": reported_cost,
            "total_profit": profit,
            "profit_margin_percentage": margin,
            "inventory_value": product.get("inventory_value"),
            "potential_revenue": product.get("potential_revenue"),
            "potential_profit": product.get("potential_profit"),
            "cost_data_complete": cost_data_complete,
        })

    customer_data = []

    for customer in customer_rows:
        total_spend = _to_float(customer.get("total_spend"))
        order_count = _to_int(customer.get("orders"))

        average_order_value = (
            total_spend / order_count
            if order_count > 0
            else 0.0
        )

        customer_data.append({
            "customer_id": customer.get("shopify_id"),
            "name": customer.get("name"),
            "email": customer.get("email"),
            "orders": order_count,
            "total_spend": round(total_spend, 2),
            "total_revenue": round(total_spend, 2),
            "average_order_value": round(
                average_order_value,
                2,
            ),
            "currency": customer.get("currency"),
            "total_profit": None,
        })

    return {
        "store_id": store_id,
        "store_data": {
            "store_id": store_id,
            "store_summary": summary,
        },
        "product_data": {
            "products": product_data,
            "total_products": len(product_data),
        },
        "customer_data": {
            "customers": customer_data,
            "total_customers": len(customer_data),
        },
        "historical_snapshots": [],
        "data_quality": {
            "cost_data_complete": summary.get(
                "cost_data_complete",
                False,
            ),
            "costed_line_items": summary.get(
                "costed_line_items",
                0,
            ),
            "uncosted_line_items": summary.get(
                "uncosted_line_items",
                0,
            ),
        },
    }
