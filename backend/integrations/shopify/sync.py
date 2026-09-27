from sqlalchemy.orm import Session

from app.models import ShopifyProduct
from integrations.shopify.client import ShopifyClient


PRODUCTS_QUERY = """
query {
    products(first: 10) {
        nodes {
            id
            title
            status
            totalInventory

            variants(first: 10) {
                nodes {
                    id
                    title
                    price
                    inventoryQuantity

                    inventoryItem {
                        id
                        unitCost {
                            amount
                            currencyCode
                        }
                    }
                }
            }
        }
    }
}
"""


def fetch_products():
    client = ShopifyClient()

    data = client.query(PRODUCTS_QUERY)

    products = []

    nodes = (
        data
        .get("data", {})
        .get("products", {})
        .get("nodes", [])
    )

    for product in nodes:
        variants = product.get("variants", {}).get("nodes", [])

        products.append({
            "shopify_id": product.get("id"),
            "title": product.get("title"),
            "status": product.get("status"),
            "total_inventory": product.get("totalInventory"),

            "variants": [
                {
                    "shopify_id": variant.get("id"),
                    "title": variant.get("title"),
                    "price": variant.get("price"),
                    "inventory_quantity": variant.get(
                        "inventoryQuantity"
                    ),
                    "inventory_item_id": (
                        variant.get("inventoryItem") or {}
                    ).get("id"),
                    "unit_cost": (
                        (variant.get("inventoryItem") or {})
                        .get("unitCost") or {}
                    ).get("amount"),
                    "cost_currency": (
                        (variant.get("inventoryItem") or {})
                        .get("unitCost") or {}
                    ).get("currencyCode"),
                }
                for variant in variants
            ],
        })

    return products


def sync_products(db: Session):
    products = fetch_products()

    synced_products = []

    for product_data in products:
        shopify_id = product_data["shopify_id"]

        existing_product = (
            db.query(ShopifyProduct)
            .filter(
                ShopifyProduct.shopify_id == shopify_id
            )
            .first()
        )

        if existing_product:
            existing_product.title = product_data["title"]
            existing_product.status = product_data["status"]
            existing_product.total_inventory = (
                product_data["total_inventory"]
            )
            existing_product.variants = (
                product_data["variants"]
            )

            synced_product = existing_product

        else:
            synced_product = ShopifyProduct(
                shopify_id=product_data["shopify_id"],
                title=product_data["title"],
                status=product_data["status"],
                total_inventory=product_data["total_inventory"],
                variants=product_data["variants"],
            )

            db.add(synced_product)

        synced_products.append(synced_product)

    db.commit()

    return synced_products