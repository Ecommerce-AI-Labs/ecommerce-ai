
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.security import get_current_user
from app.saas_models import (
    BusinessDB,
    BusinessMembershipDB,
    StoreDB,
    AgencyClientDB,
    AuditLogDB,
)

router = APIRouter(prefix="/businesses", tags=["Businesses"])

BUSINESS_ROLES = {"owner", "admin", "manager", "viewer"}
STORE_MANAGEMENT_ROLES = {"owner", "admin", "manager"}
MEMBER_MANAGEMENT_ROLES = {"owner", "admin"}


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


# -------------------------------------------------------------------
# REQUEST MODELS
# -------------------------------------------------------------------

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
    access_level: str = Field(
        default="analyst",
        pattern="^(viewer|analyst|manager)$",
    )


class MemberCreate(BaseModel):
    user_id: str = Field(min_length=3, max_length=128)
    role: str = Field(default="viewer", pattern="^(admin|manager|viewer)$")


class MemberRoleUpdate(BaseModel):
    role: str = Field(pattern="^(admin|manager|viewer)$")


# -------------------------------------------------------------------
# SHARED HELPERS
# -------------------------------------------------------------------

def _membership(db: Session, business_id: int, user_id: str):
    return (
        db.query(BusinessMembershipDB)
        .filter_by(business_id=business_id, user_id=user_id)
        .first()
    )


def _get_active_business(db: Session, business_id: int):
    business = (
        db.query(BusinessDB)
        .filter_by(id=business_id, is_active=True)
        .first()
    )

    if not business:
        raise HTTPException(status_code=404, detail="Business not found")

    return business


def _require_member(db: Session, business_id: int, user_id: str):
    _get_active_business(db, business_id)

    membership = _membership(db, business_id, user_id)

    if not membership:
        raise HTTPException(
            status_code=403,
            detail="Business access denied",
        )

    return membership


def _require_role(membership, allowed_roles: set[str]):
    if membership.role not in allowed_roles:
        raise HTTPException(
            status_code=403,
            detail="You do not have permission to perform this action",
        )


def _write_audit_log(
    db: Session,
    business_id: int,
    actor_user_id: str,
    action: str,
    resource_type: str,
    resource_id: str | None = None,
    details: dict | None = None,
):
    db.add(
        AuditLogDB(
            business_id=business_id,
            actor_user_id=actor_user_id,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            details=details or {},
            created_at=utc_now(),
        )
    )


def _handle_database_error(db: Session):
    db.rollback()
    raise HTTPException(
        status_code=409,
        detail="The operation could not be completed because of a database conflict",
    )


# -------------------------------------------------------------------
# BUSINESS CREATION AND LISTING
# -------------------------------------------------------------------

@router.post("", status_code=201)
def create_business(
    payload: BusinessCreate,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    user_id = str(user["sub"])

    business = BusinessDB(
        name=payload.name,
        currency=payload.currency.upper(),
        timezone=payload.timezone,
        created_by=user_id,
    )

    try:
        db.add(business)
        db.flush()

        membership = BusinessMembershipDB(
            business_id=business.id,
            user_id=user_id,
            role="owner",
        )

        db.add(membership)

        _write_audit_log(
            db=db,
            business_id=business.id,
            actor_user_id=user_id,
            action="business.created",
            resource_type="business",
            resource_id=str(business.id),
            details={"name": business.name},
        )

        db.commit()
        db.refresh(business)

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not create business",
        )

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

    memberships = (
        db.query(BusinessMembershipDB)
        .filter_by(user_id=user_id)
        .all()
    )

    results = []

    for item in memberships:
        business = (
            db.query(BusinessDB)
            .filter_by(id=item.business_id, is_active=True)
            .first()
        )

        if business:
            results.append({
                "id": business.id,
                "name": business.name,
                "currency": business.currency,
                "timezone": business.timezone,
                "role": item.role,
            })

    agency_links = (
        db.query(AgencyClientDB)
        .filter(
            AgencyClientDB.agency_user_id == user_id,
            AgencyClientDB.approved_at.isnot(None),
        )
        .all()
    )

    existing_ids = {item["id"] for item in results}

    for item in agency_links:
        business = (
            db.query(BusinessDB)
            .filter_by(id=item.business_id, is_active=True)
            .first()
        )

        if business and business.id not in existing_ids:
            results.append({
                "id": business.id,
                "name": business.name,
                "currency": business.currency,
                "timezone": business.timezone,
                "role": item.access_level,
                "agency_access": True,
            })

    return {"businesses": results}


# -------------------------------------------------------------------
# BUSINESS MEMBERSHIP MANAGEMENT
# -------------------------------------------------------------------

@router.get("/{business_id}/members")
def list_business_members(
    business_id: int,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    membership = _require_member(
        db,
        business_id,
        str(user["sub"]),
    )

    members = (
        db.query(BusinessMembershipDB)
        .filter_by(business_id=business_id)
        .order_by(BusinessMembershipDB.created_at.asc())
        .all()
    )

    return {
        "business_id": business_id,
        "your_role": membership.role,
        "members": [
            {
                "user_id": member.user_id,
                "role": member.role,
                "joined_at": member.created_at,
            }
            for member in members
        ],
    }


@router.post("/{business_id}/members", status_code=201)
def add_business_member(
    business_id: int,
    payload: MemberCreate,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    actor_id = str(user["sub"])

    actor_membership = _require_member(
        db,
        business_id,
        actor_id,
    )

    _require_role(actor_membership, MEMBER_MANAGEMENT_ROLES)

    if payload.user_id == actor_id:
        raise HTTPException(
            status_code=400,
            detail="You are already a member of this business",
        )

    if _membership(db, business_id, payload.user_id):
        raise HTTPException(
            status_code=409,
            detail="This user is already a member",
        )

    if payload.role == "admin" and actor_membership.role != "owner":
        raise HTTPException(
            status_code=403,
            detail="Only the owner can appoint an administrator",
        )

    member = BusinessMembershipDB(
        business_id=business_id,
        user_id=payload.user_id,
        role=payload.role,
        invited_by=actor_id,
    )

    try:
        db.add(member)

        _write_audit_log(
            db=db,
            business_id=business_id,
            actor_user_id=actor_id,
            action="member.added",
            resource_type="membership",
            resource_id=payload.user_id,
            details={"role": payload.role},
        )

        db.commit()
        db.refresh(member)

    except IntegrityError:
        _handle_database_error(db)
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not add business member",
        )

    return {
        "status": "added",
        "business_id": business_id,
        "user_id": member.user_id,
        "role": member.role,
    }


@router.patch("/{business_id}/members/{member_user_id}")
def update_business_member_role(
    business_id: int,
    member_user_id: str,
    payload: MemberRoleUpdate,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    actor_id = str(user["sub"])

    actor_membership = _require_member(
        db,
        business_id,
        actor_id,
    )

    _require_role(actor_membership, MEMBER_MANAGEMENT_ROLES)

    target_membership = _membership(
        db,
        business_id,
        member_user_id,
    )

    if not target_membership:
        raise HTTPException(
            status_code=404,
            detail="Business member not found",
        )

    if target_membership.role == "owner":
        raise HTTPException(
            status_code=403,
            detail="The business owner's role cannot be changed here",
        )

    if payload.role == "admin" and actor_membership.role != "owner":
        raise HTTPException(
            status_code=403,
            detail="Only the owner can appoint an administrator",
        )

    old_role = target_membership.role

    if old_role == payload.role:
        return {
            "status": "unchanged",
            "user_id": member_user_id,
            "role": old_role,
        }

    try:
        target_membership.role = payload.role

        _write_audit_log(
            db=db,
            business_id=business_id,
            actor_user_id=actor_id,
            action="member.role_updated",
            resource_type="membership",
            resource_id=member_user_id,
            details={
                "old_role": old_role,
                "new_role": payload.role,
            },
        )

        db.commit()

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not update member role",
        )

    return {
        "status": "updated",
        "user_id": member_user_id,
        "old_role": old_role,
        "new_role": payload.role,
    }


@router.delete("/{business_id}/members/{member_user_id}")
def remove_business_member(
    business_id: int,
    member_user_id: str,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    actor_id = str(user["sub"])

    actor_membership = _require_member(
        db,
        business_id,
        actor_id,
    )

    _require_role(actor_membership, MEMBER_MANAGEMENT_ROLES)

    target_membership = _membership(
        db,
        business_id,
        member_user_id,
    )

    if not target_membership:
        raise HTTPException(
            status_code=404,
            detail="Business member not found",
        )

    if target_membership.role == "owner":
        raise HTTPException(
            status_code=403,
            detail="The business owner cannot be removed",
        )

    try:
        _write_audit_log(
            db=db,
            business_id=business_id,
            actor_user_id=actor_id,
            action="member.removed",
            resource_type="membership",
            resource_id=member_user_id,
            details={"previous_role": target_membership.role},
        )

        db.delete(target_membership)
        db.commit()

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not remove business member",
        )

    return {
        "status": "removed",
        "business_id": business_id,
        "user_id": member_user_id,
    }


# -------------------------------------------------------------------
# STORE MANAGEMENT
# -------------------------------------------------------------------

@router.post("/{business_id}/stores", status_code=201)
def create_store(
    business_id: int,
    payload: StoreCreate,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    user_id = str(user["sub"])

    membership = _require_member(db, business_id, user_id)

    _require_role(membership, STORE_MANAGEMENT_ROLES)

    store = StoreDB(
        business_id=business_id,
        name=payload.name,
        platform=payload.platform.lower(),
        external_store_id=payload.external_store_id,
        domain=payload.domain,
    )

    try:
        db.add(store)
        db.flush()

        _write_audit_log(
            db=db,
            business_id=business_id,
            actor_user_id=user_id,
            action="store.created",
            resource_type="store",
            resource_id=str(store.id),
            details={"name": store.name, "platform": store.platform},
        )

        db.commit()
        db.refresh(store)

    except IntegrityError:
        _handle_database_error(db)
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not create store",
        )

    return {
        "id": store.id,
        "business_id": business_id,
        "name": store.name,
        "platform": store.platform,
        "domain": store.domain,
    }


@router.get("/{business_id}/stores")
def list_stores(
    business_id: int,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    user_id = str(user["sub"])

    membership = _membership(db, business_id, user_id)

    agency = (
        db.query(AgencyClientDB)
        .filter_by(
            business_id=business_id,
            agency_user_id=user_id,
        )
        .filter(AgencyClientDB.approved_at.isnot(None))
        .first()
    )

    if not membership and not agency:
        raise HTTPException(
            status_code=403,
            detail="Business access denied",
        )

    _get_active_business(db, business_id)

    stores = (
        db.query(StoreDB)
        .filter_by(business_id=business_id, is_active=True)
        .all()
    )

    return {
        "stores": [
            {
                "id": store.id,
                "name": store.name,
                "platform": store.platform,
                "domain": store.domain,
            }
            for store in stores
        ]
    }


# -------------------------------------------------------------------
# AGENCY ACCESS
# -------------------------------------------------------------------

@router.post("/{business_id}/agency-access", status_code=201)
def approve_agency_access(
    business_id: int,
    payload: AgencyAccessRequest,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    actor_id = str(user["sub"])

    membership = _require_member(db, business_id, actor_id)

    if membership.role not in {"owner", "admin"}:
        raise HTTPException(
            status_code=403,
            detail="Only the owner or an admin can approve agency access",
        )

    if payload.agency_user_id == actor_id:
        raise HTTPException(
            status_code=400,
            detail="A business member cannot approve agency access for themselves",
        )

    existing = (
        db.query(AgencyClientDB)
        .filter_by(
            business_id=business_id,
            agency_user_id=payload.agency_user_id,
        )
        .first()
    )

    try:
        if existing:
            existing.access_level = payload.access_level
            existing.approved_by = actor_id
            existing.approved_at = utc_now()
        else:
            existing = AgencyClientDB(
                business_id=business_id,
                agency_user_id=payload.agency_user_id,
                access_level=payload.access_level,
                approved_by=actor_id,
                approved_at=utc_now(),
            )
            db.add(existing)

        _write_audit_log(
            db=db,
            business_id=business_id,
            actor_user_id=actor_id,
            action="agency.access_approved",
            resource_type="agency_access",
            resource_id=payload.agency_user_id,
            details={"access_level": payload.access_level},
        )

        db.commit()

    except IntegrityError:
        _handle_database_error(db)
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not approve agency access",
        )

    return {
        "status": "approved",
        "business_id": business_id,
        "agency_user_id": payload.agency_user_id,
        "access_level": payload.access_level,
    }
