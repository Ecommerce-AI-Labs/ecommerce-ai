from datetime import datetime
from app.models import ShopifyOrder
from app.saas_models import StoreDB
from app import tenant_access
from app.routers import analytics
from app.routers.analytics import router


def test_business_portfolio_separates_currencies_and_stores(make_client, seed_business, seed_store, test_db, monkeypatch):
    business = seed_business()
    first = seed_store(business.id)
    second = StoreDB(business_id=business.id, name="Second Store", platform="shopify", external_store_id="unique-second-store", domain="second.example.myshopify.com", is_active=True)
    test_db.add(second)
    test_db.commit()
    def override_db():
        yield test_db
    client = make_client(router)
    client.app.dependency_overrides[analytics.get_db] = override_db
    monkeypatch.setattr(tenant_access, "require_business_access", lambda **kwargs: {"business_id": business.id, "user_id": "owner-1", "role": "owner"})
    monkeypatch.setattr(analytics, "ensure_business_permission", lambda *args: None)
    now = datetime.utcnow()
    test_db.add_all([
        ShopifyOrder(store_id=first.id, shopify_id="p1", order_name="#1", created_at=now, total_price=100, currency="USD", line_items=[{"quantity": 2}]),
        ShopifyOrder(store_id=second.id, shopify_id="p2", order_name="#2", created_at=now, total_price=200, currency="USD", line_items=[{"quantity": 1}]),
        ShopifyOrder(store_id=second.id, shopify_id="p3", order_name="#3", created_at=now, total_price=500, currency="ZAR", line_items=[]),
    ])
    test_db.commit()
    response = client.get(f"/analytics/businesses/{business.id}/portfolio?days=30")
    assert response.status_code == 200
    data = response.json()
    assert data["store_count"] == 2
    assert data["portfolio_by_currency"]["USD"]["order_value"] == 300
    assert data["portfolio_by_currency"]["USD"]["orders"] == 2
    assert data["portfolio_by_currency"]["ZAR"]["order_value"] == 500
    assert len(data["stores"]) == 2
