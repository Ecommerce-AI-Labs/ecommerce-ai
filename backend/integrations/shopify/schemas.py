from typing import Any


def extract_products(data: dict[str, Any]) -> list[dict[str, Any]]:
    products = []

    nodes = (
        data
        .get("data", {})
        .get("products", {})
        .get("nodes", [])
    )

    for product in nodes:
        products.append({
            "shopify_id": product.get("id"),
            "title": product.get("title"),
            "status": product.get("status"),
        })

    return products