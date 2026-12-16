
from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.config import settings
from app.security import get_current_user
from app.tenant_access import (
    ensure_business_permission,
    require_store_access,
)
from app.saas_models import (
    StoreDB,
    IntegrationConnectionDB,
)
from app.models import (
    ShopifyProduct,
    ShopifyOrder,
    ShopifyCustomer,
)
from app.services.encryption import decrypt_secret
from app.services.analytics_snapshots import save_daily_snapshot
from integrations.shopify.analytics import get_shopify_analytics
from app.integrations.shopify_admin import ShopifyAdminClient


logger = logging.getLogger(__name__)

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

    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))

    if parsed.tzinfo is not None:
        parsed = parsed.astimezone(timezone.utc).replace(tzinfo=None)

    return parsed


def get_money_amount(money: dict | None) -> float:
    if not isinstance(money, dict):
        return 0.0

    amount = money.get("amount")

    if amount is None:
        return 0.0

    return float(amount)


# ============================================================
# TOP-LEVEL PAGINATION
# ============================================================

async def fetch_all_pages(
    client: ShopifyAdminClient,
    query: str,
    resource_key: str,
    page_size: int = 250,
) -> list[dict[str, Any]]:

    results: list[dict[str, Any]] = []
    cursor = None
    seen_cursors = set()

    while True:
        data = await client.query(
            query,
            {
                "first": page_size,
                "after": cursor,
            },
        )

        resource = data.get("data", {}).get(resource_key)

        if not isinstance(resource, dict):
            raise RuntimeError(
                f"Shopify returned invalid {resource_key} data"
            )

        nodes = resource.get("nodes") or []

        if not isinstance(nodes, list):
            raise RuntimeError(
                f"Shopify returned invalid {resource_key} nodes"
            )

        results.extend(
            node for node in nodes
            if isinstance(node, dict)
        )

        page_info = resource.get("pageInfo") or {}

        if not page_info.get("hasNextPage"):
            break

        cursor = page_info.get("endCursor")

        if not cursor or cursor in seen_cursors:
            raise RuntimeError(
                f"Shopify pagination failed for {resource_key}"
            )

        seen_cursors.add(cursor)

    return results


# ============================================================
# SHOPIFY GRAPHQL QUERIES
# ============================================================

PRODUCT_QUERY = """
query Products($first: Int!, $after: String) {
    products(first: $first, after: $after) {
        nodes {
            id
            title
            status
            totalInventory
            variants(first: 250) {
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
                pageInfo {
                    hasNextPage
                    endCursor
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


PRODUCT_VARIANTS_QUERY = """
query ProductVariants($id: ID!, $first: Int!, $after: String) {
    product(id: $id) {
        variants(first: $first, after: $after) {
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
            pageInfo {
                hasNextPage
                endCursor
            }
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
            lineItems(first: 250) {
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
                pageInfo {
                    hasNextPage
                    endCursor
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


ORDER_LINE_ITEMS_QUERY = """
query OrderLineItems($id: ID!, $first: Int!, $after: String) {
    order(id: $id) {
        lineItems(first: $first, after: $after) {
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
            pageInfo {
                hasNextPage
                endCursor
            }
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


# ============================================================
# NESTED PAGINATION
# ============================================================

async def complete_product_variants(
    client: ShopifyAdminClient,
    products: list[dict[str, Any]],
) -> None:

    for product in products:
        product_id = product.get("id")

        if not product_id:
            continue

        connection = product.get("variants") or {}
        variants = list(connection.get("nodes") or [])
        page_info = connection.get("pageInfo") or {}

        cursor = page_info.get("endCursor")
        seen_cursors = set()

        while page_info.get("hasNextPage"):
            if not cursor or cursor in seen_cursors:
                raise RuntimeError(
                    "Shopify variant pagination failed"
                )

            seen_cursors.add(cursor)

            data = await client.query(
                PRODUCT_VARIANTS_QUERY,
                {
                    "id": product_id,
                    "first": 250,
                    "after": cursor,
                },
            )

            product_data = data.get("data", {}).get("product")

            if not isinstance(product_data, dict):
                raise RuntimeError(
                    "Shopify product could not be retrieved"
                )

            connection = product_data.get("variants") or {}
            new_nodes = connection.get("nodes") or []

            if not isinstance(new_nodes, list):
                raise RuntimeError(
                    "Shopify returned invalid product variants"
                )

            variants.extend(
                node for node in new_nodes
                if isinstance(node, dict)
            )

            page_info = connection.get("pageInfo") or {}
            cursor = page_info.get("endCursor")

        product["variants"] = {
            "nodes": variants,
            "pageInfo": page_info,
        }


async def complete_order_line_items(
    client: ShopifyAdminClient,
    orders: list[dict[str, Any]],
) -> None:

    for order in orders:
        order_id = order.get("id")

        if not order_id:
            continue

        connection = order.get("lineItems") or {}
        line_items = list(connection.get("nodes") or [])
        page_info = connection.get("pageInfo") or {}

        cursor = page_info.get("endCursor")
        seen_cursors = set()

        while page_info.get("hasNextPage"):
            if not cursor or cursor in seen_cursors:
                raise RuntimeError(
                    "Shopify order line-item pagination failed"
                )

            seen_cursors.add(cursor)

            data = await client.query(
                ORDER_LINE_ITEMS_QUERY,
                {
                    "id": order_id,
                    "first": 250,
                    "after": cursor,
                },
            )

            order_data = data.get("data", {}).get("order")

            if not isinstance(order_data, dict):
                raise RuntimeError(
                    "Shopify order could not be retrieved"
                )

            connection = order_data.get("lineItems") or {}
            new_nodes = connection.get("nodes") or []

            if not isinstance(new_nodes, list):
                raise RuntimeError(
                    "Shopify returned invalid order line items"
                )

            line_items.extend(
                node for node in new_nodes
                if isinstance(node, dict)
            )

            page_info = connection.get("pageInfo") or {}
            cursor = page_info.get("endCursor")

        order["lineItems"] = {
            "nodes": line_items,
            "pageInfo": page_info,
        }


# ============================================================
# SAVE PRODUCTS
# ============================================================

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
            item.get("variants") or {}
        ).get("nodes") or []

        variants = []

        for variant in variants_data:
            inventory_item = variant.get("inventoryItem") or {}
            unit_cost_data = inventory_item.get("unitCost") or {}
            unit_cost = unit_cost_data.get("amount")

            variants.append({
                "shopify_id": variant.get("id"),
                "title": variant.get("title"),
                "sku": variant.get("sku"),
                "price": float(variant.get("price") or 0),
                "inventory_quantity": (
                    int(variant.get("inventoryQuantity"))
                    if variant.get("inventoryQuantity") is not None
                    else None
                ),
                "unit_cost": (
                    float(unit_cost)
                    if unit_cost is not None
                    else None
                ),
                "currency": unit_cost_data.get("currencyCode"),
            })

        if row is None:
            row = ShopifyProduct(
                store_id=store_id,
                shopify_id=shopify_id,
            )
            db.add(row)

        row.title = item.get("title") or "Untitled product"
        row.status = item.get("status")
        row.total_inventory = (
            int(item.get("totalInventory"))
            if item.get("totalInventory") is not None
            else None
        )
        row.variants = variants

        saved += 1

    return saved


# ============================================================
# SAVE ORDERS
# ============================================================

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
            item.get("totalPriceSet", {}).get("shopMoney", {})
        )

        customer = item.get("customer") or {}

        line_items_data = (
            item.get("lineItems") or {}
        ).get("nodes") or []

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
                "quantity": int(line.get("quantity") or 0),
                "price": get_money_amount(unit_price),
            })

        customer_name = " ".join(
            part
            for part in (
                customer.get("firstName"),
                customer.get("lastName"),
            )
            if part
        ).strip()

        if row is None:
            row = ShopifyOrder(
                store_id=store_id,
                shopify_id=shopify_id,
            )
            db.add(row)

        row.order_name = item.get("name") or shopify_id
        row.created_at = parse_shopify_datetime(
            item.get("createdAt")
        )
        row.total_price = get_money_amount(price_data)
        row.currency = price_data.get("currencyCode") or "USD"
        row.customer_id = customer.get("id")
        row.customer_name = customer_name or None
        row.customer_email = customer.get("email")
        row.line_items = line_items

        saved += 1

    return saved


# ============================================================
# SAVE CUSTOMERS
# ============================================================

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

        amount_spent = item.get("amountSpent") or {}

        if row is None:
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
        row.amount_spent = get_money_amount(amount_spent)
        row.currency = amount_spent.get("currencyCode")

        saved += 1

    return saved


# ============================================================
# SHOPIFY STORE SYNCHRONISATION
# ============================================================

@router.post("/shopify/{store_id}")
async def sync_shopify_store(
    store_id: int,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    access = require_store_access(
        store_id=store_id,
        user=user,
        db=db,
    )

    ensure_business_permission(
        access=access,
        permission="manage_integrations",
    )

    store = (
        db.query(StoreDB)
        .filter(
            StoreDB.id == store_id,
            StoreDB.is_active.is_(True),
            StoreDB.platform == "shopify",
        )
        .first()
    )

    if store is None:
        raise HTTPException(
            status_code=404,
            detail="Shopify store not found",
        )

    connection = (
        db.query(IntegrationConnectionDB)
        .filter_by(
            store_id=store_id,
            provider="shopify",
        )
        .with_for_update()
        .first()
    )

    if (
        connection is None
        or not connection.credentials_encrypted
        or connection.status not in {
            "configured",
            "connected",
            "error",
        }
    ):
        raise HTTPException(
            status_code=409,
            detail=(
                "Shopify credentials are not configured "
                "or a sync is already running"
            ),
        )

    try:
        credentials = json.loads(
            decrypt_secret(connection.credentials_encrypted)
        )

        client = ShopifyAdminClient(
            credentials.get("shop_domain")
            or store.domain
            or "",
            credentials.get("access_token")
            or "",
            settings.shopify_api_version,
        )

        connection.status = "syncing"
        connection.last_error = None
        db.commit()

        products = await fetch_all_pages(
            client,
            PRODUCT_QUERY,
            "products",
        )

        await complete_product_variants(client, products)

        orders = await fetch_all_pages(
            client,
            ORDER_QUERY,
            "orders",
        )

        await complete_order_line_items(client, orders)

        customers = await fetch_all_pages(
            client,
            CUSTOMER_QUERY,
            "customers",
        )

        product_count = save_products(db, store_id, products)
        order_count = save_orders(db, store_id, orders)
        customer_count = save_customers(db, store_id, customers)

        # Commit the actual Shopify data before attempting snapshots.
        connection.last_synced_at = utc_now()
        connection.last_error = None
        connection.status = "connected"

        synced_at = connection.last_synced_at

        db.commit()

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

        if connection is not None:
            connection.status = "error"
            connection.last_error = (
                f"Synchronisation failed: {type(exc).__name__}"
            )

            db.commit()

        logger.exception(
            "Shopify synchronisation failed for store %s",
            store_id,
        )

        raise HTTPException(
            status_code=502,
            detail=(
                "Shopify synchronisation failed. "
                "Check the integration connection and permissions."
            ),
        ) from exc

    # Snapshot generation is deliberately separate from the sync transaction.
    snapshot_status = "created_or_updated"

    try:
        snapshot_analytics = get_shopify_analytics(db, store_id)

        save_daily_snapshot(
            db,
            store_id,
            snapshot_analytics,
        )

        db.commit()

    except Exception:
        db.rollback()
        snapshot_status = "failed"

        logger.exception(
            "Daily snapshot generation failed for store %s",
            store_id,
        )

    return {
        "status": "completed",
        "store_id": store_id,
        "products_synced": product_count,
        "orders_synced": order_count,
        "customers_synced": customer_count,
        "synced_at": synced_at,
        "snapshot_status": snapshot_status,
    }
