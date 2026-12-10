from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.security import get_current_user
from app.saas_models import BusinessMembershipDB, AgencyClientDB, StoreDB


def get_db_session():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def require_business_access(
    business_id: int,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db_session),
) -> dict:
    user_id = str(user["sub"])
    membership = (
        db.query(BusinessMembershipDB)
        .filter(
            BusinessMembershipDB.business_id == business_id,
            BusinessMembershipDB.user_id == user_id,
        )
        .first()
    )
    agency_access = (
        db.query(AgencyClientDB)
        .filter(
            AgencyClientDB.business_id == business_id,
            AgencyClientDB.agency_user_id == user_id,
            AgencyClientDB.approved_at.isnot(None),
        )
        .first()
    )
    if not membership and not agency_access:
        raise HTTPException(status_code=403, detail="You do not have access to this business")
    return {
        "business_id": business_id,
        "user_id": user_id,
        "role": membership.role if membership else agency_access.access_level,
        "is_agency_access": bool(agency_access and not membership),
    }


def require_store_access(
    store_id: int,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db_session),
) -> dict:
    store = db.query(StoreDB).filter(StoreDB.id == store_id, StoreDB.is_active.is_(True)).first()
    if not store:
        raise HTTPException(status_code=404, detail="Store not found")
    access = require_business_access(store.business_id, user, db)
    return {**access, "store_id": store_id, "platform": store.platform}
