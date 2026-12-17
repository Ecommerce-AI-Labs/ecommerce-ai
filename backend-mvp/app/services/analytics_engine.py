from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from app.services.metrics_engine import (
    calculate_customer_metrics,
    calculate_product_metrics,
    calculate_store_metrics,
)


def analyse_business(
    *,
    stores: list[Mapping[str, Any]],
    products: list[Mapping[str, Any]],
    customers: list[Mapping[str, Any]],
    orders: list[Mapping[str, Any]],
    currency: str | None = None,
    period: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Create a business analytics result from already-authorised source data.

    Store access and tenant authorisation must be enforced by the calling
    router/service before data is passed to this function.
    """
    store_metrics = calculate_store_metrics(
        orders,
        currency=currency,
        period=period,
    )
    product_metrics = calculate_product_metrics(products)
    customer_metrics = calculate_customer_metrics(customers)

    profitable_products = [
        product for product in product_metrics
        if product["profit"] is not None
    ]
    profitable_products.sort(
        key=lambda item: item["profit"],
        reverse=True,
    )

    return {
        "store_count": len(stores),
        "store_metrics": store_metrics,
        "product_metrics": product_metrics,
        "customer_metrics": customer_metrics,
        "product_summary": {
            "product_count": len(product_metrics),
            "products_with_cost_data": sum(
                1 for product in product_metrics
                if product["cost_data_available"]
            ),
            "products_with_inventory_data": sum(
                1 for product in product_metrics
                if product["inventory_data_available"]
            ),
            "top_products_by_known_profit": profitable_products[:5],
        },
        "period": dict(period) if period else None,
        "currency": currency,
        "source": "agency_grid_calculated_metrics",
    }
