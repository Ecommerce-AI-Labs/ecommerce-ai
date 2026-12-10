from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.security import get_current_user
from app.models import StoreSnapshotDB
from app.saas_models import BusinessMembershipDB, AgencyClientDB
from app.services.forecasting import forecast_store_snapshots

router = APIRouter(prefix="/forecasting", tags=["Forecasting"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/business/{business_id}")
def forecast_business(business_id: int, periods: int = Query(6, ge=1, le=36),
                      user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    uid = str(user["sub"])
    member = db.query(BusinessMembershipDB).filter_by(business_id=business_id, user_id=uid).first()
    agency = db.query(AgencyClientDB).filter_by(
        business_id=business_id, agency_user_id=uid
    ).filter(AgencyClientDB.approved_at.isnot(None)).first()
    if not member and not agency:
        raise HTTPException(status_code=403, detail="Business access denied")
    # Snapshots are legacy global records. Until store-scoped snapshots are migrated,
    # do not present them as isolated business forecasts.
    return {"business_id": business_id, "available": False,
            "reason": "Business-scoped historical snapshots are required before a reliable forecast can be returned.",
            "periods_requested": periods}
