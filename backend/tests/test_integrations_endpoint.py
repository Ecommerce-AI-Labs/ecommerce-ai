
import json

import pytest
from cryptography.fernet import Fernet
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.routers import integrations
from app.config import settings
from app.security import get_current_user
from app.saas_models import (
    BusinessDB,
    BusinessMembershipDB,
    StoreDB,
    IntegrationConnectionDB,
)
from app.tenant_access import get_db_session
from app.services.encryption import decrypt_secret


TEST_USER = {
    "sub": "integration-test-user",
    "email": "integration@example.com",
    "role": "authenticated",
}


@pytest.fixture
def integration_client(test_db, monkeypatch):
    app = FastAPI()
    app.include_router(integrations.router)

    def override_get_db():
        yield test_db

    app.dependency_overrides[integrations.get_db] = override_get_db
    app.dependency_overrides[get_db_session] = override_get_db
    app.dependency_overrides[get_current_user] = lambda: TEST_USER

    encryption_key = Fernet.generate_key().decode("utf-8")

    monkeypatch.setattr(
        settings,
        "encryption_key",
        encryption_key,
    )

    with TestClient(app) as client:
        yield client

    app.dependency_overrides.clear()


@pytest.fixture
def integration_store(test_db):
    business = BusinessDB(
        name="Integration Test Business",
        created_by=TEST_USER["sub"],
        currency="USD",
        timezone="UTC",
        is_active=True,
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
        name="Test Shopify Store",
        platform="shopify",
        external_store_id="test-store-123",
        domain="test-store.myshopify.com",
        is_active=True,
    )
    test_db.add(store)
    test_db.commit()
    test_db.refresh(store)

    return store


def test_integrations_require_authentication(integration_client):
    integration_client.app.dependency_overrides.pop(
        get_current_user
    )

    response = integration_client.get(
        "/integrations/connections/1"
    )

    assert response.status_code == 401


def test_integrations_save_connection_successfully(
    integration_client,
    integration_store,
    test_db,
):
    credentials = {
        "access_token": "secret-token",
        "shop_domain": "test-store.myshopify.com",
    }

    response = integration_client.post(
        "/integrations/connections",
        json={
            "store_id": integration_store.id,
            "provider": "shopify",
            "credentials": credentials,
            "scopes": ["read_products", "read_orders"],
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["store_id"] == integration_store.id
    assert data["business_id"] == integration_store.business_id
    assert data["provider"] == "shopify"
    assert data["status"] == "configured"

    connection = test_db.query(
        IntegrationConnectionDB
    ).filter_by(
        store_id=integration_store.id,
        provider="shopify",
    ).first()

    assert connection is not None
    assert "secret-token" not in connection.credentials_encrypted

    decrypted = decrypt_secret(connection.credentials_encrypted)

    assert json.loads(decrypted) == credentials


def test_integrations_normalise_provider_name(
    integration_client,
    integration_store,
):
    response = integration_client.post(
        "/integrations/connections",
        json={
            "store_id": integration_store.id,
            "provider": "  SHOPIFY  ",
            "credentials": {"access_token": "token"},
        },
    )

    assert response.status_code == 201
    assert response.json()["provider"] == "shopify"


def test_integrations_reject_unsupported_provider(
    integration_client,
    integration_store,
):
    response = integration_client.post(
        "/integrations/connections",
        json={
            "store_id": integration_store.id,
            "provider": "unsupported_service",
            "credentials": {"token": "secret"},
        },
    )

    assert response.status_code == 422
    assert response.json()["detail"] == "Unsupported integration provider"


def test_integrations_reject_empty_credentials(
    integration_client,
    integration_store,
):
    response = integration_client.post(
        "/integrations/connections",
        json={
            "store_id": integration_store.id,
            "provider": "shopify",
            "credentials": {},
        },
    )

    assert response.status_code == 422
    assert response.json()["detail"] == "Integration credentials cannot be empty"


def test_integrations_update_existing_connection(
    integration_client,
    integration_store,
    test_db,
):
    existing = IntegrationConnectionDB(
        store_id=integration_store.id,
        provider="shopify",
        credentials_encrypted="old-encrypted-value",
        scopes=["read_products"],
        status="error",
        last_error="Old error",
    )
    test_db.add(existing)
    test_db.commit()

    new_credentials = {"access_token": "new-token"}

    response = integration_client.post(
        "/integrations/connections",
        json={
            "store_id": integration_store.id,
            "provider": "shopify",
            "credentials": new_credentials,
            "scopes": ["read_orders"],
        },
    )

    assert response.status_code == 201

    test_db.refresh(existing)

    assert "new-token" not in existing.credentials_encrypted
    assert json.loads(
        decrypt_secret(existing.credentials_encrypted)
    ) == new_credentials

    assert existing.scopes == ["read_orders"]
    assert existing.status == "configured"
    assert existing.last_error is None

    assert test_db.query(
        IntegrationConnectionDB
    ).filter_by(
        store_id=integration_store.id,
        provider="shopify",
    ).count() == 1


def test_integrations_list_connections(
    integration_client,
    integration_store,
    test_db,
):
    test_db.add(
        IntegrationConnectionDB(
            store_id=integration_store.id,
            provider="shopify",
            credentials_encrypted="encrypted-value",
            scopes=["read_products"],
            status="connected",
        )
    )
    test_db.commit()

    response = integration_client.get(
        f"/integrations/connections/{integration_store.id}"
    )

    assert response.status_code == 200

    data = response.json()["connections"]

    assert len(data) == 1
    assert data[0]["provider"] == "shopify"
    assert data[0]["status"] == "connected"
    assert data[0]["scopes"] == ["read_products"]

    assert "credentials_encrypted" not in data[0]
    assert "credentials" not in data[0]


def test_integrations_reject_viewer_from_saving_connection(
    integration_client,
    integration_store,
    test_db,
):
    membership = test_db.query(
        BusinessMembershipDB
    ).filter_by(
        business_id=integration_store.business_id,
        user_id=TEST_USER["sub"],
    ).first()

    membership.role = "viewer"
    test_db.commit()

    response = integration_client.post(
        "/integrations/connections",
        json={
            "store_id": integration_store.id,
            "provider": "shopify",
            "credentials": {"access_token": "secret"},
        },
    )

    assert response.status_code == 403


def test_integrations_reject_user_without_store_access(
    integration_client,
    test_db,
):
    business = BusinessDB(
        name="Private Business",
        created_by="another-user",
        currency="USD",
        timezone="UTC",
        is_active=True,
    )
    test_db.add(business)
    test_db.flush()

    store = StoreDB(
        business_id=business.id,
        name="Private Store",
        platform="shopify",
        is_active=True,
    )
    test_db.add(store)
    test_db.commit()
    test_db.refresh(store)

    response = integration_client.get(
        f"/integrations/connections/{store.id}"
    )

    assert response.status_code == 403
