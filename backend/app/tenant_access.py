
from __future__ import annotations

from typing import Any

from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.security import get_current_user
from app.saas_models import (
    AgencyClientDB,
    BusinessDB,
    BusinessMembershipDB,
    StoreDB,
)
from app.feature_models import AgencyStaffDB, AgencyStaffAssignmentDB


# ============================================================
# ROLES
# ============================================================

BUSINESS_ROLES = {
    "owner",
    "admin",
    "manager",
    "viewer",
}

AGENCY_ACCESS_LEVELS = {
    "viewer",
    "analyst",
    "manager",
}


# ============================================================
# BUSINESS PERMISSIONS
# ============================================================

ROLE_PERMISSIONS = {
    "owner": {
        "view_business",
        "manage_business",
        "manage_members",
        "manage_admins",
        "manage_stores",
        "manage_integrations",
        "view_reports",
        "manage_billing",
        "manage_agency_access",
        "manage_alerts",
        "manage_schedules",
        "manage_webhooks",
        "manage_marketing_budgets",
    },
    "admin": {
        "view_business",
        "manage_business",
        "manage_members",
        "manage_stores",
        "manage_integrations",
        "view_reports",
        "manage_agency_access",
        "manage_alerts",
        "manage_schedules",
        "manage_webhooks",
        "manage_marketing_budgets",
    },
    "manager": {
        "view_business",
        "manage_stores",
        "manage_integrations",
        "view_reports",
        "manage_alerts",
        "manage_schedules",
        "manage_marketing_budgets",
    },
    "viewer": {
        "view_business",
        "view_reports",
    },
}


# ============================================================
# AGENCY PERMISSIONS
# ============================================================

AGENCY_PERMISSIONS = {
    "manager": {
        "view_business",
        "view_reports",
        "manage_stores",
    },
    "analyst": {
        "view_business",
        "view_reports",
    },
    "viewer": {
        "view_business",
    },
}


# ============================================================
# DATABASE DEPENDENCY
# ============================================================

def get_db_session():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


# ============================================================
# BUSINESS LOOKUP
# ============================================================

def _get_active_business(
    db: Session,
    business_id: int,
) -> BusinessDB:

    business = (
        db.query(BusinessDB)
        .filter(
            BusinessDB.id == business_id,
            BusinessDB.is_active.is_(True),
        )
        .first()
    )

    if business is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Business not found or inactive",
        )

    return business


# ============================================================
# MEMBERSHIP LOOKUP
# ============================================================

def _get_business_membership(
    db: Session,
    business_id: int,
    user_id: str,
) -> BusinessMembershipDB | None:

    return (
        db.query(BusinessMembershipDB)
        .filter(
            BusinessMembershipDB.business_id == business_id,
            BusinessMembershipDB.user_id == user_id,
        )
        .first()
    )


# ============================================================
# AGENCY ACCESS LOOKUP
# ============================================================

def _get_approved_agency_access(
    db: Session,
    business_id: int,
    user_id: str,
) -> AgencyClientDB | None:

    return (
        db.query(AgencyClientDB)
        .filter(
            AgencyClientDB.business_id == business_id,
            AgencyClientDB.agency_user_id == user_id,
            AgencyClientDB.approved_at.isnot(None),
        )
        .first()
    )


# ============================================================
# BUSINESS ACCESS
# ============================================================

def require_business_access(
    business_id: int,
    user: dict[str, Any] = Depends(get_current_user),
    db: Session = Depends(get_db_session),
) -> dict[str, Any]:

    user_id = str(user.get("sub") or "").strip()

    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authenticated user ID is missing",
        )

    _get_active_business(
        db=db,
        business_id=business_id,
    )

    membership = _get_business_membership(
        db=db,
        business_id=business_id,
        user_id=user_id,
    )

    # Direct business membership takes precedence.
    if membership is not None:

        if membership.role not in BUSINESS_ROLES:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Invalid business membership role",
            )

        return {
            "business_id": business_id,
            "user_id": user_id,
            "role": membership.role,
            "is_agency_access": False,
            "membership_id": membership.id,
        }

    agency = _get_approved_agency_access(
        db=db,
        business_id=business_id,
        user_id=user_id,
    )

    if agency is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have access to this business",
        )

    if agency.access_level not in AGENCY_ACCESS_LEVELS:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid agency access level",
        )

    # Staff access is delegated by an agency owner. A delegated row must never
    # outlive the owner's approved client relationship, staff membership, or
    # explicit client assignment. The delegated row alone is not sufficient.
    staff = (
        db.query(AgencyStaffDB)
        .filter(
            AgencyStaffDB.staff_user_id == user_id,
            AgencyStaffDB.agency_owner_user_id == agency.approved_by,
        )
        .first()
    )
    if staff is not None:
        if staff.status != "active":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Agency staff access is inactive",
            )
        assignment = (
            db.query(AgencyStaffAssignmentDB)
            .filter(
                AgencyStaffAssignmentDB.staff_id == staff.id,
                AgencyStaffAssignmentDB.business_id == business_id,
            )
            .first()
        )
        principal_access = _get_approved_agency_access(
            db=db,
            business_id=business_id,
            user_id=staff.agency_owner_user_id,
        )
        if assignment is None or principal_access is None:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Agency staff is not assigned to this approved client",
            )
        if assignment.access_level not in AGENCY_ACCESS_LEVELS:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Invalid delegated agency access level",
            )
        effective_role = assignment.access_level
    else:
        effective_role = agency.access_level

    return {
        "business_id": business_id,
        "user_id": user_id,
        "role": effective_role,
        "is_agency_access": True,
        "membership_id": None,
    }


# ============================================================
# PERMISSION CHECK
# ============================================================

def ensure_business_permission(
    access: dict[str, Any],
    permission: str,
) -> dict[str, Any]:

    if not isinstance(access, dict):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Business access could not be verified",
        )

    role = access.get("role")

    if access.get("is_agency_access"):
        permissions = AGENCY_PERMISSIONS.get(role, set())
    else:
        permissions = ROLE_PERMISSIONS.get(role, set())

    if permission not in permissions:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to perform this action",
        )

    return access


# ============================================================
# BUSINESS PERMISSION DEPENDENCY FACTORY
# ============================================================

def require_business_permission(permission: str):
    """
    Create a FastAPI dependency that verifies both business access
    and the requested permission.
    """

    def dependency(
        business_id: int,
        access: dict[str, Any] = Depends(require_business_access),
    ) -> dict[str, Any]:

        if access.get("business_id") != business_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Business access mismatch",
            )

        return ensure_business_permission(
            access=access,
            permission=permission,
        )

    return dependency


# ============================================================
# STORE ACCESS
# ============================================================

def require_store_access(
    store_id: int,
    user: dict[str, Any] = Depends(get_current_user),
    db: Session = Depends(get_db_session),
) -> dict[str, Any]:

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
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Store not found",
        )

    # Store access must always be backed by access to its business.
    access = require_business_access(
        business_id=store.business_id,
        user=user,
        db=db,
    )

    return {
        **access,
        "store_id": store.id,
        "platform": store.platform,
        "business_id": store.business_id,
    }
