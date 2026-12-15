from datetime import datetime, timedelta
from app import models as _legacy_models
from app.models import ShopifyOrder, ShopifyProduct
from app.routers import analytics
from app.routers.analytics import router


def test_product_inventory_velocity_and_risk(make_client, seed_business, seed_store, test_db, monkeypatch):
    business = seed_business(); store = seed_store(business.id)
    test_db.add(ShopifyProduct(store_id=store.id, shopify_id="p-1", title="Canvas Bag", status="ACTIVE", total_inventory=3, variants=[]))
    test_db.add(ShopifyOrder(store_id=store.id, shopify_id="o-1", order_name="#1", created_at=datetime.utcnow()-timedelta(days=1), total_price=40, currency="USD", line_items=[{"product_id":"p-1","product_title":"Canvas Bag","quantity":4,"price":"10"}]))
    test_db.commit()
    client=make_client(router)
    def override_db(): yield test_db
    client.app.dependency_overrides[analytics.get_db]=override_db
    monkeypatch.setattr(analytics,"require_store_access",lambda *args:{"user_id":"owner"})
    monkeypatch.setattr(analytics,"ensure_business_permission",lambda *args:None)
    result=client.get(f"/analytics/stores/{store.id}/products-inventory?days=30").json()
    assert result["summary"]["products"] == 1
    product=result["products"][0]
    assert product["units_sold"] == 4
    assert product["units_on_hand"] == 3
    assert product["inventory_risk"] == "watch"
    assert product["estimated_days_of_cover"] == 22.5


def test_product_without_sales_is_flagged_as_dead_stock(make_client, seed_business, seed_store, test_db, monkeypatch):
    business=seed_business(); store=seed_store(business.id)
    test_db.add(ShopifyProduct(store_id=store.id, shopify_id="p-2", title="Old Mug", status="ACTIVE", total_inventory=8, variants=[])); test_db.commit()
    client=make_client(router)
    def override_db(): yield test_db
    client.app.dependency_overrides[analytics.get_db]=override_db
    monkeypatch.setattr(analytics,"require_store_access",lambda *args:{"user_id":"owner"})
    monkeypatch.setattr(analytics,"ensure_business_permission",lambda *args:None)
    result=client.get(f"/analytics/stores/{store.id}/products-inventory?days=30").json()
    assert result["products"][0]["inventory_risk"] == "dead_stock"
    assert result["products"][0]["estimated_days_of_cover"] is None
