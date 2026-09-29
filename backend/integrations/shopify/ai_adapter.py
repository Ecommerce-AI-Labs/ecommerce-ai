from typing import Any

from sqlalchemy.orm import Session

from integrations.shopify.analytics import get_shopify_analytics
from app.models import ShopifyProduct


def get_shopify_ai_data(
    db: Session,
) -> dict[str, Any]:

    shopify_data = get_shopify_analytics(db)

    store_summary = shopify_data["store_summary"]

    shopify_products = (
        shopify_data
        .get("products", {})
        .get("products", [])
    )

    shopify_orders = (
        shopify_data
        .get("orders", {})
        .get("products", [])
    )

    shopify_customers = (
        shopify_data
        .get("customers", {})
        .get("customers", [])
    )

    # ==========================================
    # STORE DATA
    # ==========================================

    store_data = {
        "store_summary": store_summary
    }

    # ==========================================
    # PRODUCT DATA
    # ==========================================

    products = []

    sold_products = {
        product["product_name"]: product
        for product in shopify_orders
    }

    for product in shopify_products:

        product_name = product["product_name"]

        sales_data = sold_products.get(
            product_name,
            {}
        )

        units_sold = int(
            sales_data.get(
                "units_sold",
                0
            )
        )

        revenue = float(
            sales_data.get(
                "revenue",
                0
            )
        )

        # --------------------------------------
        # Get the actual Shopify product
        # --------------------------------------

        shopify_product = (
            db.query(ShopifyProduct)
            .filter(
                ShopifyProduct.shopify_id
                == product["shopify_id"]
            )
            .first()
        )

        total_cost = 0.0

        if shopify_product:

            for variant in (
                shopify_product.variants or []
            ):

                unit_cost = float(
                    variant.get(
                        "unit_cost"
                    ) or 0
                )

                total_cost += (
                    units_sold
                    * unit_cost
                )

        # --------------------------------------
        # Calculate actual sold profit
        # --------------------------------------

        total_profit = (
            revenue
            - total_cost
        )

        profit_margin = 0

        if revenue > 0:

            profit_margin = (
                total_profit
                / revenue
            ) * 100

        products.append({

            "product_name":
                product_name,

            "units_sold":
                units_sold,

            "current_stock":
                product.get(
                    "inventory",
                    0
                ),

            "total_revenue":
                round(
                    revenue,
                    2
                ),

            "total_cost":
                round(
                    total_cost,
                    2
                ),

            "total_profit":
                round(
                    total_profit,
                    2
                ),

            "profit_margin_percentage":
                round(
                    profit_margin,
                    2
                ),

            "inventory_value":
                product.get(
                    "inventory_value",
                    0
                ),

            "potential_revenue":
                product.get(
                    "potential_revenue",
                    0
                ),

            "potential_profit":
                product.get(
                    "potential_profit",
                    0
                ),
        })

    # ==========================================
    # CUSTOMER DATA
    # ==========================================

    customers = []

    for customer in shopify_customers:

        total_spend = float(
            customer.get(
                "total_spend",
                0
            )
        )

        orders = int(
            customer.get(
                "orders",
                0
            )
        )

        average_order_value = (

            total_spend / orders

            if orders > 0

            else 0
        )

        customers.append({

            "customer_id":
                customer.get(
                    "shopify_id"
                ),

            "name":
                customer.get(
                    "name"
                ),

            "email":
                customer.get(
                    "email"
                ),

            "total_revenue":
                total_spend,

            "total_spend":
                total_spend,

            "total_profit":
                0,

            "orders":
                orders,

            "average_order_value":
                average_order_value,
        })

    customer_data = {
        "customers": customers
    }

    # ==========================================
    # RETURN AI-READY DATA
    # ==========================================

    return {

        "store_data":
            store_data,

        "product_data": {
            "products":
                products
        },

        "customer_data":
            customer_data,

        "historical_snapshots":
            [],
    }