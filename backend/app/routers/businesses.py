from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.security import get_current_user
from app.saas_models import BusinessDB, BusinessMembershipDB, StoreDB, AgencyClientDB

router = APIRouter(prefix="/businesses", tags=["Businesses"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class BusinessCreate(BaseModel):
    name: str = Field(min_length=2, max_length=180)
    currency: str = Field(default="USD", min_length=3, max_length=3)
    timezone: str = Field(default="UTC", max_length=64)


class StoreCreate(BaseModel):
    name: str = Field(min_length=2, max_length=180)
    platform: str = Field(default="shopify", max_length=32)
    external_store_id: str | None = None
    domain: str | None = None


class AgencyAccessRequest(BaseModel):
    agency_user_id: str = Field(min_length=3, max_length=128)
    access_level: str = Field(default="analyst", pattern="^(viewer|analyst|manager)$")


def _membership(db: Session, business_id: int, user_id: str):
    return db.query(BusinessMembershipDB).filter_by(
        business_id=business_id, user_id=user_id
    ).first()


def _require_member(db: Session, business_id: int, user_id: str):
    membership = _membership(db, business_id, user_id)
    if not membership:
        raise HTTPException(status_code=403, detail="Business access denied")
    return membership


@router.post("", status_code=201)
def create_business(
    payload: BusinessCreate,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    business = BusinessDB(
        name=payload.name,
        currency=payload.currency.upper(),
        timezone=payload.timezone,
        created_by=str(user["sub"]),
    )
    db.add(business)
    db.flush()
    db.add(BusinessMembershipDB(
        business_id=business.id, user_id=str(user["sub"]), role="owner"
    ))
    db.commit()
    db.refresh(business)
    return {
        "id": business.id,
        "name": business.name,
        "currency": business.currency,
        "timezone": business.timezone,
        "role": "owner",
        "created_at": business.created_at,
    }


@router.get("")
def list_businesses(
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    user_id = str(user["sub"])
    memberships = db.query(BusinessMembershipDB).filter_by(user_id=user_id).all()
    results = []
    for item in memberships:
        business = db.query(BusinessDB).filter_by(id=item.business_id, is_active=True).first()
        if business:
            results.append({
                "id": business.id, "name": business.name,
                "currency": business.currency, "timezone": business.timezone,
                "role": item.role,
            })
    agency_links = db.query(AgencyClientDB).filter(
        AgencyClientDB.agency_user_id == user_id,
        AgencyClientDB.approved_at.isnot(None),
    ).all()
    for item in agency_links:
        business = db.query(BusinessDB).filter_by(id=item.business_id, is_active=True).first()
        if business and not any(x["id"] == business.id for x in results):
            results.append({
                "id": business.id, "name": business.name,
                "currency": business.currency, "timezone": business.timezone,
                "role": item.access_level, "agency_access": True,
            })
    return {"businesses": results}


@router.post("/{business_id}/stores", status_code=201)
def create_store(
    business_id: int,
    payload: StoreCreate,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    membership = _require_member(db, business_id, str(user["sub"]))
    if membership.role not in {"owner", "admin", "manager"}:
        raise HTTPException(status_code=403, detail="Only business administrators can add stores")
    store = StoreDB(
        business_id=business_id, name=payload.name,
        platform=payload.platform.lower(),
        external_store_id=payload.external_store_id, domain=payload.domain,
    )
    db.add(store)
    db.commit()
    db.refresh(store)
    return {"id": store.id, "business_id": business_id, "name": store.name,
            "platform": store.platform, "domain": store.domain}


@router.get("/{business_id}/stores")
def list_stores(
    business_id: int,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    membership = _membership(db, business_id, str(user["sub"]))
    agency = db.query(AgencyClientDB).filter_by(
        business_id=business_id, agency_user_id=str(user["sub"])
    ).filter(AgencyClientDB.approved_at.isnot(None)).first()
    if not membership and not agency:
        raise HTTPException(status_code=403, detail="Business access denied")
    stores = db.query(StoreDB).filter_by(business_id=business_id, is_active=True).all()
    return {"stores": [{"id": s.id, "name": s.name, "platform": s.platform, "domain": s.domain}
                       for s in stores]}


@router.post("/{business_id}/agency-access", status_code=201)
def approve_agency_access(
    business_id: int,
    payload: AgencyAccessRequest,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    membership = _require_member(db, business_id, str(user["sub"]))
    if membership.role not in {"owner", "admin"}:
        raise HTTPException(status_code=403, detail="Only the owner or an admin can approve agency access")
    existing = db.query(AgencyClientDB).filter_by(
        business_id=business_id, agency_user_id=payload.agency_user_id
    ).first()
    if existing:
        existing.access_level = payload.access_level
        existing.approved_by = str(user["sub"])
        existing.approved_at = __import__("datetime").datetime.utcnow()
    else:
        existing = AgencyClientDB(
            business_id=business_id,
            agency_user_id=payload.agency_user_id,
            access_level=payload.access_level,
            approved_by=str(user["sub"]),
            approved_at=__import__("datetime").datetime.utcnow(),
        )
        db.add(existing)
    db.commit()
    return {"status": "approved", "business_id": business_id,
            "agency_user_id": payload.agency_user_id, "access_level": payload.access_level}
