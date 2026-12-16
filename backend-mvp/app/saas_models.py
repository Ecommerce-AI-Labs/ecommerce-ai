from __future__ import annotations

from datetime import datetime

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Float,
    Index,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from app.database import Base


# ============================================================
# BUSINESSES
# ============================================================

class BusinessDB(Base):
    __tablename__ = "businesses"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    name = Column(
        String(180),
        nullable=False,
    )

    legal_name = Column(
        String(220),
        nullable=True,
    )

    currency = Column(
        String(3),
        nullable=False,
        default="USD",
    )

    timezone = Column(
        String(64),
        nullable=False,
        default="UTC",
    )

    created_by = Column(
        String(128),
        nullable=False,
        index=True,
    )

    created_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
    )

    is_active = Column(
        Boolean,
        nullable=False,
        default=True,
    )

    stores = relationship(
        "StoreDB",
        back_populates="business",
        cascade="all, delete-orphan",
    )

    memberships = relationship(
        "BusinessMembershipDB",
        back_populates="business",
        cascade="all, delete-orphan",
    )


# ============================================================
# BUSINESS MEMBERSHIPS
# ============================================================

class BusinessMembershipDB(Base):
    __tablename__ = "business_memberships"

    __table_args__ = (
        UniqueConstraint(
            "business_id",
            "user_id",
            name="uq_business_user",
        ),
    )

    id = Column(
        Integer,
        primary_key=True,
    )

    business_id = Column(
        Integer,
        ForeignKey("businesses.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    user_id = Column(
        String(128),
        nullable=False,
        index=True,
    )

    role = Column(
        String(32),
        nullable=False,
        default="owner",
    )

    invited_by = Column(
        String(128),
        nullable=True,
    )

    created_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
    )

    business = relationship(
        "BusinessDB",
        back_populates="memberships",
    )


# ============================================================
# STORES
# ============================================================

class StoreDB(Base):
    __tablename__ = "stores"

    __table_args__ = (
        UniqueConstraint(
            "platform",
            "external_store_id",
            name="uq_platform_external_store",
        ),
    )

    id = Column(
        Integer,
        primary_key=True,
    )

    business_id = Column(
        Integer,
        ForeignKey("businesses.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    name = Column(
        String(180),
        nullable=False,
    )

    platform = Column(
        String(32),
        nullable=False,
        default="shopify",
    )

    external_store_id = Column(
        String(180),
        nullable=True,
    )

    domain = Column(
        String(255),
        nullable=True,
    )

    created_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
    )

    is_active = Column(
        Boolean,
        nullable=False,
        default=True,
    )

    business = relationship(
        "BusinessDB",
        back_populates="stores",
    )


# ============================================================
# AGENCY CLIENT ACCESS
# ============================================================

class AgencyClientDB(Base):
    __tablename__ = "agency_clients"

    __table_args__ = (
        UniqueConstraint(
            "agency_user_id",
            "business_id",
            name="uq_agency_business",
        ),
    )

    id = Column(
        Integer,
        primary_key=True,
    )

    agency_user_id = Column(
        String(128),
        nullable=False,
        index=True,
    )

    business_id = Column(
        Integer,
        ForeignKey("businesses.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    access_level = Column(
        String(32),
        nullable=False,
        default="analyst",
    )

    approved_by = Column(
        String(128),
        nullable=True,
    )

    approved_at = Column(
        DateTime,
        nullable=True,
    )

    created_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
    )


# ============================================================
# INTEGRATION CONNECTIONS
# ============================================================

class IntegrationConnectionDB(Base):
    __tablename__ = "integration_connections"

    __table_args__ = (
        UniqueConstraint(
            "store_id",
            "provider",
            name="uq_store_provider",
        ),
    )

    id = Column(
        Integer,
        primary_key=True,
    )

    store_id = Column(
        Integer,
        ForeignKey("stores.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    provider = Column(
        String(40),
        nullable=False,
    )

    credentials_encrypted = Column(
        Text,
        nullable=True,
    )

    scopes = Column(
        JSON,
        nullable=False,
        default=list,
    )

    status = Column(
        String(24),
        nullable=False,
        default="pending",
    )

    last_synced_at = Column(
        DateTime,
        nullable=True,
    )

    last_error = Column(
        Text,
        nullable=True,
    )

    created_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
    )

    updated_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )


# ============================================================
# SUBSCRIPTIONS AND BILLING
# ============================================================

class SubscriptionDB(Base):
    __tablename__ = "subscriptions"

    id = Column(
        Integer,
        primary_key=True,
    )

    business_id = Column(
        Integer,
        ForeignKey("businesses.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )

    provider = Column(
        String(24),
        nullable=False,
        default="stripe",
    )

    provider_customer_id = Column(
        String(180),
        nullable=True,
        unique=True,
    )

    provider_subscription_id = Column(
        String(180),
        nullable=True,
        unique=True,
    )

    plan_key = Column(
        String(48),
        nullable=False,
        default="free",
    )

    status = Column(
        String(32),
        nullable=False,
        default="incomplete",
    )

    current_period_start = Column(
        DateTime,
        nullable=True,
    )

    current_period_end = Column(
        DateTime,
        nullable=True,
    )

    cancel_at_period_end = Column(
        Boolean,
        nullable=False,
        default=False,
    )

    created_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
    )

    updated_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )


# ============================================================
# NOTIFICATIONS
# ============================================================

class NotificationDB(Base):
    __tablename__ = "notifications"

    __table_args__ = (
        Index(
            "ix_notification_user_created",
            "user_id",
            "created_at",
        ),
    )

    id = Column(
        Integer,
        primary_key=True,
    )

    business_id = Column(
        Integer,
        ForeignKey("businesses.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    user_id = Column(
        String(128),
        nullable=False,
        index=True,
    )

    category = Column(
        String(48),
        nullable=False,
        default="system",
    )

    title = Column(
        String(180),
        nullable=False,
    )

    message = Column(
        Text,
        nullable=False,
    )

    severity = Column(
        String(16),
        nullable=False,
        default="info",
    )

    read_at = Column(
        DateTime,
        nullable=True,
    )

    created_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
    )

    metadata_json = Column(
        JSON,
        nullable=False,
        default=dict,
    )


# ============================================================
# REPORTS
# ============================================================

class ReportDB(Base):
    __tablename__ = "reports"

    id = Column(
        Integer,
        primary_key=True,
    )

    business_id = Column(
        Integer,
        ForeignKey("businesses.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    created_by = Column(
        String(128),
        nullable=False,
    )

    report_type = Column(
        String(48),
        nullable=False,
    )

    title = Column(
        String(180),
        nullable=False,
    )

    parameters = Column(
        JSON,
        nullable=False,
        default=dict,
    )

    result = Column(
        JSON,
        nullable=True,
    )

    status = Column(
        String(24),
        nullable=False,
        default="queued",
    )

    created_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
    )

    completed_at = Column(
        DateTime,
        nullable=True,
    )


# ============================================================
# AUDIT LOGS
# ============================================================

class AuditLogDB(Base):
    __tablename__ = "audit_logs"

    id = Column(
        Integer,
        primary_key=True,
    )

    business_id = Column(
        Integer,
        ForeignKey("businesses.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    actor_user_id = Column(
        String(128),
        nullable=False,
        index=True,
    )

    action = Column(
        String(100),
        nullable=False,
    )

    resource_type = Column(
        String(64),
        nullable=False,
    )

    resource_id = Column(
        String(128),
        nullable=True,
    )

    details = Column(
        JSON,
        nullable=False,
        default=dict,
    )

    created_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
    )

# ============================================================
# AI CONVERSATION MEMORY
# ============================================================

class AIConversationDB(Base):
    __tablename__ = "ai_conversations"

    __table_args__ = (
        Index("ix_ai_conversation_business_user_updated", "business_id", "user_id", "updated_at"),
    )

    id = Column(Integer, primary_key=True)
    business_id = Column(
        Integer,
        ForeignKey("businesses.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    user_id = Column(String(128), nullable=False, index=True)
    title = Column(String(200), nullable=False, default="New conversation")
    is_archived = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    messages = relationship(
        "AIMessageDB",
        back_populates="conversation",
        cascade="all, delete-orphan",
        order_by="AIMessageDB.created_at",
    )


class AIMessageDB(Base):
    __tablename__ = "ai_messages"

    __table_args__ = (
        Index("ix_ai_message_conversation_created", "conversation_id", "created_at"),
    )

    id = Column(Integer, primary_key=True)
    conversation_id = Column(
        Integer,
        ForeignKey("ai_conversations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    business_id = Column(
        Integer,
        ForeignKey("businesses.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    user_id = Column(String(128), nullable=False, index=True)
    role = Column(String(16), nullable=False)
    content = Column(Text, nullable=False)
    evidence = Column(JSON, nullable=False, default=dict)
    confidence = Column(Float, nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    conversation = relationship("AIConversationDB", back_populates="messages")


# ============================================================
# DAILY STORE ANALYTICS SNAPSHOTS
# ============================================================

class AnalyticsSnapshotDB(Base):
    __tablename__ = "analytics_snapshots"

    __table_args__ = (
        UniqueConstraint("store_id", "snapshot_date", name="uq_analytics_snapshot_store_day"),
    )

    id = Column(Integer, primary_key=True)
    store_id = Column(
        Integer,
        ForeignKey("stores.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    snapshot_date = Column(DateTime, nullable=False)
    metrics = Column(JSON, nullable=False, default=dict)
    data_quality = Column(JSON, nullable=False, default=dict)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
