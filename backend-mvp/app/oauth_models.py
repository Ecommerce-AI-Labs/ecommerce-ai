
from __future__ import annotations

from datetime import datetime

from sqlalchemy import (
    Column,
    DateTime,
    ForeignKey,
    String,
)

from app.database import Base


class OAuthStateDB(Base):
    __tablename__ = "oauth_states"

    state = Column(
        String(128),
        primary_key=True,
    )

    provider = Column(
        String(40),
        nullable=False,
        index=True,
    )

    store_id = Column(
        ForeignKey("stores.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    business_id = Column(
        ForeignKey("businesses.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    user_id = Column(
        String(128),
        nullable=False,
        index=True,
    )

    client_id = Column(
        String(255),
        nullable=False,
    )

    redirect_uri = Column(
        String(1000),
        nullable=False,
    )

    expires_at = Column(
        DateTime,
        nullable=False,
        index=True,
    )

    created_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
    )
