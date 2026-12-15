from datetime import datetime, timedelta

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.models import ShopifyOrder
from app.routers import agency_portfolio
from app.saas_models import AgencyClientDB, BusinessDB, StoreDB
from app.security import get_current_user


def _client(test_db, user=None):
    app = FastAPI()
    app.include_router(agency_portfolio.router)
    def override_db():
        yield test_db
    app.dependency_overrides[agency_portfolio.get_db] = override_db
    app.dependency_overrides[get_current_user] = lambda: user or {
        "sub": "agency-1", "email": "agency@example.com", "role": "authenticated"
    }
    return TestClient(app)


def _yield_db(db):
    yield db


def _approved_client(db, name="Client Alpha", agency_user="agency-1"):
    business = BusinessDB(name=name, created_by="client-owner", currency="USD", timezone="UTC", is_active=True)
    db.add(business)
    db.flush()
    store = StoreDB(business_id=business.id, name="Main Shopify", platform="shopify", is_active=True)
    db.add(store)
    db.flush()
    link = AgencyClientDB(agency_user_id=agency_user, business_id=business.id, access_level="analyst", approved_by="client-owner", approved_at=datetime.utcnow(), created_at=datetime.utcnow())
    db.add(link)
    db.add(ShopifyOrder(store_id=store.id, shopify_id=f"order-{business.id}", order_name="#1", created_at=datetime.utcnow()-timedelta(days=1), total_price=125, currency="USD", line_items=[]))
    db.commit()
    return business


def test_agency_portfolio_lists_only_approved_clients(test_db):
    approved = _approved_client(test_db)
    _approved_client(test_db, "Other Agency Client", agency_user="another-agency")
    with _client(test_db) as client:
        response = client.get("/agency/clients/portfolio?days=30")
    assert response.status_code == 200
    body = response.json()
    assert body["client_count"] == 1
    assert body["clients"][0]["business_id"] == approved.id
    assert body["clients"][0]["orders"] == 1
    assert body["portfolio_by_currency"]["USD"]["revenue"] == 125


def test_agency_portfolio_search_and_date_validation(test_db):
    _approved_client(test_db, "Northstar Client")
    with _client(test_db) as client:
        assert client.get("/agency/clients/portfolio?search=north").json()["client_count"] == 1
        assert client.get("/agency/clients/portfolio?search=missing").json()["client_count"] == 0
        assert client.get("/agency/clients/portfolio?days=500").status_code == 422


def test_agency_can_remove_only_its_own_approved_client_link(test_db):
    business = _approved_client(test_db)
    with _client(test_db) as client:
        response = client.delete(f"/agency/clients/{business.id}")
        assert response.status_code == 200
        assert response.json()["status"] == "removed"
        assert client.delete(f"/agency/clients/{business.id}").status_code == 404


def test_agency_cannot_remove_another_agencys_client_link(test_db):
    business = _approved_client(test_db, agency_user="another-agency")
    with _client(test_db) as client:
        assert client.delete(f"/agency/clients/{business.id}").status_code == 404


def test_agency_performance_compares_equal_periods_and_keeps_currencies_separate(test_db):
    business = _approved_client(test_db, "Performance Client")
    store = test_db.query(StoreDB).filter_by(business_id=business.id).first()
    test_db.add(ShopifyOrder(
        store_id=store.id, shopify_id=f"prior-{business.id}", order_name="#prior",
        created_at=datetime.utcnow()-timedelta(days=40), total_price=100,
        currency="USD", line_items=[],
    ))
    test_db.add(ShopifyOrder(
        store_id=store.id, shopify_id=f"eur-{business.id}", order_name="#eur",
        created_at=datetime.utcnow()-timedelta(days=2), total_price=80,
        currency="EUR", line_items=[],
    ))
    test_db.commit()
    with _client(test_db) as client:
        response = client.get("/agency/clients/performance?days=30")
    assert response.status_code == 200
    body = response.json()
    assert body["client_count"] == 1
    assert body["portfolio_by_currency"]["USD"]["current"]["revenue"] == 125
    assert body["portfolio_by_currency"]["USD"]["previous"]["revenue"] == 100
    assert body["portfolio_by_currency"]["USD"]["revenue_change_percent"] == 25
    assert body["portfolio_by_currency"]["EUR"]["current"]["revenue"] == 80
    assert "EUR" not in body["portfolio_by_currency"]["USD"]


def test_agency_performance_excludes_unapproved_clients_and_validates_period(test_db):
    _approved_client(test_db, "Approved Client")
    business = BusinessDB(name="Pending Client", created_by="client-owner", currency="USD", timezone="UTC", is_active=True)
    test_db.add(business)
    test_db.flush()
    test_db.add(AgencyClientDB(agency_user_id="agency-1", business_id=business.id,
        access_level="analyst", approved_by=None, approved_at=None, created_at=datetime.utcnow()))
    test_db.commit()
    with _client(test_db) as client:
        response = client.get("/agency/clients/performance?days=400")
        assert response.status_code == 422
        response = client.get("/agency/clients/performance")
    assert response.status_code == 200
    assert response.json()["client_count"] == 1
