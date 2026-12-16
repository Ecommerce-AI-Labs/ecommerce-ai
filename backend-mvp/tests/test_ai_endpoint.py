
import pytest

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app import tenant_access
from app.routers import ai as ai_router
from app.security import get_current_user
from app.saas_models import (
    BusinessDB,
    BusinessMembershipDB,
    StoreDB,
)


@pytest.fixture
def ai_client(test_db):
    app = FastAPI()
    app.include_router(ai_router.router)

    def override_db():
        yield test_db

    def override_user():
        return {
            "sub": "test-user-123",
            "email": "test@example.com",
            "role": "authenticated",
        }

    app.dependency_overrides[ai_router.get_db] = override_db
    app.dependency_overrides[tenant_access.get_db_session] = override_db
    app.dependency_overrides[get_current_user] = override_user

    with TestClient(app) as client:
        yield client

    app.dependency_overrides.clear()


@pytest.fixture
def business_with_membership(test_db):
    business = BusinessDB(
        name="AI Test Business",
        created_by="test-user-123",
        currency="USD",
        timezone="UTC",
        is_active=True,
    )

    test_db.add(business)
    test_db.flush()

    membership = BusinessMembershipDB(
        business_id=business.id,
        user_id="test-user-123",
        role="owner",
    )

    test_db.add(membership)
    test_db.commit()

    return business


def add_store(test_db, business_id, platform="shopify", name="Main Store"):
    store = StoreDB(
        business_id=business_id,
        name=name,
        platform=platform,
        external_store_id=f"external-{name.replace(' ', '-')}",
        is_active=True,
    )

    test_db.add(store)
    test_db.commit()
    test_db.refresh(store)

    return store


def test_ai_endpoint_requires_authentication(ai_client):
    ai_client.app.dependency_overrides.pop(get_current_user)

    response = ai_client.post(
        "/ai/ask",
        json={
            "business_id": 1,
            "question": "How much revenue did we make?",
        },
    )

    assert response.status_code == 401


def test_ai_endpoint_rejects_invalid_business_id(ai_client):
    response = ai_client.post(
        "/ai/ask",
        json={
            "business_id": 0,
            "question": "How much revenue did we make?",
        },
    )

    assert response.status_code == 422


def test_ai_endpoint_rejects_short_question(ai_client):
    response = ai_client.post(
        "/ai/ask",
        json={
            "business_id": 1,
            "question": "A",
        },
    )

    assert response.status_code == 422


def test_ai_endpoint_rejects_user_without_business_access(
    ai_client,
    business_with_membership,
):
    ai_client.app.dependency_overrides[get_current_user] = lambda: {
        "sub": "another-user",
        "email": "another@example.com",
        "role": "authenticated",
    }

    response = ai_client.post(
        "/ai/ask",
        json={
            "business_id": business_with_membership.id,
            "question": "How much revenue did we make?",
        },
    )

    assert response.status_code == 403


def test_ai_endpoint_rejects_nonexistent_business(ai_client):
    response = ai_client.post(
        "/ai/ask",
        json={
            "business_id": 999999,
            "question": "How much revenue did we make?",
        },
    )

    assert response.status_code == 404


def test_ai_endpoint_rejects_inactive_business(
    ai_client,
    test_db,
):
    business = BusinessDB(
        name="Inactive Business",
        created_by="test-user-123",
        currency="USD",
        timezone="UTC",
        is_active=False,
    )

    test_db.add(business)
    test_db.commit()

    response = ai_client.post(
        "/ai/ask",
        json={
            "business_id": business.id,
            "question": "How much revenue did we make?",
        },
    )

    assert response.status_code == 404


def test_ai_endpoint_handles_business_without_stores(
    ai_client,
    business_with_membership,
):
    response = ai_client.post(
        "/ai/ask",
        json={
            "business_id": business_with_membership.id,
            "question": "How much revenue did we make?",
        },
    )

    assert response.status_code == 200
    assert response.json()["source"] == "business_data"
    assert "no connected stores" in response.json()["answer"].lower()


def test_ai_endpoint_rejects_multiple_active_stores(
    ai_client,
    test_db,
    business_with_membership,
):
    add_store(
        test_db,
        business_with_membership.id,
        name="Store One",
    )

    add_store(
        test_db,
        business_with_membership.id,
        name="Store Two",
    )

    response = ai_client.post(
        "/ai/ask",
        json={
            "business_id": business_with_membership.id,
            "question": "How much revenue did we make?",
        },
    )

    assert response.status_code == 409
    assert "exactly one" in response.json()["detail"].lower()


def test_ai_endpoint_rejects_unsupported_platform(
    ai_client,
    test_db,
    business_with_membership,
):
    add_store(
        test_db,
        business_with_membership.id,
        platform="woocommerce",
    )

    response = ai_client.post(
        "/ai/ask",
        json={
            "business_id": business_with_membership.id,
            "question": "How much revenue did we make?",
        },
    )

    assert response.status_code == 409
    assert "Shopify" in response.json()["detail"]


def test_ai_endpoint_uses_local_analytics_without_openai(
    ai_client,
    test_db,
    business_with_membership,
    monkeypatch,
):
    add_store(
        test_db,
        business_with_membership.id,
    )

    sample_analytics = {
        "store_summary": {
            "total_revenue": 1000,
            "total_profit": 400,
            "total_orders": 10,
            "total_customers": 5,
            "average_order_value": 100,
        },
        "products": [],
        "customers": [],
    }

    monkeypatch.setattr(
        ai_router.settings,
        "openai_api_key",
        None,
    )

    import integrations.shopify.analytics as shopify_analytics

    monkeypatch.setattr(
        shopify_analytics,
        "get_shopify_analytics",
        lambda db, store_id: sample_analytics,
    )

    response = ai_client.post(
        "/ai/ask",
        json={
            "business_id": business_with_membership.id,
            "question": "How much revenue did we make?",
        },
    )

    assert response.status_code == 200

    result = response.json()

    assert result["source"] == "local_analytics"
    assert result["answer"]
    assert result["understanding"]["intent"] == "store_revenue"


def test_ai_endpoint_returns_gateway_error_when_analytics_fails(
    ai_client,
    test_db,
    business_with_membership,
    monkeypatch,
):
    add_store(
        test_db,
        business_with_membership.id,
    )

    monkeypatch.setattr(
        ai_router.settings,
        "openai_api_key",
        None,
    )

    import integrations.shopify.analytics as shopify_analytics

    def raise_error(db, store_id):
        raise RuntimeError("Simulated analytics failure")

    monkeypatch.setattr(
        shopify_analytics,
        "get_shopify_analytics",
        raise_error,
    )

    response = ai_client.post(
        "/ai/ask",
        json={
            "business_id": business_with_membership.id,
            "question": "How much revenue did we make?",
        },
    )

    assert response.status_code == 502
    assert response.json()["detail"] == (
        "AI assistant could not process this request"
    )


def test_ai_endpoint_rejects_invalid_membership_role(
    ai_client,
    test_db,
    business_with_membership,
):
    membership = (
        test_db.query(BusinessMembershipDB)
        .filter_by(
            business_id=business_with_membership.id,
            user_id="test-user-123",
        )
        .first()
    )

    membership.role = "invalid_role"
    test_db.commit()

    response = ai_client.post(
        "/ai/ask",
        json={
            "business_id": business_with_membership.id,
            "question": "How much revenue did we make?",
        },
    )

    assert response.status_code == 403
