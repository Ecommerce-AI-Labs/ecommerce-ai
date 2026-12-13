
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import StoreSnapshotDB
from app.saas_models import StoreDB
from app.security import get_current_user
from app.services.forecasting import forecast_store_snapshots
from app.tenant_access import (
    ensure_business_permission,
    require_business_access,
)


router = APIRouter(
    prefix="/forecasting",
    tags=["Forecasting"],
)


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


@router.get("/business/{business_id}")
def forecast_business(
    business_id: int,
    periods: int = Query(default=6, ge=1, le=36),
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    access = require_business_access(
        business_id=business_id,
        user=user,
        db=db,
    )

    ensure_business_permission(
        access,
        "view_reports",
    )

    stores = (
        db.query(StoreDB)
        .filter(
            StoreDB.business_id == business_id,
            StoreDB.is_active.is_(True),
        )
        .order_by(StoreDB.id.asc())
        .all()
    )

    if not stores:
        return {
            "business_id": business_id,
            "status": "unavailable",
            "reason": "This business has no active stores.",
            "forecasts": {},
        }

    if len(stores) != 1:
        return {
            "business_id": business_id,
            "status": "unavailable",
            "reason": (
                "Forecasting currently requires exactly one "
                "active store per business."
            ),
            "active_store_count": len(stores),
            "forecasts": {},
        }

    store = stores[0]

    snapshots = (
        db.query(StoreSnapshotDB)
        .filter(
            StoreSnapshotDB.store_id == store.id
        )
        .order_by(
            StoreSnapshotDB.snapshot_date.asc()
        )
        .all()
    )

    result = forecast_store_snapshots(
        snapshots,
        periods=periods,
    )

    return {
        "business_id": business_id,
        "store_id": store.id,
        **result,
    }
