
from datetime import datetime
from types import SimpleNamespace
import sys

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.routers import billing
from app.security import get_current_user
from app.saas_models import (
    BusinessDB,
    BusinessMembershipDB,
    SubscriptionDB,
)


TEST_USER = {
    "sub": "billing-test-user",
    "email": "billing@example.com",
    "role": "authenticated",
}


@pytest.fixture
def billing_client(test_db):
    app = FastAPI()
    app.include_router(billing.router)

    def override_get_db():
        yield test_db

    app.dependency_overrides[billing.get_db] = override_get_db
    app.dependency_overrides[get_current_user] = lambda: TEST_USER

    with TestClient(app) as client:
        yield client

    app.dependency_overrides.clear()


@pytest.fixture
def billing_business(test_db):
    business = BusinessDB(
        name="Billing Test Business",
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
    test_db.commit()
    test_db.refresh(business)

    return business


def test_subscription_requires_authentication(billing_client):
    billing_client.app.dependency_overrides.pop(get_current_user)

    response = billing_client.get("/billing/subscription/1")

    assert response.status_code == 401


def test_subscription_returns_free_plan_when_missing(
    billing_client,
    billing_business,
):
    response = billing_client.get(
        f"/billing/subscription/{billing_business.id}"
    )

    assert response.status_code == 200
    assert response.json() == {
        "business_id": billing_business.id,
        "plan_key": "free",
        "status": "inactive",
    }


def test_subscription_returns_existing_subscription(
    billing_client,
    billing_business,
    test_db,
):
    subscription = SubscriptionDB(
        business_id=billing_business.id,
        provider="stripe",
        plan_key="pro",
        status="active",
        current_period_start=datetime(2026, 1, 1),
        current_period_end=datetime(2026, 2, 1),
        cancel_at_period_end=False,
    )
    test_db.add(subscription)
    test_db.commit()

    response = billing_client.get(
        f"/billing/subscription/{billing_business.id}"
    )

    assert response.status_code == 200

    data = response.json()
    assert data["plan_key"] == "pro"
    assert data["status"] == "active"
    assert data["cancel_at_period_end"] is False


def test_subscription_rejects_user_without_business_access(
    billing_client,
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
    test_db.commit()
    test_db.refresh(business)

    response = billing_client.get(
        f"/billing/subscription/{business.id}"
    )

    assert response.status_code == 403


def test_checkout_returns_503_when_stripe_not_configured(
    billing_client,
    billing_business,
    monkeypatch,
):
    monkeypatch.setattr(
        billing.settings,
        "stripe_secret_key",
        "",
    )

    response = billing_client.post(
        "/billing/checkout",
        json={
            "business_id": billing_business.id,
            "price_id": "price_test123",
            "success_url": "https://example.com/success",
            "cancel_url": "https://example.com/cancel",
        },
    )

    assert response.status_code == 503
    assert response.json()["detail"] == "Stripe is not configured"


def test_checkout_rejects_invalid_business_id(billing_client):
    response = billing_client.post(
        "/billing/checkout",
        json={
            "business_id": 0,
            "price_id": "price_test123",
            "success_url": "https://example.com/success",
            "cancel_url": "https://example.com/cancel",
        },
    )

    assert response.status_code == 422


def test_webhook_returns_503_when_not_configured(
    billing_client,
    monkeypatch,
):
    monkeypatch.setattr(
        billing.settings,
        "stripe_secret_key",
        "",
    )
    monkeypatch.setattr(
        billing.settings,
        "stripe_webhook_secret",
        "",
    )

    response = billing_client.post(
        "/billing/webhook",
        content=b"{}",
    )

    assert response.status_code == 503
    assert response.json()["detail"] == "Stripe webhook is not configured"


def test_webhook_ignores_unsupported_event(
    billing_client,
    monkeypatch,
):
    monkeypatch.setattr(
        billing.settings,
        "stripe_secret_key",
        "sk_test_mock",
    )
    monkeypatch.setattr(
        billing.settings,
        "stripe_webhook_secret",
        "whsec_test_mock",
    )

    fake_stripe = SimpleNamespace(
        api_key=None,
        Webhook=SimpleNamespace(
            construct_event=lambda body, signature, secret: {
                "type": "product.created",
                "data": {"object": {}},
            }
        ),
    )

    monkeypatch.setitem(sys.modules, "stripe", fake_stripe)

    response = billing_client.post(
        "/billing/webhook",
        content=b'{"type":"product.created"}',
        headers={"stripe-signature": "test-signature"},
    )

    assert response.status_code == 200
    assert response.json() == {"received": True}
