from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.security import get_current_user
from app.tenant_access import (
    ensure_business_permission,
    require_store_access,
)
from app.saas_models import StoreDB
from app.services.analytics_snapshots import get_store_snapshots


router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"],
)


@router.get("/overview/{store_id}")
def get_dashboard_overview(
    store_id: int,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    access = require_store_access(
        store_id=store_id,
        user=user,
        db=db,
    )

    ensure_business_permission(
        access=access,
        permission="view_business",
    )

    store = (
        db.query(StoreDB)
        .filter(
            StoreDB.id == store_id,
            StoreDB.is_active.is_(True),
        )
        .first()
    )

    if store is None:
        raise HTTPException(
            status_code=404,
            detail="Store not found",
        )

    snapshots = get_store_snapshots(
        db,
        store_id=store.id,
        limit=14,
    )

    latest_snapshot = snapshots[0] if snapshots else None

    return {
        "mode": "live",
        "status": (
            "ready"
            if latest_snapshot
            else "awaiting_first_sync"
        ),
        "store": {
            "id": store.id,
            "name": store.name,
            "platform": store.platform,
            "business_id": access["business_id"],
        },
        "latest_snapshot": latest_snapshot,
        "snapshot_history": list(reversed(snapshots)),
    }
