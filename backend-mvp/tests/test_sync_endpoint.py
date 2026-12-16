
from datetime import datetime, timezone

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app import models, saas_models
from app.database import Base
from app.models import ShopifyCustomer, ShopifyOrder, ShopifyProduct
from app.routers import sync
from app.saas_models import (
    BusinessDB,
    BusinessMembershipDB,
    IntegrationConnectionDB,
    StoreDB,
)
from app.security import get_current_user
from app.tenant_access import get_db_session


TEST_USER = {
    "sub": "sync-test-user",
    "email": "sync-test@example.com",
    "role": "authenticated",
}


@pytest.fixture
def sync_setup(test_db):
    app = FastAPI()
    app.include_router(sync.router)

    def override_get_db():
        yield test_db

    app.dependency_overrides[sync.get_db] = override_get_db
    app.dependency_overrides[get_db_session] = override_get_db
    app.dependency_overrides[get_current_user] = lambda: TEST_USER

    business = BusinessDB(
        name="Sync Test Business",
        created_by=TEST_USER["sub"],
    )
    test_db.add(business)
    test_db.flush()

    membership = BusinessMembershipDB(
        business_id=business.id,
        user_id=TEST_USER["sub"],
        role="owner",
    )
    test_db.add(membership)

    store = StoreDB(
        business_id=business.id,
        name="Sync Test Store",
        platform="shopify",
        external_store_id="sync-test-store",
        domain="sync-test.myshopify.com",
    )
    test_db.add(store)
    test_db.commit()
    test_db.refresh(store)

    with TestClient(app) as client:
        yield client, test_db, store

    app.dependency_overrides.clear()


def add_shopify_connection(db, store, status="connected"):
    connection = IntegrationConnectionDB(
        store_id=store.id,
        provider="shopify",
        credentials_encrypted="test-encrypted-credentials",
        scopes=[],
        status=status,
    )
    db.add(connection)
    db.commit()
    db.refresh(connection)
    return connection


class FakeShopifyClient:
    def __init__(self, shop_domain, access_token, api_version):
        self.shop_domain = shop_domain
        self.access_token = access_token
        self.api_version = api_version

    async def query(self, query, variables):
        if "query Products" in query:
            return {
                "data": {
                    "products": {
                        "nodes": [
                            {
                                "id": "gid://shopify/Product/1",
                                "title": "Test Product",
                                "status": "ACTIVE",
                                "totalInventory": 12,
                                "variants": {
                                    "nodes": [
                                        {
                                            "id": "gid://shopify/ProductVariant/1",
                                            "title": "Default",
                                            "sku": "TEST-001",
                                            "price": "25.00",
                                            "inventoryQuantity": 12,
                                            "inventoryItem": {
                                                "unitCost": {
                                                    "amount": "10.00",
                                                    "currencyCode": "USD",
                                                }
                                            },
                                        }
                                    ],
                                    "pageInfo": {
                                        "hasNextPage": False,
                                        "endCursor": None,
                                    },
                                },
                            }
                        ],
                        "pageInfo": {
                            "hasNextPage": False,
                            "endCursor": None,
                        },
                    }
                }
            }

        if "query Orders" in query:
            return {
                "data": {
                    "orders": {
                        "nodes": [
                            {
                                "id": "gid://shopify/Order/1",
                                "name": "#1001",
                                "createdAt": "2026-12-01T10:00:00Z",
                                "totalPriceSet": {
                                    "shopMoney": {
                                        "amount": "50.00",
                                        "currencyCode": "USD",
                                    }
                                },
                                "customer": {
                                    "id": "gid://shopify/Customer/1",
                                    "firstName": "Test",
                                    "lastName": "Customer",
                                    "email": "customer@example.com",
                                },
                                "lineItems": {
                                    "nodes": [
                                        {
                                            "title": "Test Product",
                                            "quantity": 2,
                                            "sku": "TEST-001",
                                            "product": {
                                                "id": "gid://shopify/Product/1",
                                                "title": "Test Product",
                                            },
                                            "variant": {
                                                "id": "gid://shopify/ProductVariant/1",
                                                "price": "25.00",
                                            },
                                            "originalUnitPriceSet": {
                                                "shopMoney": {
                                                    "amount": "25.00",
                                                    "currencyCode": "USD",
                                                }
                                            },
                                        }
                                    ],
                                    "pageInfo": {
                                        "hasNextPage": False,
                                        "endCursor": None,
                                    },
                                },
                            }
                        ],
                        "pageInfo": {
                            "hasNextPage": False,
                            "endCursor": None,
                        },
                    }
                }
            }

        if "query Customers" in query:
            return {
                "data": {
                    "customers": {
                        "nodes": [
                            {
                                "id": "gid://shopify/Customer/1",
                                "firstName": "Test",
                                "lastName": "Customer",
                                "email": "customer@example.com",
                                "numberOfOrders": 1,
                                "amountSpent": {
                                    "amount": "50.00",
                                    "currencyCode": "USD",
                                },
                            }
                        ],
                        "pageInfo": {
                            "hasNextPage": False,
                            "endCursor": None,
                        },
                    }
                }
            }

        raise AssertionError("Unexpected Shopify query")


def test_sync_requires_authentication(test_db):
    app = FastAPI()
    app.include_router(sync.router)

    def override_get_db():
        yield test_db

    app.dependency_overrides[sync.get_db] = override_get_db
    app.dependency_overrides[get_db_session] = override_get_db

    with TestClient(app) as client:
        response = client.post("/sync/shopify/1")

    assert response.status_code == 401
    app.dependency_overrides.clear()


def test_sync_rejects_store_without_access(sync_setup):
    client, db, store = sync_setup

    db.query(BusinessMembershipDB).filter_by(
        business_id=store.business_id,
        user_id=TEST_USER["sub"],
    ).delete()
    db.commit()

    response = client.post(f"/sync/shopify/{store.id}")

    assert response.status_code == 403


def test_sync_viewer_cannot_manage_integrations(sync_setup):
    client, db, store = sync_setup

    membership = db.query(BusinessMembershipDB).filter_by(
        business_id=store.business_id,
        user_id=TEST_USER["sub"],
    ).first()

    membership.role = "viewer"
    db.commit()

    response = client.post(f"/sync/shopify/{store.id}")

    assert response.status_code == 403


def test_sync_rejects_missing_shopify_connection(sync_setup):
    client, db, store = sync_setup

    response = client.post(f"/sync/shopify/{store.id}")

    assert response.status_code == 409
    assert "credentials are not configured" in response.json()["detail"]


def test_sync_rejects_connection_already_syncing(sync_setup):
    client, db, store = sync_setup

    add_shopify_connection(
        db,
        store,
        status="syncing",
    )

    response = client.post(f"/sync/shopify/{store.id}")

    assert response.status_code == 409


def test_sync_successfully_saves_shopify_data(
    sync_setup,
    monkeypatch,
):
    client, db, store = sync_setup

    connection = add_shopify_connection(db, store)

    monkeypatch.setattr(
        sync,
        "decrypt_secret",
        lambda value: (
            '{"shop_domain":"sync-test.myshopify.com",'
            '"access_token":"test-token",'
            '"api_version":"2025-10"}'
        ),
    )

    monkeypatch.setattr(
        sync,
        "ShopifyAdminClient",
        FakeShopifyClient,
    )

    response = client.post(f"/sync/shopify/{store.id}")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "completed"
    assert data["store_id"] == store.id
    assert data["products_synced"] == 1
    assert data["orders_synced"] == 1
    assert data["customers_synced"] == 1

    product = db.query(ShopifyProduct).filter_by(
        store_id=store.id,
        shopify_id="gid://shopify/Product/1",
    ).first()

    assert product is not None
    assert product.title == "Test Product"
    assert product.total_inventory == 12
    assert product.variants[0]["unit_cost"] == 10.0

    order = db.query(ShopifyOrder).filter_by(
        store_id=store.id,
        shopify_id="gid://shopify/Order/1",
    ).first()

    assert order is not None
    assert order.order_name == "#1001"
    assert order.total_price == 50.0
    assert order.line_items[0]["quantity"] == 2

    customer = db.query(ShopifyCustomer).filter_by(
        store_id=store.id,
        shopify_id="gid://shopify/Customer/1",
    ).first()

    assert customer is not None
    assert customer.email == "customer@example.com"
    assert customer.amount_spent == 50.0

    db.refresh(connection)
    assert connection.status == "connected"
    assert connection.last_error is None
    assert connection.last_synced_at is not None


def test_sync_records_failure_when_shopify_client_fails(
    sync_setup,
    monkeypatch,
):
    client, db, store = sync_setup

    connection = add_shopify_connection(db, store)

    monkeypatch.setattr(
        sync,
        "decrypt_secret",
        lambda value: (
            '{"shop_domain":"sync-test.myshopify.com",'
            '"access_token":"test-token"}'
        ),
    )

    class FailingShopifyClient:
        def __init__(self, *args, **kwargs):
            pass

        async def query(self, query, variables):
            raise RuntimeError("Simulated Shopify failure")

    monkeypatch.setattr(
        sync,
        "ShopifyAdminClient",
        FailingShopifyClient,
    )

    response = client.post(f"/sync/shopify/{store.id}")

    assert response.status_code == 502
    assert "Shopify synchronisation failed" in response.json()["detail"]

    db.refresh(connection)
    assert connection.status == "error"
    assert "RuntimeError" in connection.last_error


def test_sync_rejects_non_shopify_store(sync_setup):
    client, db, store = sync_setup

    store.platform = "woocommerce"
    db.commit()

    response = client.post(f"/sync/shopify/{store.id}")

    assert response.status_code == 404
    assert response.json()["detail"] == "Shopify store not found"


def test_sync_rejects_inactive_store(sync_setup):
    client, db, store = sync_setup

    store.is_active = False
    db.commit()

    response = client.post(f"/sync/shopify/{store.id}")

    assert response.status_code == 404
    assert response.json()["detail"] == "Store not found"
