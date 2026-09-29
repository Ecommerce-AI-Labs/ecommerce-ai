from datetime import datetime

from sqlalchemy.orm import Session

from app.models import ShopifyProduct, ShopifyOrder, ShopifyCustomer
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
ORDERS_QUERY = """
query {
    orders(first: 5) {
        nodes {
            id
            name
            createdAt
            totalPriceSet {
                shopMoney {
                    amount
                    currencyCode
                }
            }
            customer {
                id
                firstName
                lastName
                email
            }
            lineItems(first: 10) {
                nodes {
                    title
                    quantity
                    originalUnitPriceSet {
                        shopMoney {
                            amount
                            currencyCode
                        }
                    }
                    variant {
                        id
                        title
                        product {
                            id
                            title
                        }
                    }
                }
            }
        }
    }
}
"""
CUSTOMERS_QUERY = """
query {
    customers(first: 10) {
        nodes {
            id
            firstName
            lastName
            email
            numberOfOrders
            amountSpent {
                amount
                currencyCode
            }
        }
    }
}
"""
def fetch_orders():
    client = ShopifyClient()

    data = client.query(ORDERS_QUERY)

    orders = []

    nodes = (
        data
        .get("data", {})
        .get("orders", {})
        .get("nodes", [])
    )

    for order in nodes:
        customer = order.get("customer")

        orders.append({
            "shopify_id": order.get("id"),
            "order_name": order.get("name"),
            "created_at": order.get("createdAt"),
            "total_price": (
                order.get("totalPriceSet", {})
                .get("shopMoney", {})
                .get("amount")
            ),
            "currency": (
                order.get("totalPriceSet", {})
                .get("shopMoney", {})
                .get("currencyCode")
            ),
            "customer_id": (
                customer.get("id")
                if customer
                else None
            ),
            "customer_name": (
                f"{customer.get('firstName', '')} "
                f"{customer.get('lastName', '')}"
            ).strip()
            if customer
            else None,
            "customer_email": (
                customer.get("email")
                if customer
                else None
            ),
            "line_items": [
                {
                    "title": item.get("title"),
                    "quantity": item.get("quantity"),
                    "price": (
                        item.get("originalUnitPriceSet", {})
                        .get("shopMoney", {})
                        .get("amount")
                    ),
                    "currency": (
                        item.get("originalUnitPriceSet", {})
                        .get("shopMoney", {})
                        .get("currencyCode")
                    ),
                    "variant_id": (
                        item.get("variant") or {}
                    ).get("id"),
                    "variant_title": (
                        item.get("variant") or {}
                    ).get("title"),
                    "product_id": (
                        (item.get("variant") or {})
                        .get("product") or {}
                    ).get("id"),
                    "product_title": (
                        (item.get("variant") or {})
                        .get("product") or {}
                    ).get("title"),
                }
                for item in (
                    order.get("lineItems", {})
                    .get("nodes", [])
                )
            ],
        })

    return orders
def sync_orders(db: Session):
    orders = fetch_orders()

    synced_orders = []

    for order_data in orders:
        shopify_id = order_data["shopify_id"]

        existing_order = (
            db.query(ShopifyOrder)
            .filter(
                ShopifyOrder.shopify_id == shopify_id
            )
            .first()
        )

        created_at = datetime.fromisoformat(
            order_data["created_at"].replace("Z", "+00:00")
        )

        total_price = float(
            order_data["total_price"]
        )

        if existing_order:
            existing_order.order_name = (
                order_data["order_name"]
            )

            existing_order.created_at = created_at

            existing_order.total_price = total_price

            existing_order.currency = (
                order_data["currency"]
            )

            existing_order.customer_id = (
                order_data["customer_id"]
            )

            existing_order.customer_name = (
                order_data["customer_name"]
            )

            existing_order.customer_email = (
                order_data["customer_email"]
            )

            existing_order.line_items = (
                order_data["line_items"]
            )

            synced_order = existing_order

        else:
            synced_order = ShopifyOrder(
                shopify_id=order_data["shopify_id"],
                order_name=order_data["order_name"],
                created_at=created_at,
                total_price=total_price,
                currency=order_data["currency"],
                customer_id=order_data["customer_id"],
                customer_name=order_data["customer_name"],
                customer_email=order_data["customer_email"],
                line_items=order_data["line_items"],
            )

            db.add(synced_order)

        synced_orders.append(synced_order)

    db.commit()

    return synced_orders
def fetch_customers():
    client = ShopifyClient()
    data = client.query(CUSTOMERS_QUERY)

    customers = []

    nodes = (
        data
        .get("data", {})
        .get("customers", {})
        .get("nodes", [])
    )

    for customer in nodes:
        amount_spent = (
            customer.get("amountSpent") or {}
        )

        customers.append({
            "shopify_id": customer.get("id"),
            "first_name": customer.get("firstName"),
            "last_name": customer.get("lastName"),
            "email": customer.get("email"),
            "number_of_orders": int(
                customer.get("numberOfOrders", 0)
            ),
            "amount_spent": float(
                amount_spent.get("amount", 0)
            ),
            "currency": amount_spent.get(
                "currencyCode"
            ),
        })

    return customers


def sync_customers(db: Session):
    customers = fetch_customers()

    synced_customers = []

    for customer_data in customers:
        shopify_id = customer_data["shopify_id"]

        existing_customer = (
            db.query(ShopifyCustomer)
            .filter(
                ShopifyCustomer.shopify_id == shopify_id
            )
            .first()
        )

        if existing_customer:
            existing_customer.first_name = (
                customer_data["first_name"]
            )
            existing_customer.last_name = (
                customer_data["last_name"]
            )
            existing_customer.email = (
                customer_data["email"]
            )
            existing_customer.number_of_orders = (
                customer_data["number_of_orders"]
            )
            existing_customer.amount_spent = (
                customer_data["amount_spent"]
            )
            existing_customer.currency = (
                customer_data["currency"]
            )

            synced_customer = existing_customer

        else:
            synced_customer = ShopifyCustomer(
                shopify_id=customer_data["shopify_id"],
                first_name=customer_data["first_name"],
                last_name=customer_data["last_name"],
                email=customer_data["email"],
                number_of_orders=customer_data[
                    "number_of_orders"
                ],
                amount_spent=customer_data[
                    "amount_spent"
                ],
                currency=customer_data["currency"],
            )

            db.add(synced_customer)

        synced_customers.append(synced_customer)

    db.commit()

    return synced_customers