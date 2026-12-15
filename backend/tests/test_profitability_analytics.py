from app import models as _legacy_models  # register Shopify tables for the shared test database
from datetime import datetime, timedelta

from app.models import ShopifyOrder, ShopifyProduct
from app.routers import analytics
from app.routers.analytics import router


def test_profitability_reports_gross_profit_only_with_complete_costs(
    make_client, seed_business, seed_store, test_db, monkeypatch
):
    business = seed_business()
    store = seed_store(business.id)
    product = ShopifyProduct(
        store_id=store.id,
        shopify_id="p-1",
        title="Canvas Bag",
        status="ACTIVE",
        total_inventory=4,
        variants=[{"shopify_id": "v-1", "unit_cost": "12.50"}],
    )
    test_db.add(product)
    test_db.add(ShopifyOrder(
        store_id=store.id,
        shopify_id="o-1",
        order_name="#1001",
        created_at=datetime.utcnow() - timedelta(days=1),
        total_price=90,
        currency="USD",
        line_items=[{
            "variant_id": "v-1", "quantity": 2, "price": "50",
            "total_discount": "10", "product_title": "Canvas Bag",
        }],
    ))
    test_db.commit()

    client = make_client(router)
    def override_db():
        yield test_db
    client.app.dependency_overrides[analytics.get_db] = override_db
    monkeypatch.setattr(analytics, "require_store_access", lambda *args: {"user_id": "owner-1"})
    monkeypatch.setattr(analytics, "ensure_business_permission", lambda *args: None)
    response = client.get(f"/analytics/stores/{store.id}/profitability?days=30")
    assert response.status_code == 200
    result = response.json()["by_currency"]["USD"]
    assert result["merchandise_sales_before_refunds"] == 90.0
    assert result["recorded_line_item_discounts"] == 10.0
    assert result["cost_of_goods_sold"] == 25.0
    assert result["gross_profit_before_refunds"] == 65.0
    assert result["gross_margin_percentage"] == 72.22
    assert result["cost_data_complete"] is True


def test_profitability_withholds_profit_if_any_line_item_is_uncosted(
    make_client, seed_business, seed_store, test_db, monkeypatch
):
    business = seed_business()
    store = seed_store(business.id)
    test_db.add(ShopifyOrder(
        store_id=store.id,
        shopify_id="o-2",
        order_name="#1002",
        created_at=datetime.utcnow() - timedelta(days=1),
        total_price=100,
        currency="USD",
        line_items=[{"variant_id": "missing", "quantity": 1, "price": "100"}],
    ))
    test_db.commit()

    client = make_client(router)
    def override_db():
        yield test_db
    client.app.dependency_overrides[analytics.get_db] = override_db
    monkeypatch.setattr(analytics, "require_store_access", lambda *args: {"user_id": "owner-1"})
    monkeypatch.setattr(analytics, "ensure_business_permission", lambda *args: None)
    response = client.get(f"/analytics/stores/{store.id}/profitability?days=30")
    assert response.status_code == 200
    result = response.json()["by_currency"]["USD"]
    assert result["cost_data_complete"] is False
    assert result["cost_of_goods_sold"] is None
    assert result["gross_profit_before_refunds"] is None
    assert result["gross_margin_percentage"] is None
