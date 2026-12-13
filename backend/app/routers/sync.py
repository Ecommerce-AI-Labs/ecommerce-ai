
import json
from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.security import get_current_user
from app.saas_models import (
    StoreDB,
    IntegrationConnectionDB,
    BusinessMembershipDB,
    AgencyClientDB,
)
from app.models import (
    ShopifyProduct,
    ShopifyOrder,
    ShopifyCustomer,
)
from app.services.encryption import decrypt_secret
from app.integrations.shopify_admin import ShopifyAdminClient


router = APIRouter(
    prefix="/sync",
    tags=["Data Synchronisation"],
)


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


def utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def parse_shopify_datetime(value: str | None) -> datetime:
    if not value:
        return utc_now()

    parsed = datetime.fromisoformat(
        value.replace("Z", "+00:00")
    )

    if parsed.tzinfo is not None:
        parsed = parsed.astimezone(timezone.utc).replace(
            tzinfo=None
        )

    return parsed


def get_money_amount(money: dict | None) -> float:
    if not money:
        return 0.0

    return float(money.get("amount") or 0)


def get_connection_access(
    db: Session,
    business_id: int,
    user_id: str,
) -> bool:

    membership = (
        db.query(BusinessMembershipDB)
        .filter_by(
            business_id=business_id,
            user_id=user_id,
        )
        .first()
    )

    agency = (
        db.query(AgencyClientDB)
        .filter_by(
            business_id=business_id,
            agency_user_id=user_id,
        )
        .filter(
            AgencyClientDB.approved_at.isnot(None)
        )
        .first()
    )

    if membership:
        return membership.role in {
            "owner",
            "admin",
            "manager",
        }

    if agency:
        return agency.access_level == "manager"

    return False


async def fetch_all_pages(
    client: ShopifyAdminClient,
    query: str,
    resource_key: str,
    page_size: int = 100,
) -> list[dict[str, Any]]:

    results = []
    cursor = None

    while True:

        data = await client.query(
            query,
            {
                "first": page_size,
                "after": cursor,
            },
        )

        resource = (
            data.get("data", {})
            .get(resource_key, {})
        )

        nodes = resource.get("nodes", [])

        results.extend(nodes)

        page_info = resource.get(
            "pageInfo",
            {},
        )

        if not page_info.get("hasNextPage"):
            break

        cursor = page_info.get("endCursor")

        if not cursor:
            raise RuntimeError(
                f"Shopify pagination failed for {resource_key}"
            )

    return results


PRODUCT_QUERY = """
query Products($first: Int!, $after: String) {
    products(first: $first, after: $after) {
        nodes {
            id
            title
            status
            totalInventory
            variants(first: 100) {
                nodes {
                    id
                    title
                    sku
                    price
                    inventoryQuantity
                    inventoryItem {
                        unitCost {
                            amount
                            currencyCode
                        }
                    }
                }
            }
        }
        pageInfo {
            hasNextPage
            endCursor
        }
    }
}
"""


ORDER_QUERY = """
query Orders($first: Int!, $after: String) {
    orders(
        first: $first,
        after: $after,
        sortKey: CREATED_AT,
        reverse: true
    ) {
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
            lineItems(first: 100) {
                nodes {
                    title
                    quantity
                    sku
                    product {
                        id
                        title
                    }
                    variant {
                        id
                        price
                    }
                    originalUnitPriceSet {
                        shopMoney {
                            amount
                            currencyCode
                        }
                    }
                }
            }
        }
        pageInfo {
            hasNextPage
            endCursor
        }
    }
}
"""


CUSTOMER_QUERY = """
query Customers($first: Int!, $after: String) {
    customers(first: $first, after: $after) {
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
        pageInfo {
            hasNextPage
            endCursor
        }
    }
}
"""


def save_products(
    db: Session,
    store_id: int,
    products: list[dict],
) -> int:

    saved = 0

    for item in products:

        shopify_id = item.get("id")

        if not shopify_id:
            continue

        row = (
            db.query(ShopifyProduct)
            .filter_by(
                store_id=store_id,
                shopify_id=shopify_id,
            )
            .first()
        )

        variants_data = (
            item.get("variants", {})
            .get("nodes", [])
        )

        variants = []

        for variant in variants_data:

            inventory_item = (
                variant.get("inventoryItem") or {}
            )

            unit_cost_data = (
                inventory_item.get("unitCost") or {}
            )

            variants.append({
                "shopify_id": variant.get("id"),
                "title": variant.get("title"),
                "sku": variant.get("sku"),
                "price": float(
                    variant.get("price") or 0
                ),
                "inventory_quantity": int(
                    variant.get("inventoryQuantity") or 0
                ),
                "unit_cost": (
                    float(unit_cost_data["amount"])
                    if unit_cost_data.get("amount") is not None
                    else None
                ),
                "currency": unit_cost_data.get(
                    "currencyCode"
                ),
            })

        if not row:

            row = ShopifyProduct(
                store_id=store_id,
                shopify_id=shopify_id,
            )

            db.add(row)

        row.title = item.get("title") or "Untitled product"
        row.status = item.get("status")
        row.total_inventory = int(
            item.get("totalInventory") or 0
        )
        row.variants = variants

        saved += 1

    return saved


def save_orders(
    db: Session,
    store_id: int,
    orders: list[dict],
) -> int:

    saved = 0

    for item in orders:

        shopify_id = item.get("id")

        if not shopify_id:
            continue

        row = (
            db.query(ShopifyOrder)
            .filter_by(
                store_id=store_id,
                shopify_id=shopify_id,
            )
            .first()
        )

        price_data = (
            item.get("totalPriceSet", {})
            .get("shopMoney", {})
        )

        customer = item.get("customer") or {}

        line_items_data = (
            item.get("lineItems", {})
            .get("nodes", [])
        )

        line_items = []

        for line in line_items_data:

            product = line.get("product") or {}
            variant = line.get("variant") or {}

            unit_price = (
                line.get("originalUnitPriceSet", {})
                .get("shopMoney", {})
            )

            line_items.append({
                "product_id": product.get("id"),
                "product_title": (
                    product.get("title")
                    or line.get("title")
                    or "Unknown Product"
                ),
                "title": line.get("title"),
                "variant_id": variant.get("id"),
                "sku": line.get("sku"),
                "quantity": int(
                    line.get("quantity") or 0
                ),
                "price": get_money_amount(unit_price),
            })

        customer_name = " ".join(
            part for part in [
                customer.get("firstName"),
                customer.get("lastName"),
            ]
            if part
        ).strip()

        if not row:

            row = ShopifyOrder(
                store_id=store_id,
                shopify_id=shopify_id,
            )

            db.add(row)

        row.order_name = (
            item.get("name") or shopify_id
        )

        row.created_at = parse_shopify_datetime(
            item.get("createdAt")
        )

        row.total_price = get_money_amount(
            price_data
        )

        row.currency = (
            price_data.get("currencyCode")
            or "USD"
        )

        row.customer_id = customer.get("id")
        row.customer_name = customer_name or None
        row.customer_email = customer.get("email")
        row.line_items = line_items

        saved += 1

    return saved


def save_customers(
    db: Session,
    store_id: int,
    customers: list[dict],
) -> int:

    saved = 0

    for item in customers:

        shopify_id = item.get("id")

        if not shopify_id:
            continue

        row = (
            db.query(ShopifyCustomer)
            .filter_by(
                store_id=store_id,
                shopify_id=shopify_id,
            )
            .first()
        )

        amount_spent = (
            item.get("amountSpent") or {}
        )

        if not row:

            row = ShopifyCustomer(
                store_id=store_id,
                shopify_id=shopify_id,
            )

            db.add(row)

        row.first_name = item.get("firstName")
        row.last_name = item.get("lastName")
        row.email = item.get("email")

        row.number_of_orders = int(
            item.get("numberOfOrders") or 0
        )

        row.amount_spent = get_money_amount(
            amount_spent
        )

        row.currency = amount_spent.get(
            "currencyCode"
        )

        saved += 1

    return saved


@router.post("/shopify/{store_id}")
async def sync_shopify_store(
    store_id: int,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    store = (
        db.query(StoreDB)
        .filter_by(
            id=store_id,
            is_active=True,
            platform="shopify",
        )
        .first()
    )

    if not store:
        raise HTTPException(
            status_code=404,
            detail="Shopify store not found",
        )

    user_id = str(user["sub"])

    if not get_connection_access(
        db,
        store.business_id,
        user_id,
    ):
        raise HTTPException(
            status_code=403,
            detail="Integration management permission required",
        )

    connection = (
        db.query(IntegrationConnectionDB)
        .filter_by(
            store_id=store_id,
            provider="shopify",
        )
        .first()
    )

    if (
        not connection
        or not connection.credentials_encrypted
        or connection.status not in {
            "configured",
            "connected",
            "error",
        }
    ):
        raise HTTPException(
            status_code=409,
            detail="Shopify credentials are not configured",
        )

    try:

        credentials = json.loads(
            decrypt_secret(
                connection.credentials_encrypted
            )
        )

        client = ShopifyAdminClient(
            credentials.get("shop_domain")
            or store.domain
            or "",
            credentials.get("access_token")
            or "",
            credentials.get("api_version", "2025-10"),
        )

        connection.status = "syncing"
        connection.last_error = None
        db.commit()

        products = await fetch_all_pages(
            client,
            PRODUCT_QUERY,
            "products",
        )

        orders = await fetch_all_pages(
            client,
            ORDER_QUERY,
            "orders",
        )

        customers = await fetch_all_pages(
            client,
            CUSTOMER_QUERY,
            "customers",
        )

        product_count = save_products(
            db,
            store_id,
            products,
        )

        order_count = save_orders(
            db,
            store_id,
            orders,
        )

        customer_count = save_customers(
            db,
            store_id,
            customers,
        )

        connection.last_synced_at = utc_now()
        connection.last_error = None
        connection.status = "connected"

        db.commit()

        return {
            "status": "completed",
            "store_id": store_id,
            "products_synced": product_count,
            "orders_synced": order_count,
            "customers_synced": customer_count,
            "synced_at": connection.last_synced_at,
        }

    except Exception as exc:

        db.rollback()

        connection = (
            db.query(IntegrationConnectionDB)
            .filter_by(
                store_id=store_id,
                provider="shopify",
            )
            .first()
        )

        if connection:

            connection.status = "error"
            connection.last_error = (
                f"Synchronisation failed: {type(exc).__name__}"
            )

            db.commit()

        raise HTTPException(
            status_code=502,
            detail="Shopify synchronisation failed. Check the integration connection and permissions.",
        ) from exc
