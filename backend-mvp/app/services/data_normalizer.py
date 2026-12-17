from __future__ import annotations

from collections.abc import Mapping
from typing import Any


def rows(value: Any) -> list[dict[str, Any]]:
    """Extract rows from common API and adapter response shapes."""
    if value is None:
        return []

    if isinstance(value, list):
        return [dict(item) for item in value if isinstance(item, Mapping)]

    if isinstance(value, Mapping):
        for key in ("data", "items", "results", "products", "customers", "orders", "rows"):
            nested = value.get(key)
            if isinstance(nested, list):
                return [dict(item) for item in nested if isinstance(item, Mapping)]

        return [dict(value)]

    return []


def first_value(record: Mapping[str, Any], *keys: str) -> Any:
    """Return the first present, non-None value without replacing zero."""
    for key in keys:
        if key in record and record[key] is not None:
            return record[key]
    return None


def optional_number(value: Any) -> float | None:
    """Convert a numeric value while preserving missing or invalid values."""
    if value is None or isinstance(value, bool):
        return None

    try:
        result = float(value)
    except (TypeError, ValueError, OverflowError):
        return None

    if result != result or result in (float("inf"), float("-inf")):
        return None

    return result


def normalise_product(record: Mapping[str, Any]) -> dict[str, Any]:
    return {
        "id": first_value(record, "id", "product_id", "shopify_product_id"),
        "name": first_value(record, "name", "title", "product_name") or "Unnamed product",
        "sku": first_value(record, "sku"),
        "price": optional_number(first_value(record, "price", "unit_price")),
        "cost": optional_number(first_value(record, "cost", "unit_cost")),
        "revenue": optional_number(first_value(record, "revenue", "total_revenue")),
        "profit": optional_number(first_value(record, "profit", "total_profit")),
        "quantity_sold": optional_number(first_value(record, "quantity_sold", "units_sold")),
        "inventory": optional_number(first_value(record, "inventory", "stock", "inventory_quantity")),
        "currency": first_value(record, "currency"),
    }


def normalise_customer(record: Mapping[str, Any]) -> dict[str, Any]:
    return {
        "id": first_value(record, "id", "customer_id"),
        "name": first_value(record, "name", "display_name") or "Unknown customer",
        "orders_count": optional_number(first_value(record, "orders_count", "orders")),
        "total_spend": optional_number(first_value(record, "total_spend", "total_revenue", "amount_spent")),
        "average_order_value": optional_number(first_value(record, "average_order_value", "aov")),
        "currency": first_value(record, "currency"),
    }


def normalise_order(record: Mapping[str, Any]) -> dict[str, Any]:
    return {
        "id": first_value(record, "id", "order_id"),
        "revenue": optional_number(first_value(record, "revenue", "total_price", "amount")),
        "cost": optional_number(first_value(record, "cost", "total_cost")),
        "profit": optional_number(first_value(record, "profit", "total_profit")),
        "created_at": first_value(record, "created_at", "order_date", "processed_at"),
        "currency": first_value(record, "currency"),
    }


def normalise_business_data(data: Mapping[str, Any]) -> dict[str, Any]:
    """Standardise a business data payload without inventing missing metrics."""
    return {
        "business_id": data.get("business_id"),
        "stores": rows(data.get("stores")),
        "products": [normalise_product(x) for x in rows(data.get("products"))],
        "customers": [normalise_customer(x) for x in rows(data.get("customers"))],
        "orders": [normalise_order(x) for x in rows(data.get("orders"))],
        "period": data.get("period"),
        "source": data.get("source", "connected_business_data"),
        "currency": data.get("currency"),
    }
