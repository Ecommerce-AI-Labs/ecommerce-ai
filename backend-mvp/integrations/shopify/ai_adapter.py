from __future__ import annotations

from typing import Any

from sqlalchemy.orm import Session

from app.models import ShopifyProduct
from app.services.analytics_snapshots import get_store_snapshots
from integrations.shopify import analytics as shopify_analytics


def _optional_float(value: Any) -> float | None:
    if value is None:
        return None
    try:
        number = float(value)
        return number if number == number and abs(number) != float("inf") else None
    except (TypeError, ValueError, OverflowError):
        return None


def _optional_int(value: Any) -> int | None:
    if value is None:
        return None
    try:
        return int(value)
    except (TypeError, ValueError, OverflowError):
        return None


def get_shopify_ai_data(db: Session, store_id: int) -> dict[str, Any]:
    """Return normalized, store-scoped AI data while preserving unknown metrics."""
    analytics = shopify_analytics.get_shopify_analytics(db, store_id)
    summary = analytics.get("store_summary") or {}
    product_rows = (analytics.get("products") or {}).get("products", [])
    sales_rows = (analytics.get("orders") or {}).get("products", [])
    customer_rows = (analytics.get("customers") or {}).get("customers", [])

    database_products = (
        db.query(ShopifyProduct)
        .filter(ShopifyProduct.store_id == store_id)
        .all()
    )
    products_by_id = {str(product.shopify_id): product for product in database_products}
    sales_by_id = {
        str(row.get("product_id")): row
        for row in sales_rows
        if row.get("product_id") is not None
    }

    products: list[dict[str, Any]] = []
    for product in product_rows:
        shopify_id = str(product.get("shopify_id"))
        sales = sales_by_id.get(shopify_id, {})
        database_product = products_by_id.get(shopify_id)
        variants = (database_product.variants or []) if database_product else []
        cost_map = {
            str(variant.get("shopify_id")): _optional_float(variant.get("unit_cost"))
            for variant in variants
            if variant.get("shopify_id") is not None
        }

        units_sold = int(sales.get("units_sold") or 0)
        revenue = _optional_float(sales.get("revenue")) or 0.0
        total_cost = 0.0
        cost_complete = True
        for variant_sale in sales.get("variants", []):
            variant_id = variant_sale.get("variant_id")
            quantity = int(variant_sale.get("units_sold") or 0)
            unit_cost = cost_map.get(str(variant_id)) if variant_id is not None else None
            if unit_cost is None:
                cost_complete = False
                continue
            total_cost += unit_cost * quantity

        if cost_complete:
            reported_cost: float | None = round(total_cost, 2)
            profit: float | None = round(revenue - total_cost, 2)
            margin: float | None = round((profit / revenue) * 100, 2) if revenue > 0 else None
        else:
            reported_cost = profit = margin = None

        products.append({
            "shopify_id": shopify_id,
            "product_name": product.get("product_name") or "Untitled product",
            "status": product.get("status"),
            "units_sold": units_sold,
            "current_stock": _optional_int(product.get("inventory")),
            "total_revenue": round(revenue, 2),
            "total_cost": reported_cost,
            "total_profit": profit,
            "profit_margin_percentage": margin,
            "inventory_value": _optional_float(product.get("inventory_value")),
            "potential_revenue": _optional_float(product.get("potential_revenue")),
            "potential_profit": _optional_float(product.get("potential_profit")),
            "cost_data_complete": cost_complete,
        })

    customers: list[dict[str, Any]] = []
    for customer in customer_rows:
        spend = _optional_float(customer.get("total_spend"))
        orders = int(customer.get("orders") or 0)
        customers.append({
            "customer_id": customer.get("shopify_id"),
            "name": customer.get("name"),
            "email": customer.get("email"),
            "orders": orders,
            "total_orders": orders,
            "total_spend": spend,
            "total_revenue": spend,
            "average_order_value": (spend / orders) if spend is not None and orders > 0 else None,
            "currency": customer.get("currency"),
            "total_profit": None,
        })

    snapshots = get_store_snapshots(db, store_id, limit=90)
    return {
        "store_id": store_id,
        "store_data": {"store_id": store_id, "store_summary": summary},
        "product_data": {"products": products, "total_products": len(products)},
        "customer_data": {
            "customers": customers,
            "total_customers": (analytics.get("customers") or {}).get("total_customers", len(customers)),
        },
        "historical_snapshots": snapshots,
        "data_quality": {
            "cost_data_complete": bool(summary.get("cost_data_complete", False)),
            "costed_line_items": int(summary.get("costed_line_items") or 0),
            "uncosted_line_items": int(summary.get("uncosted_line_items") or 0),
            "snapshot_count": len(snapshots),
        },
    }
