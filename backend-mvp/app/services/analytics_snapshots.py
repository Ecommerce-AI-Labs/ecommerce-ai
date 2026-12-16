
from __future__ import annotations

from datetime import datetime, time, timezone
from typing import Any
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from sqlalchemy.orm import Session

from app.saas_models import (
    AnalyticsSnapshotDB,
    StoreDB,
    BusinessDB,
)


def get_business_timezone(db: Session, store_id: int):
    store = (
        db.query(StoreDB)
        .filter(StoreDB.id == store_id)
        .first()
    )

    if store is None:
        raise ValueError("Store not found")

    business = (
        db.query(BusinessDB)
        .filter(BusinessDB.id == store.business_id)
        .first()
    )

    if business is None:
        raise ValueError("Business not found")

    timezone_name = getattr(business, "timezone", None) or "UTC"

    try:
        return ZoneInfo(timezone_name)
    except (ZoneInfoNotFoundError, ValueError):
        return timezone.utc


def business_day_start(
    db: Session,
    store_id: int,
    now: datetime | None = None,
) -> datetime:
    current = now or datetime.now(timezone.utc)

    if current.tzinfo is None:
        current = current.replace(tzinfo=timezone.utc)

    business_tz = get_business_timezone(db, store_id)
    local_now = current.astimezone(business_tz)

    return datetime.combine(
        local_now.date(),
        time.min,
    )


def save_daily_snapshot(
    db: Session,
    store_id: int,
    analytics: dict[str, Any],
    *,
    snapshot_at: datetime | None = None,
) -> AnalyticsSnapshotDB:
    """Create or update one daily store-scoped analytics snapshot."""

    if not isinstance(analytics, dict):
        raise ValueError("Analytics must be a dictionary")

    summary = analytics.get("store_summary") or {}

    if not isinstance(summary, dict):
        raise ValueError("Invalid store analytics summary")

    snapshot_date = business_day_start(
        db,
        store_id,
        snapshot_at,
    )

    # Preserve None for metrics that cannot be calculated reliably.
    metrics = {
        "total_revenue": summary.get("total_revenue"),
        "total_cost": summary.get("total_cost"),
        "total_profit": summary.get("total_profit"),
        "total_orders": summary.get("total_orders"),
        "total_customers": summary.get("total_customers"),
        "average_order_value": summary.get("average_order_value"),
        "profit_margin_percentage": summary.get(
            "profit_margin_percentage"
        ),
    }

    data_quality = {
        "cost_data_complete": bool(
            summary.get("cost_data_complete", False)
        ),
        "costed_line_items": int(
            summary.get("costed_line_items") or 0
        ),
        "uncosted_line_items": int(
            summary.get("uncosted_line_items") or 0
        ),
    }

    row = (
        db.query(AnalyticsSnapshotDB)
        .filter(
            AnalyticsSnapshotDB.store_id == store_id,
            AnalyticsSnapshotDB.snapshot_date == snapshot_date,
        )
        .first()
    )

    if row is None:
        row = AnalyticsSnapshotDB(
            store_id=store_id,
            snapshot_date=snapshot_date,
            metrics=metrics,
            data_quality=data_quality,
        )
        db.add(row)
    else:
        row.metrics = metrics
        row.data_quality = data_quality

    db.flush()

    return row


def get_store_snapshots(
    db: Session,
    store_id: int,
    *,
    limit: int = 90,
) -> list[dict[str, Any]]:
    rows = (
        db.query(AnalyticsSnapshotDB)
        .filter(
            AnalyticsSnapshotDB.store_id == store_id
        )
        .order_by(
            AnalyticsSnapshotDB.snapshot_date.desc()
        )
        .limit(max(1, min(limit, 365)))
        .all()
    )

    return [
        {
            **(row.metrics or {}),
            "snapshot_date": (
                row.snapshot_date.isoformat()
                if row.snapshot_date
                else None
            ),
            "data_quality": row.data_quality or {},
        }
        for row in rows
    ]
