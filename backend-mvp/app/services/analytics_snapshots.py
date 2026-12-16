from __future__ import annotations

from datetime import datetime, time, timezone
from typing import Any

from sqlalchemy.orm import Session

from app.saas_models import AnalyticsSnapshotDB


def utc_day_start(now: datetime | None = None) -> datetime:
    current = now or datetime.now(timezone.utc)
    if current.tzinfo is not None:
        current = current.astimezone(timezone.utc).replace(tzinfo=None)
    return datetime.combine(current.date(), time.min)


def save_daily_snapshot(
    db: Session,
    store_id: int,
    analytics: dict[str, Any],
    *,
    snapshot_at: datetime | None = None,
) -> AnalyticsSnapshotDB:
    """Upsert one daily, store-scoped analytics snapshot.

    Unknown cost/profit metrics remain JSON null; they are never coerced to zero.
    """
    summary = analytics.get("store_summary") or {}
    snapshot_date = utc_day_start(snapshot_at)
    metrics = {
        "total_revenue": summary.get("total_revenue"),
        "total_cost": summary.get("total_cost"),
        "total_profit": summary.get("total_profit"),
        "total_orders": summary.get("total_orders"),
        "total_customers": summary.get("total_customers"),
        "average_order_value": summary.get("average_order_value"),
        "profit_margin_percentage": summary.get("profit_margin_percentage"),
    }
    data_quality = {
        "cost_data_complete": bool(summary.get("cost_data_complete", False)),
        "costed_line_items": int(summary.get("costed_line_items") or 0),
        "uncosted_line_items": int(summary.get("uncosted_line_items") or 0),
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
        .filter(AnalyticsSnapshotDB.store_id == store_id)
        .order_by(AnalyticsSnapshotDB.snapshot_date.desc())
        .limit(max(1, min(limit, 365)))
        .all()
    )
    return [
        {
            **(row.metrics or {}),
            "snapshot_date": row.snapshot_date.isoformat() if row.snapshot_date else None,
            "data_quality": row.data_quality or {},
        }
        for row in rows
    ]
