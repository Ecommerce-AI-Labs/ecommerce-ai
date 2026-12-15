from datetime import datetime, timedelta
from app.models import ShopifyOrder
from app.routers import analytics
from app.routers.analytics import router


def _client(make_client, test_db, monkeypatch):
    client = make_client(router)
    def override_db():
        yield test_db
    client.app.dependency_overrides[analytics.get_db] = override_db
    monkeypatch.setattr(analytics, "require_store_access", lambda *args: {"user_id": "owner-1"})
    monkeypatch.setattr(analytics, "ensure_business_permission", lambda *args: None)
    return client


def test_sales_trends_aggregates_orders_units_discounts_and_currencies(make_client, seed_business, seed_store, test_db, monkeypatch):
    business = seed_business(); store = seed_store(business.id); now = datetime.utcnow()
    test_db.add_all([
        ShopifyOrder(store_id=store.id, shopify_id="s1", order_name="#1", created_at=now-timedelta(days=1), total_price=120, currency="USD", line_items=[{"quantity": 2, "total_discount": "10"}]),
        ShopifyOrder(store_id=store.id, shopify_id="s2", order_name="#2", created_at=now, total_price=80, currency="USD", line_items=[{"quantity": 1, "discount_allocations": [{"amount": "5"}]}]),
        ShopifyOrder(store_id=store.id, shopify_id="s3", order_name="#3", created_at=now, total_price=70, currency="ZAR", line_items=[]),
    ]); test_db.commit()
    response = _client(make_client,test_db,monkeypatch).get(f"/analytics/stores/{store.id}/sales-trends?days=30&granularity=day")
    assert response.status_code == 200
    result=response.json(); assert result["by_currency"]["USD"]["orders"] == 2
    assert result["by_currency"]["USD"]["order_value"] == 200.0
    assert result["by_currency"]["USD"]["aov"] == 100.0
    assert result["by_currency"]["USD"]["units"] == 3
    assert result["by_currency"]["USD"]["discounts"] == 15.0
    assert result["by_currency"]["ZAR"]["order_value"] == 70.0
    assert len(result["series"]) == 2


def test_sales_trends_weekly_grouping_and_validation(make_client, seed_business, seed_store, test_db, monkeypatch):
    business=seed_business(); store=seed_store(business.id); now=datetime.utcnow()
    test_db.add(ShopifyOrder(store_id=store.id,shopify_id="s1",order_name="#1",created_at=now,total_price=25,currency="GBP",line_items=[])); test_db.commit()
    client=_client(make_client,test_db,monkeypatch)
    response=client.get(f"/analytics/stores/{store.id}/sales-trends?days=30&granularity=week")
    assert response.status_code==200 and response.json()["series"][0]["period"].startswith(str(now.isocalendar().year)+"-W")
    assert client.get(f"/analytics/stores/{store.id}/sales-trends?granularity=quarter").status_code==422
