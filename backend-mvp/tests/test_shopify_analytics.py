
from datetime import datetime

from app.models import (
    ShopifyProduct,
    ShopifyOrder,
    ShopifyCustomer,
)
from integrations.shopify.analytics import (
    get_shopify_product_analytics,
    get_shopify_order_analytics,
    get_shopify_customer_analytics,
    get_shopify_analytics,
)


def add_product(
    db,
    store_id,
    shopify_id,
    title,
    variants,
    status="ACTIVE",
):
    product = ShopifyProduct(
        store_id=store_id,
        shopify_id=shopify_id,
        title=title,
        status=status,
        total_inventory=sum(
            int(v.get("inventory_quantity") or 0)
            for v in variants
        ),
        variants=variants,
    )
    db.add(product)
    db.commit()
    return product


def add_order(
    db,
    store_id,
    shopify_id,
    total_price,
    line_items,
):
    order = ShopifyOrder(
        store_id=store_id,
        shopify_id=shopify_id,
        order_name=f"#{shopify_id}",
        created_at=datetime(2026, 1, 1),
        total_price=total_price,
        currency="USD",
        line_items=line_items,
    )
    db.add(order)
    db.commit()
    return order


def add_customer(
    db,
    store_id,
    shopify_id,
    first_name,
    last_name,
    orders,
    amount_spent,
):
    customer = ShopifyCustomer(
        store_id=store_id,
        shopify_id=shopify_id,
        first_name=first_name,
        last_name=last_name,
        email=f"{shopify_id}@example.com",
        number_of_orders=orders,
        amount_spent=amount_spent,
        currency="USD",
    )
    db.add(customer)
    db.commit()
    return customer


def test_product_inventory_and_profit(test_db):
    add_product(
        test_db,
        1,
        "product-1",
        "Test Product",
        [
            {
                "shopify_id": "variant-1",
                "inventory_quantity": 10,
                "price": "100",
                "unit_cost": "40",
            }
        ],
    )

    result = get_shopify_product_analytics(test_db, 1)

    product = result["products"][0]

    assert result["total_products"] == 1
    assert product["inventory"] == 10
    assert product["inventory_value"] == 400.00
    assert product["potential_revenue"] == 1000.00
    assert product["potential_profit"] == 600.00
    assert product["profit_margin_percentage"] == 60.00
    assert product["has_known_cost"] is True


def test_product_with_unknown_cost(test_db):
    add_product(
        test_db,
        1,
        "product-2",
        "Unknown Cost Product",
        [
            {
                "shopify_id": "variant-2",
                "inventory_quantity": 5,
                "price": "200",
                "unit_cost": None,
            }
        ],
    )

    result = get_shopify_product_analytics(test_db, 1)

    product = result["products"][0]

    assert product["inventory"] == 5
    assert product["potential_revenue"] == 1000.00
    assert product["inventory_value"] is None
    assert product["potential_profit"] is None
    assert product["profit_margin_percentage"] is None
    assert product["has_known_cost"] is False


def test_order_revenue_and_average_order_value(test_db):
    add_order(
        test_db,
        1,
        "order-1",
        300,
        [
            {
                "product_id": "product-1",
                "product_title": "Test Product",
                "variant_id": "variant-1",
                "quantity": 2,
                "price": "100",
            }
        ],
    )

    add_order(
        test_db,
        1,
        "order-2",
        200,
        [
            {
                "product_id": "product-1",
                "product_title": "Test Product",
                "variant_id": "variant-1",
                "quantity": 2,
                "price": "100",
            }
        ],
    )

    result = get_shopify_order_analytics(test_db, 1)

    assert result["total_orders"] == 2
    assert result["total_revenue"] == 500.00
    assert result["average_order_value"] == 250.00

    product = result["products"][0]

    assert product["product_name"] == "Test Product"
    assert product["units_sold"] == 4
    assert product["revenue"] == 400.00


def test_customer_spending_analytics(test_db):
    add_customer(
        test_db, 1, "customer-1",
        "John", "Smith", 3, 600
    )

    add_customer(
        test_db, 1, "customer-2",
        "Jane", "Doe", 0, 0
    )

    result = get_shopify_customer_analytics(test_db, 1)

    assert result["total_customers"] == 2
    assert result["customers_with_orders"] == 1
    assert result["total_spend"] == 600.00
    assert result["average_customer_spend"] == 300.00


def test_store_wide_profit_and_costs(test_db):
    add_product(
        test_db,
        1,
        "product-3",
        "Profitable Product",
        [
            {
                "shopify_id": "variant-3",
                "inventory_quantity": 10,
                "price": "100",
                "unit_cost": "40",
            }
        ],
    )

    add_order(
        test_db,
        1,
        "order-3",
        300,
        [
            {
                "product_id": "product-3",
                "product_title": "Profitable Product",
                "variant_id": "variant-3",
                "quantity": 3,
                "price": "100",
            }
        ],
    )

    result = get_shopify_analytics(test_db, 1)
    summary = result["store_summary"]

    assert summary["total_revenue"] == 300.00
    assert summary["total_cost"] == 120.00
    assert summary["total_profit"] == 180.00
    assert summary["total_orders"] == 1
    assert summary["profit_margin_percentage"] == 60.00
    assert summary["cost_data_complete"] is True
    assert summary["costed_line_items"] == 1
    assert summary["uncosted_line_items"] == 0


def test_unknown_order_cost_does_not_report_partial_profit(test_db):
    add_order(
        test_db,
        1,
        "order-4",
        200,
        [
            {
                "product_id": "product-unknown",
                "product_title": "Unknown Cost Product",
                "variant_id": "missing-variant",
                "quantity": 2,
                "price": "100",
            }
        ],
    )

    result = get_shopify_analytics(test_db, 1)
    summary = result["store_summary"]

    assert summary["total_revenue"] == 200.00
    assert summary["total_cost"] is None
    assert summary["total_profit"] is None
    assert summary["profit_margin_percentage"] is None
    assert summary["cost_data_complete"] is False
    assert summary["uncosted_line_items"] == 1


def test_store_data_is_isolated(test_db):
    add_product(
        test_db,
        1,
        "store-1-product",
        "Store One Product",
        [],
    )

    add_product(
        test_db,
        2,
        "store-2-product",
        "Store Two Product",
        [],
    )

    result = get_shopify_product_analytics(test_db, 1)

    assert result["total_products"] == 1
    assert result["products"][0]["product_name"] == "Store One Product"


def test_empty_store_analytics(test_db):
    result = get_shopify_analytics(test_db, 999)
    summary = result["store_summary"]

    assert result["store_id"] == 999
    assert summary["total_revenue"] == 0.00
    assert summary["total_cost"] == 0.00
    assert summary["total_profit"] == 0.00
    assert summary["total_orders"] == 0
    assert summary["total_customers"] == 0
    assert summary["profit_margin_percentage"] == 0.00
    assert summary["cost_data_complete"] is True
