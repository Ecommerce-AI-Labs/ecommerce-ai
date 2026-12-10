from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import engine, Base, SessionLocal
from app.models import (
    Product,
    ProductDB,
    Customer,
    CustomerDB,
    Order,
    OrderDB,
    StoreMetrics,
    StoreSnapshotDB,
    ShopifyProduct
)

from ai_engine import generate_insights
from business_questions import generate_business_questions
from answer_engine import generate_business_answers
from question_engine import understand_question
from query_engine import answer_business_question
from recommendation_engine import generate_business_recommendations
from data_selector import select_relevant_data

from integrations.shopify.ai_adapter import get_shopify_ai_data
from integrations.shopify.sync import (
    sync_products,
    sync_orders,
    sync_customers,
)
from datetime import datetime

# Import SaaS models before create_all so their tables are registered.
from app import saas_models as _saas_models
from app.routers.businesses import router as businesses_router
from app.routers.notifications import router as notifications_router
from app.routers.reports import router as reports_router
from app.routers.forecasting import router as forecasting_router
from app.routers.integrations import router as integrations_router
from app.routers.billing import router as billing_router
from app.routers.ai import router as ai_router
from app.routers.sync import router as sync_router
from app.routers.auth import router as auth_router
from app.routers.oauth import router as oauth_router


# ==========================================
# DATABASE SETUP
# ==========================================

Base.metadata.create_all(bind=engine)


# ==========================================
# FASTAPI APP
# ==========================================

app = FastAPI(
    title="E-commerce AI Analytics API",
    description="AI-powered e-commerce analytics backend",
    version="1.0.0",
)


# ==========================================
# DATABASE SESSION
# ==========================================

def get_db():
    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()


# ==========================================
# ROOT
# ==========================================

@app.get("/")
def root():

    return {
        "message": "E-commerce AI backend is running"
    }


# ==========================================
# HEALTH
# ==========================================

@app.get("/health")
def health():

    return {
        "status": "healthy"
    }


# ==========================================
# PRODUCTS
# ==========================================

@app.post("/products")
def create_product(
    product: Product,
    db: Session = Depends(get_db)
):

    new_product = ProductDB(
        name=product.name,
        price=product.price,
        cost=product.cost,
        quantity=product.quantity,
    )

    db.add(new_product)
    db.commit()
    db.refresh(new_product)

    return {
        "message": "Product created successfully",
        "product": {
            "id": new_product.id,
            "name": new_product.name,
            "price": new_product.price,
            "cost": new_product.cost,
            "quantity": new_product.quantity,
        },
    }


@app.get("/products")
def get_products(
    db: Session = Depends(get_db)
):

    products = db.query(ProductDB).all()

    return {
        "products": [
            {
                "id": product.id,
                "name": product.name,
                "price": product.price,
                "cost": product.cost,
                "quantity": product.quantity,
            }
            for product in products
        ]
    }


# ==========================================
# PRODUCT ANALYSIS
# ==========================================

@app.get("/products/analyze")
def analyze_products(
    db: Session = Depends(get_db)
):

    products = db.query(ProductDB).all()

    results = []

    for product in products:

        margin = 0

        if product.price > 0:

            margin = (
                (product.price - product.cost)
                / product.price
            ) * 100

        results.append(
            {
                "product_name": product.name,
                "price": product.price,
                "cost": product.cost,
                "current_stock": product.quantity,
                "profit_per_unit": (
                    product.price - product.cost
                ),
                "profit_margin_percentage": margin,
            }
        )

    return {
        "products": results
    }


# ==========================================
# PRODUCT ANALYTICS
# ==========================================

@app.get("/products/analytics")
def product_analytics(
    db: Session = Depends(get_db)
):

    products = db.query(ProductDB).all()

    results = []

    for product in products:

        order_data = (
            db.query(
                func.coalesce(
                    func.sum(OrderDB.quantity),
                    0
                ),
                func.coalesce(
                    func.sum(
                        OrderDB.quantity
                        * OrderDB.price
                    ),
                    0
                ),
                func.coalesce(
                    func.sum(
                        OrderDB.quantity
                        * OrderDB.cost
                    ),
                    0
                ),
            )
            .filter(
                OrderDB.product_name == product.name
            )
            .first()
        )

        units_sold = order_data[0] or 0
        product_revenue = order_data[1] or 0
        product_cost = order_data[2] or 0

        product_profit = (
            product_revenue - product_cost
        )

        product_margin = 0

        if product_revenue > 0:

            product_margin = (
                product_profit
                / product_revenue
            ) * 100

        inventory_value = (
            product.cost
            * product.quantity
        )

        potential_revenue = (
            product.price
            * product.quantity
        )

        potential_profit = (
            product.price
            - product.cost
        ) * product.quantity

        results.append(
            {
                "product_name": product.name,
                "units_sold": units_sold,
                "current_stock": product.quantity,
                "total_revenue": product_revenue,
                "total_cost": product_cost,
                "total_profit": product_profit,
                "profit_margin_percentage": product_margin,
                "inventory_value": inventory_value,
                "potential_revenue": potential_revenue,
                "potential_profit": potential_profit,
            }
        )

    return {
        "products": results
    }


# ==========================================
# STORE METRICS
# ==========================================

@app.get("/store/metrics")
def store_metrics(
    db: Session = Depends(get_db)
):

    total_revenue = (
        db.query(
            func.coalesce(
                func.sum(
                    OrderDB.quantity
                    * OrderDB.price
                ),
                0
            )
        )
        .scalar()
    )

    total_cost = (
        db.query(
            func.coalesce(
                func.sum(
                    OrderDB.quantity
                    * OrderDB.cost
                ),
                0
            )
        )
        .scalar()
    )

    total_orders = (
        db.query(OrderDB)
        .count()
    )

    total_customers = (
        db.query(CustomerDB)
        .count()
    )

    total_profit = (
        total_revenue - total_cost
    )

    average_order_value = 0

    if total_orders > 0:

        total_order_revenue = (
            db.query(
                func.sum(
                    OrderDB.quantity
                    * OrderDB.price
                )
            )
            .scalar()
        ) or 0

        average_order_value = (
            total_order_revenue
            / total_orders
        )

    profit_margin_percentage = 0

    if total_revenue > 0:

        profit_margin_percentage = (
            total_profit
            / total_revenue
        ) * 100

    return {
        "store_summary": {
            "total_revenue": total_revenue,
            "total_cost": total_cost,
            "total_profit": total_profit,
            "total_orders": total_orders,
            "total_customers": total_customers,
            "average_order_value": average_order_value,
            "profit_margin_percentage": profit_margin_percentage,
        }
    }


# ==========================================
# ORDERS
# ==========================================

@app.post("/orders")
def create_order(
    order: Order,
    db: Session = Depends(get_db)
):

    existing_order = (
        db.query(OrderDB)
        .filter(
            OrderDB.order_id == order.order_id
        )
        .first()
    )

    if existing_order:

        raise HTTPException(
            status_code=400,
            detail="Order ID already exists"
        )

    customer = (
        db.query(CustomerDB)
        .filter(
            CustomerDB.customer_id
            == order.customer_id
        )
        .first()
    )

    if not customer:

        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    new_order = OrderDB(
        order_id=order.order_id,
        customer_id=order.customer_id,
        product_name=order.product_name,
        quantity=order.quantity,
        price=order.price,
        cost=order.cost,
        order_date=(
            order.order_date
            if order.order_date
            else datetime.now()
        ),
    )

    db.add(new_order)
    db.commit()
    db.refresh(new_order)

    return {
        "message": "Order created successfully",
        "order": {
            "id": new_order.id,
            "order_id": new_order.order_id,
            "customer_id": new_order.customer_id,
            "product_name": new_order.product_name,
            "quantity": new_order.quantity,
            "price": new_order.price,
            "cost": new_order.cost,
            "order_date": new_order.order_date,
        },
    }


@app.get("/orders")
def get_orders(
    db: Session = Depends(get_db)
):

    orders = db.query(OrderDB).all()

    return {
        "orders": [
            {
                "id": order.id,
                "order_id": order.order_id,
                "customer_id": order.customer_id,
                "product_name": order.product_name,
                "quantity": order.quantity,
                "price": order.price,
                "cost": order.cost,
                "order_date": order.order_date,
            }
            for order in orders
        ]
    }


# ==========================================
# ORDER ANALYSIS
# ==========================================

@app.get("/orders/analyze")
def analyze_orders(
    db: Session = Depends(get_db)
):

    orders = db.query(OrderDB).all()

    total_revenue = 0
    total_cost = 0
    total_profit = 0

    results = []

    for order in orders:

        revenue = (
            order.quantity
            * order.price
        )

        cost = (
            order.quantity
            * order.cost
        )

        profit = (
            revenue - cost
        )

        total_revenue += revenue
        total_cost += cost
        total_profit += profit

        results.append(
            {
                "order_id": order.order_id,
                "customer_id": order.customer_id,
                "product_name": order.product_name,
                "quantity": order.quantity,
                "revenue": revenue,
                "cost": cost,
                "profit": profit,
                "order_date": order.order_date,
            }
        )

    return {
        "summary": {
            "total_revenue": total_revenue,
            "total_cost": total_cost,
            "total_profit": total_profit,
            "total_orders": len(orders),
        },
        "orders": results,
    }


# ==========================================
# GENERAL ANALYTICS
# ==========================================

@app.get("/analytics")
def analytics(
    db: Session = Depends(get_db)
):

    metrics = store_metrics(db)

    return metrics


# ==========================================
# CUSTOMERS
# ==========================================

@app.post("/customers")
def create_customer(
    customer: Customer,
    db: Session = Depends(get_db)
):

    existing_customer = (
        db.query(CustomerDB)
        .filter(
            CustomerDB.customer_id
            == customer.customer_id
        )
        .first()
    )

    if existing_customer:

        raise HTTPException(
            status_code=400,
            detail="Customer ID already exists"
        )

    new_customer = CustomerDB(
        customer_id=customer.customer_id,
        name=customer.name,
        email=customer.email,
    )

    db.add(new_customer)
    db.commit()
    db.refresh(new_customer)

    return {
        "message": "Customer created successfully",
        "customer": {
            "id": new_customer.id,
            "customer_id": new_customer.customer_id,
            "name": new_customer.name,
            "email": new_customer.email,
        },
    }


@app.get("/customers")
def get_customers(
    db: Session = Depends(get_db)
):

    customers = db.query(CustomerDB).all()

    return {
        "customers": [
            {
                "id": customer.id,
                "customer_id": customer.customer_id,
                "name": customer.name,
                "email": customer.email,
            }
            for customer in customers
        ]
    }


# ==========================================
# CUSTOMER ANALYTICS
# ==========================================

@app.get("/customers/analytics")
def customer_analytics(
    db: Session = Depends(get_db)
):

    customers = db.query(CustomerDB).all()

    results = []

    for customer in customers:

        customer_orders = (
            db.query(OrderDB)
            .filter(
                OrderDB.customer_id
                == customer.customer_id
            )
            .all()
        )

        total_orders = len(
            customer_orders
        )

        total_spend = sum(
            order.quantity
            * order.price
            for order in customer_orders
        )

        total_cost = sum(
            order.quantity
            * order.cost
            for order in customer_orders
        )

        total_profit = (
            total_spend
            - total_cost
        )

        average_order_value = 0

        if total_orders > 0:

            average_order_value = (
                total_spend
                / total_orders
            )

        results.append(
            {
                "customer_id": customer.customer_id,
                "name": customer.name,
                "email": customer.email,
                "total_orders": total_orders,
                "total_revenue": total_spend,
                "total_spend": total_spend,
                "total_profit": total_profit,
                "average_order_value": average_order_value,
            }
        )

    return {
        "customers": results
    }


# ==========================================
# CUSTOMER LTV
# ==========================================

@app.get("/customers/ltv")
def customer_ltv(
    db: Session = Depends(get_db)
):

    customers = customer_analytics(
        db
    )["customers"]

    results = []

    for customer in customers:

        results.append(
            {
                "customer_id":
                    customer["customer_id"],

                "name":
                    customer["name"],

                "estimated_lifetime_value":
                    customer["total_profit"],
            }
        )

    return {
        "customers": results
    }


# ==========================================
# CUSTOMER RETENTION
# ==========================================

@app.get("/customers/retention")
def customer_retention(
    db: Session = Depends(get_db)
):

    customers = customer_analytics(
        db
    )["customers"]

    returning_customers = sum(
        1
        for customer in customers
        if customer["total_orders"] > 1
    )

    one_time_customers = sum(
        1
        for customer in customers
        if customer["total_orders"] == 1
    )

    total_customers = len(
        customers
    )

    retention_rate = 0

    if total_customers > 0:

        retention_rate = (
            returning_customers
            / total_customers
        ) * 100

    return {
        "total_customers":
            total_customers,

        "returning_customers":
            returning_customers,

        "one_time_customers":
            one_time_customers,

        "retention_rate_percentage":
            retention_rate,
    }


# ==========================================
# CUSTOMER COHORTS
# ==========================================

@app.get("/customers/cohorts")
def customer_cohorts(
    db: Session = Depends(get_db)
):

    customers = db.query(
        CustomerDB
    ).all()

    cohorts = {}

    for customer in customers:

        first_order = (
            db.query(OrderDB)
            .filter(
                OrderDB.customer_id
                == customer.customer_id
            )
            .order_by(
                OrderDB.order_date.asc()
            )
            .first()
        )

        if not first_order:
            continue

        cohort_month = (
            first_order.order_date
            .strftime("%Y-%m")
        )

        if cohort_month not in cohorts:

            cohorts[cohort_month] = {
                "customers": 0,
                "revenue": 0,
                "profit": 0,
            }

        cohorts[cohort_month][
            "customers"
        ] += 1

        customer_orders = (
            db.query(OrderDB)
            .filter(
                OrderDB.customer_id
                == customer.customer_id
            )
            .all()
        )

        for order in customer_orders:

            revenue = (
                order.quantity
                * order.price
            )

            cost = (
                order.quantity
                * order.cost
            )

            cohorts[cohort_month][
                "revenue"
            ] += revenue

            cohorts[cohort_month][
                "profit"
            ] += (
                revenue - cost
            )

    return {
        "cohorts": cohorts
    }


# ==========================================
# AI INSIGHTS DATA
# ==========================================

@app.get("/ai/insights-data")
def ai_insights_data(
    db: Session = Depends(get_db)
):

    store_data = store_metrics(
        db
    )

    product_data = product_analytics(
        db
    )

    customer_data = customer_analytics(
        db
    )

    return {
        "store_data": store_data,
        "product_data": product_data,
        "customer_data": customer_data,
    }


# ==========================================
# AI INSIGHTS
# ==========================================

@app.get("/ai/insights")
def ai_insights(
    db: Session = Depends(get_db)
):

    store_data = store_metrics(
        db
    )

    product_data = product_analytics(
        db
    )

    customer_data = customer_analytics(
        db
    )

    snapshots = (
        db.query(StoreSnapshotDB)
        .order_by(
            StoreSnapshotDB.snapshot_date.desc()
        )
        .all()
    )

    comparison_data = None

    if len(snapshots) >= 2:

        current_snapshot = snapshots[0]
        previous_snapshot = snapshots[1]

        revenue_change = (
            current_snapshot.total_revenue
            - previous_snapshot.total_revenue
        )

        cost_change = (
            current_snapshot.total_cost
            - previous_snapshot.total_cost
        )

        profit_change = (
            current_snapshot.total_profit
            - previous_snapshot.total_profit
        )

        orders_change = (
            current_snapshot.total_orders
            - previous_snapshot.total_orders
        )

        aov_change = (
            current_snapshot.average_order_value
            - previous_snapshot.average_order_value
        )

        revenue_percentage_change = (
            (
                revenue_change
                / previous_snapshot.total_revenue
            ) * 100
            if previous_snapshot.total_revenue != 0
            else None
        )

        cost_percentage_change = (
            (
                cost_change
                / previous_snapshot.total_cost
            ) * 100
            if previous_snapshot.total_cost != 0
            else None
        )

        profit_percentage_change = (
            (
                profit_change
                / previous_snapshot.total_profit
            ) * 100
            if previous_snapshot.total_profit != 0
            else None
        )

        orders_percentage_change = (
            (
                orders_change
                / previous_snapshot.total_orders
            ) * 100
            if previous_snapshot.total_orders != 0
            else None
        )

        aov_percentage_change = (
            (
                aov_change
                / previous_snapshot.average_order_value
            ) * 100
            if previous_snapshot.average_order_value != 0
            else None
        )

        comparison_data = {

            "current_snapshot": {
                "id": current_snapshot.id,
                "snapshot_date": current_snapshot.snapshot_date,
                "revenue": current_snapshot.total_revenue,
                "cost": current_snapshot.total_cost,
                "profit": current_snapshot.total_profit,
                "orders": current_snapshot.total_orders,
                "average_order_value":
                    current_snapshot.average_order_value,
            },

            "previous_snapshot": {
                "id": previous_snapshot.id,
                "snapshot_date": previous_snapshot.snapshot_date,
                "revenue": previous_snapshot.total_revenue,
                "cost": previous_snapshot.total_cost,
                "profit": previous_snapshot.total_profit,
                "orders": previous_snapshot.total_orders,
                "average_order_value":
                    previous_snapshot.average_order_value,
            },

            "changes": {
                "revenue_change": revenue_change,
                "cost_change": cost_change,
                "profit_change": profit_change,
                "orders_change": orders_change,
                "average_order_value_change": aov_change,
            },

            "percentage_changes": {
                "revenue_percentage_change":
                    revenue_percentage_change,
                "cost_percentage_change":
                    cost_percentage_change,
                "profit_percentage_change":
                    profit_percentage_change,
                "orders_percentage_change":
                    orders_percentage_change,
                "average_order_value_percentage_change":
                    aov_percentage_change,
            },
        }

    historical_snapshots = []

    for snapshot in snapshots:

        historical_snapshots.append(
            {
                "id": snapshot.id,
                "snapshot_date":
                    snapshot.snapshot_date,
                "total_revenue":
                    snapshot.total_revenue,
                "total_cost":
                    snapshot.total_cost,
                "total_profit":
                    snapshot.total_profit,
                "total_orders":
                    snapshot.total_orders,
                "total_customers":
                    snapshot.total_customers,
                "average_order_value":
                    snapshot.average_order_value,
                "profit_margin_percentage":
                    snapshot.profit_margin_percentage,
            }
        )

    insights = generate_insights(
        store_data=store_data,
        product_data=product_data,
        customer_data=customer_data,
        comparison_data=comparison_data,
        historical_snapshots=historical_snapshots,
    )

    return insights


# ==========================================
# AI BUSINESS QUESTIONS
# ==========================================

@app.get("/ai/questions")
def ai_questions(
    db: Session = Depends(get_db)
):

    store_data = store_metrics(db)
    product_data = product_analytics(db)
    customer_data = customer_analytics(db)

    snapshots = (
        db.query(StoreSnapshotDB)
        .order_by(
            StoreSnapshotDB.snapshot_date.desc()
        )
        .all()
    )

    historical_snapshots = []

    for snapshot in snapshots:

        historical_snapshots.append(
            {
                "id": snapshot.id,
                "snapshot_date":
                    snapshot.snapshot_date,
                "total_revenue":
                    snapshot.total_revenue,
                "total_cost":
                    snapshot.total_cost,
                "total_profit":
                    snapshot.total_profit,
                "total_orders":
                    snapshot.total_orders,
                "total_customers":
                    snapshot.total_customers,
                "average_order_value":
                    snapshot.average_order_value,
                "profit_margin_percentage":
                    snapshot.profit_margin_percentage,
            }
        )

    questions = generate_business_questions(
        store_data=store_data,
        product_data=product_data,
        customer_data=customer_data,
        historical_snapshots=historical_snapshots,
    )

    return {
        "questions": questions
    }


# ==========================================
# AI BUSINESS ANSWERS
# ==========================================

@app.get("/ai/answers")
def ai_answers(
    db: Session = Depends(get_db)
):

    store_data = store_metrics(db)
    product_data = product_analytics(db)
    customer_data = customer_analytics(db)

    snapshots = (
        db.query(StoreSnapshotDB)
        .order_by(
            StoreSnapshotDB.snapshot_date.desc()
        )
        .all()
    )

    historical_snapshots = []

    for snapshot in snapshots:

        historical_snapshots.append(
            {
                "id": snapshot.id,
                "snapshot_date":
                    snapshot.snapshot_date,
                "total_revenue":
                    snapshot.total_revenue,
                "total_cost":
                    snapshot.total_cost,
                "total_profit":
                    snapshot.total_profit,
                "total_orders":
                    snapshot.total_orders,
                "total_customers":
                    snapshot.total_customers,
                "average_order_value":
                    snapshot.average_order_value,
                "profit_margin_percentage":
                    snapshot.profit_margin_percentage,
            }
        )

    answers = generate_business_answers(
        store_data=store_data,
        product_data=product_data,
        customer_data=customer_data,
        historical_snapshots=historical_snapshots,
    )

    return {
        "answers": answers
    }


# ==========================================
# CREATE ANALYTICS SNAPSHOT
# ==========================================

@app.post("/analytics/snapshot")
def create_snapshot(
    db: Session = Depends(get_db)
):

    metrics = store_metrics(db)["store_summary"]

    snapshot = StoreSnapshotDB(
        total_revenue=metrics["total_revenue"],
        total_cost=metrics["total_cost"],
        total_profit=metrics["total_profit"],
        total_orders=metrics["total_orders"],
        total_customers=metrics["total_customers"],
        average_order_value=metrics["average_order_value"],
        profit_margin_percentage=
            metrics["profit_margin_percentage"],
    )

    db.add(snapshot)
    db.commit()
    db.refresh(snapshot)

    return {
        "message":
            "Analytics snapshot created successfully",

        "snapshot": {
            "id": snapshot.id,
            "snapshot_date":
                snapshot.snapshot_date,
            "total_revenue":
                snapshot.total_revenue,
            "total_cost":
                snapshot.total_cost,
            "total_profit":
                snapshot.total_profit,
            "total_orders":
                snapshot.total_orders,
            "total_customers":
                snapshot.total_customers,
            "average_order_value":
                snapshot.average_order_value,
            "profit_margin_percentage":
                snapshot.profit_margin_percentage,
        },
    }


# ==========================================
# GET SNAPSHOTS
# ==========================================

@app.get("/analytics/snapshots")
def get_snapshots(
    db: Session = Depends(get_db)
):

    snapshots = (
        db.query(StoreSnapshotDB)
        .order_by(
            StoreSnapshotDB.snapshot_date.desc()
        )
        .all()
    )

    return {
        "snapshots": [
            {
                "id": snapshot.id,
                "snapshot_date":
                    snapshot.snapshot_date,
                "total_revenue":
                    snapshot.total_revenue,
                "total_cost":
                    snapshot.total_cost,
                "total_profit":
                    snapshot.total_profit,
                "total_orders":
                    snapshot.total_orders,
                "total_customers":
                    snapshot.total_customers,
                "average_order_value":
                    snapshot.average_order_value,
                "profit_margin_percentage":
                    snapshot.profit_margin_percentage,
            }
            for snapshot in snapshots
        ]
    }


# ==========================================
# SNAPSHOT COMPARISON
# ==========================================

@app.get("/analytics/snapshots/compare")
def compare_snapshots(
    db: Session = Depends(get_db)
):

    snapshots = (
        db.query(StoreSnapshotDB)
        .order_by(
            StoreSnapshotDB.snapshot_date.desc()
        )
        .all()
    )

    if len(snapshots) < 2:

        raise HTTPException(
            status_code=400,
            detail="At least two snapshots are required for comparison"
        )

    current = snapshots[0]
    previous = snapshots[1]

    revenue_change = (
        current.total_revenue
        - previous.total_revenue
    )

    cost_change = (
        current.total_cost
        - previous.total_cost
    )

    profit_change = (
        current.total_profit
        - previous.total_profit
    )

    orders_change = (
        current.total_orders
        - previous.total_orders
    )

    aov_change = (
        current.average_order_value
        - previous.average_order_value
    )

    def percentage_change(
        current_value,
        previous_value
    ):

        if previous_value == 0:

            if current_value == 0:
                return 0

            return None

        return (
            (
                current_value
                - previous_value
            )
            / previous_value
        ) * 100

    revenue_percentage = percentage_change(
        current.total_revenue,
        previous.total_revenue
    )

    cost_percentage = percentage_change(
        current.total_cost,
        previous.total_cost
    )

    profit_percentage = percentage_change(
        current.total_profit,
        previous.total_profit
    )

    orders_percentage = percentage_change(
        current.total_orders,
        previous.total_orders
    )

    aov_percentage = percentage_change(
        current.average_order_value,
        previous.average_order_value
    )

    return {
        "current_snapshot": {
            "id": current.id,
            "snapshot_date":
                current.snapshot_date,
            "revenue":
                current.total_revenue,
            "cost":
                current.total_cost,
            "profit":
                current.total_profit,
            "orders":
                current.total_orders,
            "average_order_value":
                current.average_order_value,
        },

        "previous_snapshot": {
            "id": previous.id,
            "snapshot_date":
                previous.snapshot_date,
            "revenue":
                previous.total_revenue,
            "cost":
                previous.total_cost,
            "profit":
                previous.total_profit,
            "orders":
                previous.total_orders,
            "average_order_value":
                previous.average_order_value,
        },

        "changes": {
            "revenue_change":
                revenue_change,
            "cost_change":
                cost_change,
            "profit_change":
                profit_change,
            "orders_change":
                orders_change,
            "average_order_value_change":
                aov_change,
        },

        "percentage_changes": {
            "revenue_percentage_change":
                revenue_percentage,
            "cost_percentage_change":
                cost_percentage,
            "profit_percentage_change":
                profit_percentage,
            "orders_percentage_change":
                orders_percentage,
            "average_order_value_change":
                aov_percentage,
        },
    }


# ==========================================
# AI BUSINESS QUESTION ANSWER
# ==========================================

@app.get("/ai/ask")
def ai_ask(
    question: str,
    db: Session = Depends(get_db)
):

    # ==========================================
    # UNDERSTAND THE QUESTION
    # ==========================================

    understanding = understand_question(
        question
    )

    intent = understanding.get(
        "intent",
        "unknown"
    )

    # ==========================================
    # GET CURRENT BUSINESS DATA
    # ==========================================

    store_data = store_metrics(db)
    product_data = product_analytics(db)
    customer_data = customer_analytics(db)

    # ==========================================
    # GET HISTORICAL SNAPSHOTS
    # ==========================================

    snapshots = (
        db.query(StoreSnapshotDB)
        .order_by(
            StoreSnapshotDB.snapshot_date.desc()
        )
        .all()
    )

    historical_snapshots = []

    for snapshot in snapshots:

        historical_snapshots.append(
            {
                "id": snapshot.id,
                "snapshot_date":
                    snapshot.snapshot_date,
                "total_revenue":
                    snapshot.total_revenue,
                "total_cost":
                    snapshot.total_cost,
                "total_profit":
                    snapshot.total_profit,
                "total_orders":
                    snapshot.total_orders,
                "total_customers":
                    snapshot.total_customers,
                "average_order_value":
                    snapshot.average_order_value,
                "profit_margin_percentage":
                    snapshot.profit_margin_percentage,
            }
        )

    # ==========================================
    # SELECT RELEVANT DATA
    # ==========================================

    selected_data = select_relevant_data(
        intent=intent,
        store_data=store_data,
        product_data=product_data,
        customer_data=customer_data,
        historical_snapshots=historical_snapshots,
    )

    # ==========================================
    # ANSWER USING ONLY SELECTED DATA
    # ==========================================

    answer = answer_business_question(
        intent=intent,
        selected_data=selected_data,
    )

    # ==========================================
    # RETURN COMPLETE RESPONSE
    # ==========================================

    return {
        "question": question,
        "understanding": understanding,
        "selected_data": selected_data,
        "answer": answer,
    }


# ==========================================
# AI BUSINESS RECOMMENDATIONS
# ==========================================

@app.get("/ai/recommendations")
def ai_recommendations(
    db: Session = Depends(get_db)
):

    # ==========================================
    # GET CURRENT BUSINESS DATA
    # ==========================================

    store_data = store_metrics(db)
    product_data = product_analytics(db)
    customer_data = customer_analytics(db)

    # ==========================================
    # GET HISTORICAL SNAPSHOTS
    # ==========================================

    snapshots = (
        db.query(StoreSnapshotDB)
        .order_by(
            StoreSnapshotDB.snapshot_date.desc()
        )
        .all()
    )

    historical_snapshots = []

    for snapshot in snapshots:

        historical_snapshots.append(
            {
                "id": snapshot.id,
                "snapshot_date":
                    snapshot.snapshot_date,
                "total_revenue":
                    snapshot.total_revenue,
                "total_cost":
                    snapshot.total_cost,
                "total_profit":
                    snapshot.total_profit,
                "total_orders":
                    snapshot.total_orders,
                "total_customers":
                    snapshot.total_customers,
                "average_order_value":
                    snapshot.average_order_value,
                "profit_margin_percentage":
                    snapshot.profit_margin_percentage,
            }
        )

    # ==========================================
    # GENERATE RECOMMENDATIONS
    # ==========================================

    recommendations = generate_business_recommendations(
        store_data=store_data,
        product_data=product_data,
        customer_data=customer_data,
        historical_snapshots=historical_snapshots,
    )

    # ==========================================
    # RETURN RECOMMENDATIONS
    # ==========================================

    return {
        "recommendations": recommendations
    }
# ==========================================
# SHOPIFY AI ANALYTICS
# ==========================================

@app.get("/shopify/analytics")
def shopify_analytics(
    db: Session = Depends(get_db)
):

    data = get_shopify_ai_data(db)

    return data
# ==========================================
# SHOPIFY AI BUSINESS QUESTION
# ==========================================

@app.get("/shopify/ai/ask")
def shopify_ai_ask(
    question: str,
    db: Session = Depends(get_db)
):

    # ==========================================
    # UNDERSTAND THE QUESTION
    # ==========================================

    understanding = understand_question(
        question
    )

    intent = understanding.get(
        "intent",
        "unknown"
    )

    # ==========================================
    # GET SHOPIFY AI DATA
    # ==========================================

    shopify_ai_data = get_shopify_ai_data(
        db
    )

    store_data = shopify_ai_data[
        "store_data"
    ]

    product_data = shopify_ai_data[
        "product_data"
    ]

    customer_data = shopify_ai_data[
        "customer_data"
    ]

    historical_snapshots = shopify_ai_data[
        "historical_snapshots"
    ]

    # ==========================================
    # SELECT RELEVANT DATA
    # ==========================================

    selected_data = select_relevant_data(
        intent=intent,
        store_data=store_data,
        product_data=product_data,
        customer_data=customer_data,
        historical_snapshots=
            historical_snapshots,
    )

    # ==========================================
    # ANSWER THE QUESTION
    # ==========================================

    answer = answer_business_question(
        intent=intent,
        selected_data=selected_data,
    )

    # ==========================================
    # RETURN RESPONSE
    # ==========================================

    return {
        "question": question,
        "source": "shopify",
        "understanding": understanding,
        "selected_data": selected_data,
        "answer": answer,
    }
@app.post("/shopify/sync")
def shopify_sync(db: Session = Depends(get_db)):
    products = sync_products(db)
    orders = sync_orders(db)
    customers = sync_customers(db)

    return {
        "status": "success",
        "message": "Shopify data synced successfully",
        "synced": {
            "products": len(products),
            "orders": len(orders),
            "customers": len(customers),
        },
    }