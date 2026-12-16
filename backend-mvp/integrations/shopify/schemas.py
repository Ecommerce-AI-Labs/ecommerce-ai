
from typing import Any


def extract_products(
    data: dict[str, Any] | None,
) -> list[dict[str, Any]]:
    if not isinstance(data, dict):
        return []

    response_data = data.get("data") or {}
    if not isinstance(response_data, dict):
        return []

    products_data = response_data.get("products") or {}
    if not isinstance(products_data, dict):
        return []

    nodes = products_data.get("nodes") or []
    if not isinstance(nodes, list):
        return []

    products: list[dict[str, Any]] = []

    for product in nodes:
        if not isinstance(product, dict):
            continue

        products.append({
            "shopify_id": product.get("id"),
            "title": product.get("title"),
            "status": product.get("status"),
        })

    return products
