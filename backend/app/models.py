from pydantic import BaseModel
from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    ForeignKey,
    DateTime,
    JSON,
)
from sqlalchemy.orm import relationship
from app.database import Base
from datetime import datetime

# =========================
# Pydantic API Models
# =========================

class Product(BaseModel):
    name: str
    price: float
    cost: float
    quantity: int


class StoreMetrics(BaseModel):
    total_revenue: float
    total_cost: float
    total_profit: float
    total_orders: int
    average_order_value: float


class Order(BaseModel):
    order_id: str
    customer_id: str
    product_name: str
    quantity: int
    price: float
    cost: float
    order_date: datetime | None = None


class Customer(BaseModel):
    customer_id: str
    name: str
    email: str


# =========================
# PostgreSQL Database Models
# =========================

class ProductDB(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    price = Column(Float, nullable=False)
    cost = Column(Float, nullable=False)
    quantity = Column(Integer, nullable=False)


class CustomerDB(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)

    customer_id = Column(
        String,
        unique=True,
        nullable=False
    )

    name = Column(
        String,
        nullable=False
    )

    email = Column(
        String,
        unique=True,
        nullable=False
    )

    orders = relationship(
        "OrderDB",
        back_populates="customer"
    )


class OrderDB(Base):
    __tablename__ = "orders"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    order_id = Column(
        String,
        unique=True,
        nullable=False
    )

    customer_id = Column(
        String,
        ForeignKey("customers.customer_id"),
        nullable=False
    )

    product_name = Column(
        String,
        nullable=False
    )

    quantity = Column(
        Integer,
        nullable=False
    )

    price = Column(
        Float,
        nullable=False
    )

    cost = Column(
        Float,
        nullable=False
    )

    order_date = Column(
        DateTime,
        nullable=False
    )

    customer = relationship(
        "CustomerDB",
        back_populates="orders"
    )


# =========================
# STORE SNAPSHOT MODEL
# =========================

class StoreSnapshotDB(Base):
    __tablename__ = "store_snapshots"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    snapshot_date = Column(
        DateTime,
        default=datetime.now,
        nullable=False
    )

    total_revenue = Column(
        Float,
        nullable=False
    )

    total_cost = Column(
        Float,
        nullable=False
    )

    total_profit = Column(
        Float,
        nullable=False
    )

    total_orders = Column(
        Integer,
        nullable=False
    )

    total_customers = Column(
        Integer,
        nullable=False
    )

    average_order_value = Column(
        Float,
        nullable=False
    )

    profit_margin_percentage = Column(
        Float,
        nullable=False
    )

    metric = Column(
        String,
        nullable=False
    )

    label = Column(
        String,
        nullable=False
    )

    magnitude = Column(
        Float,
        nullable=False
    )

    period = Column(
        DateTime,
        nullable=False
    )


# =========================
# SHOPIFY PRODUCT MODEL
# =========================

class ShopifyProduct(Base):
    __tablename__ = "shopify_products"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    shopify_id = Column(
        String,
        unique=True,
        nullable=False,
        index=True
    )

    title = Column(
        String,
        nullable=False
    )

    status = Column(
        String,
        nullable=True
    )

    total_inventory = Column(
        Integer,
        nullable=True
    )

    variants = Column(
        JSON,
        nullable=True
    )


# =========================
# SHOPIFY ORDER MODEL
# =========================

class ShopifyOrder(Base):
    __tablename__ = "shopify_orders"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    shopify_id = Column(
        String,
        unique=True,
        nullable=False,
        index=True
    )

    order_name = Column(
        String,
        nullable=False
    )

    created_at = Column(
        DateTime,
        nullable=False
    )

    total_price = Column(
        Float,
        nullable=False
    )

    currency = Column(
        String,
        nullable=False
    )

    customer_id = Column(
        String,
        nullable=True
    )

    customer_name = Column(
        String,
        nullable=True
    )

    customer_email = Column(
        String,
        nullable=True
    )

    line_items = Column(
        JSON,
        nullable=True
    )


# =========================
# SHOPIFY CUSTOMER MODEL
# =========================

class ShopifyCustomer(Base):
    __tablename__ = "shopify_customers"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    shopify_id = Column(
        String,
        unique=True,
        nullable=False,
        index=True
    )

    first_name = Column(
        String,
        nullable=True
    )

    last_name = Column(
        String,
        nullable=True
    )

    email = Column(
        String,
        nullable=True
    )

    number_of_orders = Column(
        Integer,
        nullable=False
    )

    amount_spent = Column(
        Float,
        nullable=False
    )

    currency = Column(
        String,
        nullable=True
    )


# =========================
# AI-SPECIFIC MODELS
# =========================

class InsightDB(Base):
    __tablename__ = "insights"

    id = Column(Integer, primary_key=True, index=True)
    question = Column(String, nullable=False)
    answer = Column(String, nullable=False)
    confidence_score = Column(Float, default=0.0)
    timestamp = Column(DateTime, default=datetime.now)


class RecommendationDB(Base):
    __tablename__ = "recommendations"

    id = Column(Integer, primary_key=True, index=True)
    action = Column(String, nullable=False)
    impact = Column(Float, nullable=False)
    priority = Column(Integer, nullable=False)
    timestamp = Column(DateTime, default=datetime.now)


class TrendAnalysisDB(Base):
    __tablename__ = "trend_analysis"

    id = Column(Integer, primary_key=True, index=True)
    metric = Column(String, nullable=False)
    label = Column(String, nullable=False)
    magnitude = Column(Float, nullable=False)
    period = Column(DateTime, nullable=False)
    snapshot_id = Column(Integer, ForeignKey("store_snapshots.id"))
    snapshot = relationship("StoreSnapshotDB")
