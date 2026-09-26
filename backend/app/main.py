from fastapi import FastAPI
from app.models import Product, StoreMetrics, Order, Customer
from typing import List
from app.database import engine, Base, SessionLocal
from app.models import ProductDB, OrderDB, CustomerDB, StoreSnapshotDB
from datetime import datetime
from ai_engine import generate_insights


app = FastAPI(
    title="E-commerce AI",
    description="AI-powered e-commerce analytics platform",
    version="0.1.0",
)


Base.metadata.create_all(bind=engine)


@app.get("/")
def root():
    return {
        "message": "E-commerce AI API is running",
        "status": "online",
        "version": "0.1.0",
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


# =========================
# PRODUCTS
# =========================

@app.post("/products")
def create_product(product: Product):
    db = SessionLocal()

    try:
        db_product = ProductDB(
            name=product.name,
            price=product.price,
            cost=product.cost,
            quantity=product.quantity
        )

        db.add(db_product)
        db.commit()
        db.refresh(db_product)

        profit_per_item = product.price - product.cost
        total_revenue = product.price * product.quantity
        total_profit = profit_per_item * product.quantity

        return {
            "message": "Product saved successfully",
            "product": product,
            "database_id": db_product.id,
            "analytics": {
                "profit_per_item": profit_per_item,
                "total_revenue": total_revenue,
                "total_profit": total_profit
            }
        }

    finally:
        db.close()


@app.get("/products")
def get_products():
    db = SessionLocal()

    try:
        products = db.query(ProductDB).all()

        return {
            "message": "Products retrieved successfully",
            "total_products": len(products),
            "products": [
                {
                    "id": product.id,
                    "name": product.name,
                    "price": product.price,
                    "cost": product.cost,
                    "quantity": product.quantity
                }
                for product in products
            ]
        }

    finally:
        db.close()


@app.post("/products/analyze")
def analyze_products(products: List[Product]):
    total_revenue = sum(
        product.price * product.quantity
        for product in products
    )

    total_cost = sum(
        product.cost * product.quantity
        for product in products
    )

    total_profit = total_revenue - total_cost

    return {
        "message": "Products analyzed successfully",
        "total_products": len(products),
        "total_revenue": total_revenue,
        "total_cost": total_cost,
        "total_profit": total_profit
    }


# =========================
# PRODUCT ANALYTICS
# =========================

@app.get("/products/analytics")
def get_product_analytics():
    db = SessionLocal()

    try:
        products = db.query(ProductDB).all()

        product_analytics = []

        for product in products:
            orders = db.query(OrderDB).filter(
                OrderDB.product_name == product.name
            ).all()

            total_orders = len(orders)

            total_units_sold = sum(
                order.quantity
                for order in orders
            )

            total_revenue = sum(
                order.price * order.quantity
                for order in orders
            )

            total_cost = sum(
                order.cost * order.quantity
                for order in orders
            )

            total_profit = total_revenue - total_cost

            profit_margin = (
                (total_profit / total_revenue) * 100
                if total_revenue > 0
                else 0
            )

            product_analytics.append({
                "product_id": product.id,
                "product_name": product.name,
                "total_orders": total_orders,
                "total_units_sold": total_units_sold,
                "total_revenue": total_revenue,
                "total_cost": total_cost,
                "total_profit": total_profit,
                "profit_margin_percentage": profit_margin
            })

        return {
            "message": "Product analytics calculated successfully",
            "total_products": len(products),
            "products": product_analytics
        }

    finally:
        db.close()


# =========================
# STORE METRICS
# =========================

@app.post("/store/metrics", response_model=StoreMetrics)
def calculate_store_metrics(products: List[Product]):
    total_revenue = sum(
        product.price * product.quantity
        for product in products
    )

    total_cost = sum(
        product.cost * product.quantity
        for product in products
    )

    total_profit = total_revenue - total_cost

    total_orders = sum(
        product.quantity
        for product in products
    )

    average_order_value = (
        total_revenue / total_orders
        if total_orders > 0
        else 0
    )

    return StoreMetrics(
        total_revenue=total_revenue,
        total_cost=total_cost,
        total_profit=total_profit,
        total_orders=total_orders,
        average_order_value=average_order_value
    )


# =========================
# ORDERS
# =========================

@app.post("/orders")
def create_order(order: Order):
    db = SessionLocal()

    try:
        order_date = order.order_date or datetime.now()

        db_order = OrderDB(
            order_id=order.order_id,
            customer_id=order.customer_id,
            product_name=order.product_name,
            quantity=order.quantity,
            price=order.price,
            cost=order.cost,
            order_date=order_date
        )

        db.add(db_order)
        db.commit()
        db.refresh(db_order)

        total_revenue = order.price * order.quantity
        total_cost = order.cost * order.quantity
        total_profit = total_revenue - total_cost

        return {
            "message": "Order saved successfully",
            "order": {
                "order_id": order.order_id,
                "customer_id": order.customer_id,
                "product_name": order.product_name,
                "quantity": order.quantity,
                "price": order.price,
                "cost": order.cost,
                "order_date": order_date
            },
            "database_id": db_order.id,
            "analytics": {
                "total_revenue": total_revenue,
                "total_cost": total_cost,
                "total_profit": total_profit
            }
        }

    finally:
        db.close()


@app.get("/orders")
def get_orders():
    db = SessionLocal()

    try:
        orders = db.query(OrderDB).all()

        return {
            "message": "Orders retrieved successfully",
            "total_orders": len(orders),
            "orders": [
                {
                    "id": order.id,
                    "order_id": order.order_id,
                    "customer_id": order.customer_id,
                    "customer": {
                        "customer_id": order.customer.customer_id,
                        "name": order.customer.name,
                        "email": order.customer.email
                    },
                    "product_name": order.product_name,
                    "quantity": order.quantity,
                    "price": order.price,
                    "cost": order.cost,
                    "order_date": order.order_date
                }
                for order in orders
            ]
        }

    finally:
        db.close()


@app.post("/orders/analyze")
def analyze_orders(orders: List[Order]):
    total_revenue = sum(
        order.price * order.quantity
        for order in orders
    )

    total_cost = sum(
        order.cost * order.quantity
        for order in orders
    )

    total_profit = total_revenue - total_cost

    total_orders = len(orders)

    average_order_value = (
        total_revenue / total_orders
        if total_orders > 0
        else 0
    )

    return {
        "message": "Orders analyzed successfully",
        "total_orders": total_orders,
        "total_revenue": total_revenue,
        "total_cost": total_cost,
        "total_profit": total_profit,
        "average_order_value": average_order_value
    }


# =========================
# ANALYTICS
# =========================

@app.get("/analytics")
def get_analytics():
    db = SessionLocal()

    try:
        products = db.query(ProductDB).all()
        orders = db.query(OrderDB).all()

        total_revenue = sum(
            order.price * order.quantity
            for order in orders
        )

        total_cost = sum(
            order.cost * order.quantity
            for order in orders
        )

        total_profit = total_revenue - total_cost

        total_orders = len(orders)

        total_units_sold = sum(
            order.quantity
            for order in orders
        )

        average_order_value = (
            total_revenue / total_orders
            if total_orders > 0
            else 0
        )

        profit_margin = (
            (total_profit / total_revenue) * 100
            if total_revenue > 0
            else 0
        )

        return {
            "message": "Analytics calculated successfully",
            "metrics": {
                "total_products": len(products),
                "total_orders": total_orders,
                "total_units_sold": total_units_sold,
                "total_revenue": total_revenue,
                "total_cost": total_cost,
                "total_profit": total_profit,
                "average_order_value": average_order_value,
                "profit_margin_percentage": profit_margin
            }
        }

    finally:
        db.close()


# =========================
# CUSTOMERS
# =========================

@app.post("/customers")
def create_customer(customer: Customer):
    db = SessionLocal()

    try:
        db_customer = CustomerDB(
            customer_id=customer.customer_id,
            name=customer.name,
            email=customer.email
        )

        db.add(db_customer)
        db.commit()
        db.refresh(db_customer)

        return {
            "message": "Customer saved successfully",
            "customer": {
                "customer_id": db_customer.customer_id,
                "name": db_customer.name,
                "email": db_customer.email
            },
            "database_id": db_customer.id
        }

    finally:
        db.close()


@app.get("/customers")
def get_customers():
    db = SessionLocal()

    try:
        customers = db.query(CustomerDB).all()

        return {
            "message": "Customers retrieved successfully",
            "total_customers": len(customers),
            "customers": [
                {
                    "id": customer.id,
                    "customer_id": customer.customer_id,
                    "name": customer.name,
                    "email": customer.email
                }
                for customer in customers
            ]
        }

    finally:
        db.close()


# =========================
# CUSTOMER ANALYTICS
# =========================

@app.get("/customers/analytics")
def get_customer_analytics():
    db = SessionLocal()

    try:
        customers = db.query(CustomerDB).all()

        customer_analytics = []

        for customer in customers:
            orders = db.query(OrderDB).filter(
                OrderDB.customer_id == customer.customer_id
            ).all()

            total_orders = len(orders)

            total_spend = sum(
                order.price * order.quantity
                for order in orders
            )

            total_cost = sum(
                order.cost * order.quantity
                for order in orders
            )

            total_profit = total_spend - total_cost

            average_order_value = (
                total_spend / total_orders
                if total_orders > 0
                else 0
            )

            customer_analytics.append({
                "customer_id": customer.customer_id,
                "name": customer.name,
                "email": customer.email,
                "total_orders": total_orders,
                "total_spend": total_spend,
                "total_profit": total_profit,
                "average_order_value": average_order_value
            })

        return {
            "message": "Customer analytics calculated successfully",
            "total_customers": len(customers),
            "customers": customer_analytics
        }

    finally:
        db.close()


# =========================
# CUSTOMER LIFETIME VALUE
# =========================

@app.get("/customers/ltv")
def get_customer_ltv():
    db = SessionLocal()

    try:
        customers = db.query(CustomerDB).all()

        customer_ltv = []

        for customer in customers:
            orders = db.query(OrderDB).filter(
                OrderDB.customer_id == customer.customer_id
            ).all()

            total_orders = len(orders)

            total_spend = sum(
                order.price * order.quantity
                for order in orders
            )

            total_profit = sum(
                (order.price - order.cost) * order.quantity
                for order in orders
            )

            average_order_value = (
                total_spend / total_orders
                if total_orders > 0
                else 0
            )

            lifetime_value = total_spend

            customer_ltv.append({
                "customer_id": customer.customer_id,
                "name": customer.name,
                "email": customer.email,
                "total_orders": total_orders,
                "total_spend": total_spend,
                "total_profit": total_profit,
                "average_order_value": average_order_value,
                "lifetime_value": lifetime_value
            })

        return {
            "message": "Customer lifetime value calculated successfully",
            "total_customers": len(customers),
            "customers": customer_ltv
        }

    finally:
        db.close()


# =========================
# CUSTOMER RETENTION
# =========================

@app.get("/customers/retention")
def get_customer_retention():
    db = SessionLocal()

    try:
        customers = db.query(CustomerDB).all()

        total_customers = len(customers)
        customers_with_orders = 0
        returning_customers = 0
        new_customers = 0

        for customer in customers:
            orders = db.query(OrderDB).filter(
                OrderDB.customer_id == customer.customer_id
            ).all()

            total_orders = len(orders)

            if total_orders > 0:
                customers_with_orders += 1

                if total_orders > 1:
                    returning_customers += 1
                else:
                    new_customers += 1

        retention_rate = (
            (returning_customers / customers_with_orders) * 100
            if customers_with_orders > 0
            else 0
        )

        return {
            "message": "Customer retention calculated successfully",
            "metrics": {
                "total_customers": total_customers,
                "customers_with_orders": customers_with_orders,
                "new_customers": new_customers,
                "returning_customers": returning_customers,
                "retention_rate_percentage": retention_rate
            }
        }

    finally:
        db.close()


# =========================
# CUSTOMER COHORT ANALYTICS
# =========================

@app.get("/customers/cohorts")
def get_customer_cohorts():
    db = SessionLocal()

    try:
        customers = db.query(CustomerDB).all()

        cohorts = {}

        for customer in customers:
            orders = db.query(OrderDB).filter(
                OrderDB.customer_id == customer.customer_id
            ).order_by(
                OrderDB.order_date
            ).all()

            if not orders:
                continue

            first_order_date = orders[0].order_date
            cohort_month = first_order_date.strftime("%Y-%m")

            if cohort_month not in cohorts:
                cohorts[cohort_month] = {
                    "cohort_month": cohort_month,
                    "customers": set(),
                    "total_revenue": 0,
                    "returning_customers": set()
                }

            cohorts[cohort_month]["customers"].add(
                customer.customer_id
            )

            for order in orders:
                cohorts[cohort_month]["total_revenue"] += (
                    order.price * order.quantity
                )

            if len(orders) > 1:
                cohorts[cohort_month]["returning_customers"].add(
                    customer.customer_id
                )

        cohort_results = []

        for cohort_month, cohort_data in sorted(cohorts.items()):
            total_customers = len(cohort_data["customers"])

            returning_customers = len(
                cohort_data["returning_customers"]
            )

            retention_rate = (
                (returning_customers / total_customers) * 100
                if total_customers > 0
                else 0
            )

            cohort_results.append({
                "cohort_month": cohort_month,
                "total_customers": total_customers,
                "returning_customers": returning_customers,
                "retention_rate_percentage": retention_rate,
                "total_revenue": cohort_data["total_revenue"]
            })

        return {
            "message": "Customer cohort analytics calculated successfully",
            "total_cohorts": len(cohort_results),
            "cohorts": cohort_results
        }

    finally:
        db.close()


# =========================
# AI INSIGHTS DATA
# =========================

@app.get("/ai/insights-data")
def get_ai_insights_data():
    db = SessionLocal()

    try:
        products = db.query(ProductDB).all()
        orders = db.query(OrderDB).all()
        customers = db.query(CustomerDB).all()

        total_revenue = sum(
            order.price * order.quantity
            for order in orders
        )

        total_cost = sum(
            order.cost * order.quantity
            for order in orders
        )

        total_profit = total_revenue - total_cost

        total_orders = len(orders)

        total_customers = len(customers)

        total_units_sold = sum(
            order.quantity
            for order in orders
        )

        average_order_value = (
            total_revenue / total_orders
            if total_orders > 0
            else 0
        )

        profit_margin = (
            (total_profit / total_revenue) * 100
            if total_revenue > 0
            else 0
        )

        return {
            "store_summary": {
                "total_products": len(products),
                "total_customers": total_customers,
                "total_orders": total_orders,
                "total_units_sold": total_units_sold,
                "total_revenue": total_revenue,
                "total_cost": total_cost,
                "total_profit": total_profit,
                "average_order_value": average_order_value,
                "profit_margin_percentage": profit_margin
            }
        }

    finally:
        db.close()


# =========================
# LOCAL AI INSIGHTS ENGINE
# =========================

@app.get("/ai/insights")
def get_ai_insights():
    db = SessionLocal()

    try:
        products = db.query(ProductDB).all()
        orders = db.query(OrderDB).all()
        customers = db.query(CustomerDB).all()

        # =========================
        # STORE METRICS
        # =========================

        total_revenue = sum(
            order.price * order.quantity
            for order in orders
        )

        total_cost = sum(
            order.cost * order.quantity
            for order in orders
        )

        total_profit = total_revenue - total_cost

        total_orders = len(orders)
        total_customers = len(customers)

        total_units_sold = sum(
            order.quantity
            for order in orders
        )

        average_order_value = (
            total_revenue / total_orders
            if total_orders > 0
            else 0
        )

        profit_margin = (
            (total_profit / total_revenue) * 100
            if total_revenue > 0
            else 0
        )

        # =========================
        # PRODUCT ANALYTICS
        # =========================

        product_analytics = []

        for product in products:

            product_orders = db.query(OrderDB).filter(
                OrderDB.product_name == product.name
            ).all()

            total_product_orders = len(product_orders)

            total_units_sold_product = sum(
                order.quantity
                for order in product_orders
            )

            product_revenue = sum(
                order.price * order.quantity
                for order in product_orders
            )

            product_cost = sum(
                order.cost * order.quantity
                for order in product_orders
            )

            product_profit = product_revenue - product_cost

            product_margin = (
                (product_profit / product_revenue) * 100
                if product_revenue > 0
                else 0
            )

            product_analytics.append({
                "product_id": product.id,
                "product_name": product.name,
                "total_orders": total_product_orders,
                "total_units_sold": total_units_sold_product,
                "total_revenue": product_revenue,
                "total_cost": product_cost,
                "total_profit": product_profit,
                "profit_margin_percentage": product_margin
            })

        # =========================
        # CUSTOMER ANALYTICS
        # =========================

        customer_analytics = []

        for customer in customers:

            customer_orders = db.query(OrderDB).filter(
                OrderDB.customer_id == customer.customer_id
            ).all()

            customer_total_orders = len(customer_orders)

            customer_total_spend = sum(
                order.price * order.quantity
                for order in customer_orders
            )

            customer_total_cost = sum(
                order.cost * order.quantity
                for order in customer_orders
            )

            customer_total_profit = (
                customer_total_spend - customer_total_cost
            )

            customer_average_order_value = (
                customer_total_spend / customer_total_orders
                if customer_total_orders > 0
                else 0
            )

            customer_analytics.append({
                "customer_id": customer.customer_id,
                "name": customer.name,
                "email": customer.email,
                "total_orders": customer_total_orders,
                "total_spend": customer_total_spend,
                "total_profit": customer_total_profit,
                "average_order_value": customer_average_order_value
            })

        # =========================
        # AI DATA
        # =========================

        store_data = {
            "store_summary": {
                "total_products": len(products),
                "total_customers": total_customers,
                "total_orders": total_orders,
                "total_units_sold": total_units_sold,
                "total_revenue": total_revenue,
                "total_cost": total_cost,
                "total_profit": total_profit,
                "average_order_value": average_order_value,
                "profit_margin_percentage": profit_margin
            }
        }

        product_data = {
            "products": product_analytics
        }

        customer_data = {
            "customers": customer_analytics
        }

        return generate_insights(
            store_data,
            product_data,
            customer_data
        )

    finally:
        db.close
        # =========================
# STORE SNAPSHOTS
# =========================

@app.post("/analytics/snapshot")
def create_store_snapshot():
    db = SessionLocal()

    try:
        products = db.query(ProductDB).all()
        orders = db.query(OrderDB).all()
        customers = db.query(CustomerDB).all()

        total_revenue = sum(
            order.price * order.quantity
            for order in orders
        )

        total_cost = sum(
            order.cost * order.quantity
            for order in orders
        )

        total_profit = total_revenue - total_cost

        total_orders = len(orders)
        total_customers = len(customers)

        average_order_value = (
            total_revenue / total_orders
            if total_orders > 0
            else 0
        )

        profit_margin = (
            (total_profit / total_revenue) * 100
            if total_revenue > 0
            else 0
        )

        snapshot = StoreSnapshotDB(
            total_revenue=total_revenue,
            total_cost=total_cost,
            total_profit=total_profit,
            total_orders=total_orders,
            total_customers=total_customers,
            average_order_value=average_order_value,
            profit_margin_percentage=profit_margin
        )

        db.add(snapshot)
        db.commit()
        db.refresh(snapshot)

        return {
            "message": "Store snapshot created successfully",
            "snapshot": {
                "id": snapshot.id,
                "snapshot_date": snapshot.snapshot_date,
                "total_revenue": snapshot.total_revenue,
                "total_cost": snapshot.total_cost,
                "total_profit": snapshot.total_profit,
                "total_orders": snapshot.total_orders,
                "total_customers": snapshot.total_customers,
                "average_order_value": snapshot.average_order_value,
                "profit_margin_percentage": snapshot.profit_margin_percentage
            }
        }

    finally:
        db.close()
        # =========================
# GET STORE SNAPSHOTS
# =========================

@app.get("/analytics/snapshots")
def get_store_snapshots():
    db = SessionLocal()

    try:
        snapshots = db.query(StoreSnapshotDB).order_by(
            StoreSnapshotDB.snapshot_date
        ).all()

        return {
            "message": "Store snapshots retrieved successfully",
            "total_snapshots": len(snapshots),
            "snapshots": [
                {
                    "id": snapshot.id,
                    "snapshot_date": snapshot.snapshot_date,
                    "total_revenue": snapshot.total_revenue,
                    "total_cost": snapshot.total_cost,
                    "total_profit": snapshot.total_profit,
                    "total_orders": snapshot.total_orders,
                    "total_customers": snapshot.total_customers,
                    "average_order_value": snapshot.average_order_value,
                    "profit_margin_percentage": snapshot.profit_margin_percentage
                }
                for snapshot in snapshots
            ]
        }

    finally:
        db.close()