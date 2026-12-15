from datetime import datetime, timedelta

from app.models import ShopifyCustomer, ShopifyOrder
from app.routers import analytics
from app.routers.analytics import router


def test_customer_intelligence_calculates_repeat_ltv_and_recency(
    make_client, seed_business, seed_store, test_db, monkeypatch
):
    business = seed_business()
    store = seed_store(business.id)
    now = datetime.utcnow()
    test_db.add_all([
        ShopifyCustomer(store_id=store.id, shopify_id="c-1", first_name="Ava", last_name="Lee", number_of_orders=2, amount_spent=150, currency="USD"),
        ShopifyOrder(store_id=store.id, shopify_id="o-1", order_name="#1", created_at=now-timedelta(days=80), total_price=50, currency="USD", customer_id="c-1", line_items=[]),
        ShopifyOrder(store_id=store.id, shopify_id="o-2", order_name="#2", created_at=now-timedelta(days=10), total_price=100, currency="USD", customer_id="c-1", line_items=[]),
        ShopifyOrder(store_id=store.id, shopify_id="o-3", order_name="#3", created_at=now-timedelta(days=75), total_price=40, currency="USD", customer_id="c-2", line_items=[]),
    ])
    test_db.commit()
    client = make_client(router)
    def override_db():
        yield test_db
    client.app.dependency_overrides[analytics.get_db] = override_db
    monkeypatch.setattr(analytics, "require_store_access", lambda *args: {"user_id": "owner-1"})
    monkeypatch.setattr(analytics, "ensure_business_permission", lambda *args: None)
    response = client.get(f"/analytics/stores/{store.id}/customers/intelligence")
    assert response.status_code == 200
    result = response.json()
    usd = result["by_currency"]["USD"]
    assert usd["customers"] == 2
    assert usd["repeat_customers"] == 1
    assert usd["repeat_purchase_rate_pct"] == 50.0
    assert usd["lifetime_revenue"] == 190.0
    assert usd["at_risk_customers"] == 1
    assert result["top_customers"][0]["lifetime_value"] == 150.0


def test_customer_intelligence_keeps_currencies_separate(
    make_client, seed_business, seed_store, test_db, monkeypatch
):
    business = seed_business()
    store = seed_store(business.id)
    now = datetime.utcnow()
    test_db.add_all([
        ShopifyOrder(store_id=store.id, shopify_id="usd", order_name="#1", created_at=now, total_price=100, currency="USD", customer_id="same", line_items=[]),
        ShopifyOrder(store_id=store.id, shopify_id="eur", order_name="#2", created_at=now, total_price=90, currency="EUR", customer_id="same", line_items=[]),
    ])
    test_db.commit()
    client = make_client(router)
    def override_db():
        yield test_db
    client.app.dependency_overrides[analytics.get_db] = override_db
    monkeypatch.setattr(analytics, "require_store_access", lambda *args: {"user_id": "owner-1"})
    monkeypatch.setattr(analytics, "ensure_business_permission", lambda *args: None)
    response = client.get(f"/analytics/stores/{store.id}/customers/intelligence")
    assert response.status_code == 200
    assert response.json()["by_currency"]["USD"]["lifetime_revenue"] == 100.0
    assert response.json()["by_currency"]["EUR"]["lifetime_revenue"] == 90.0
