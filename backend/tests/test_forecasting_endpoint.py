
from datetime import datetime, timedelta

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app import tenant_access
from app.models import StoreSnapshotDB
from app.routers import forecasting
from app.security import get_current_user
from app.saas_models import (
    AgencyClientDB,
    BusinessDB,
    BusinessMembershipDB,
    StoreDB,
)


@pytest.fixture
def forecast_client(test_db):
    app = FastAPI()
    app.include_router(forecasting.router)

    def override_db():
        yield test_db

    def override_user():
        return {
            "sub": "test-user-123",
            "email": "test@example.com",
            "role": "authenticated",
        }

    app.dependency_overrides[forecasting.get_db] = override_db
    app.dependency_overrides[tenant_access.get_db_session] = override_db
    app.dependency_overrides[get_current_user] = override_user

    with TestClient(app) as client:
        yield client

    app.dependency_overrides.clear()


@pytest.fixture
def forecast_business(test_db):
    business = BusinessDB(
        name="Forecast Test Business",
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


def add_store(test_db, business_id, name="Main Store"):
    store = StoreDB(
        business_id=business_id,
        name=name,
        platform="shopify",
        external_store_id=f"forecast-{name.replace(' ', '-')}",
        is_active=True,
    )

    test_db.add(store)
    test_db.commit()
    test_db.refresh(store)

    return store


def add_snapshot(test_db, store_id, days_ago, revenue):
    snapshot_date = datetime.utcnow() - timedelta(days=days_ago)

    snapshot = StoreSnapshotDB(
        store_id=store_id,
        snapshot_date=snapshot_date,
        total_revenue=revenue,
        total_cost=revenue * 0.5,
        total_profit=revenue * 0.5,
        total_orders=10,
        total_customers=8,
        average_order_value=revenue / 10,
        profit_margin_percentage=50,
        metric="revenue",
        label="Revenue",
        magnitude=revenue,
        period=snapshot_date,
    )

    test_db.add(snapshot)
    test_db.commit()

    return snapshot


def test_forecasting_requires_authentication(forecast_client):
    forecast_client.app.dependency_overrides.pop(get_current_user)

    response = forecast_client.get("/forecasting/business/1")

    assert response.status_code == 401


def test_forecasting_rejects_nonexistent_business(forecast_client):
    response = forecast_client.get("/forecasting/business/999999")

    assert response.status_code == 404


def test_forecasting_rejects_invalid_periods(forecast_client):
    response = forecast_client.get(
        "/forecasting/business/1?periods=0"
    )

    assert response.status_code == 422


def test_forecasting_rejects_periods_above_limit(forecast_client):
    response = forecast_client.get(
        "/forecasting/business/1?periods=37"
    )

    assert response.status_code == 422


def test_forecasting_rejects_user_without_business_access(
    forecast_client,
    forecast_business,
):
    forecast_client.app.dependency_overrides[get_current_user] = lambda: {
        "sub": "another-user",
        "email": "another@example.com",
        "role": "authenticated",
    }

    response = forecast_client.get(
        f"/forecasting/business/{forecast_business.id}"
    )

    assert response.status_code == 403


def test_forecasting_rejects_agency_viewer(
    forecast_client,
    test_db,
    forecast_business,
):
    agency = AgencyClientDB(
        agency_user_id="agency-user",
        business_id=forecast_business.id,
        access_level="viewer",
        approved_by="test-user-123",
        approved_at=datetime.utcnow(),
    )

    test_db.add(agency)
    test_db.commit()

    forecast_client.app.dependency_overrides[get_current_user] = lambda: {
        "sub": "agency-user",
        "email": "agency@example.com",
        "role": "authenticated",
    }

    response = forecast_client.get(
        f"/forecasting/business/{forecast_business.id}"
    )

    assert response.status_code == 403


def test_forecasting_handles_business_without_stores(
    forecast_client,
    forecast_business,
):
    response = forecast_client.get(
        f"/forecasting/business/{forecast_business.id}"
    )

    assert response.status_code == 200

    result = response.json()

    assert result["status"] == "unavailable"
    assert "no active stores" in result["reason"].lower()
    assert result["forecasts"] == {}


def test_forecasting_handles_multiple_active_stores(
    forecast_client,
    test_db,
    forecast_business,
):
    add_store(test_db, forecast_business.id, "Store One")
    add_store(test_db, forecast_business.id, "Store Two")

    response = forecast_client.get(
        f"/forecasting/business/{forecast_business.id}"
    )

    assert response.status_code == 200

    result = response.json()

    assert result["status"] == "unavailable"
    assert result["active_store_count"] == 2


def test_forecasting_handles_insufficient_history(
    forecast_client,
    test_db,
    forecast_business,
):
    store = add_store(test_db, forecast_business.id)


    response = forecast_client.get(
        f"/forecasting/business/{forecast_business.id}"
    )

    assert response.status_code == 200

    result = response.json()

    assert result["store_id"] == store.id
    assert result["status"] == "insufficient_data"


def test_forecasting_returns_forecasts_with_history(
    forecast_client,
    test_db,
    forecast_business,
):
    store = add_store(test_db, forecast_business.id)

    add_snapshot(test_db, store.id, 60, 500)
    add_snapshot(test_db, store.id, 30, 700)
    add_snapshot(test_db, store.id, 0, 900)

    response = forecast_client.get(
        f"/forecasting/business/{forecast_business.id}?periods=3"
    )

    assert response.status_code == 200

    result = response.json()

    assert result["business_id"] == forecast_business.id
    assert result["store_id"] == store.id
    assert result["status"] == "success"
    assert result["historical_periods"] == 3
    assert result["forecast_periods"] == 3
    assert result["forecasts"]
