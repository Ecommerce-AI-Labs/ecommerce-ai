from datetime import datetime

import pytest
from fastapi import HTTPException

from app.tenant_access import require_business_access
from app.saas_models import AgencyClientDB, BusinessDB
from app.feature_models import AgencyStaffDB, AgencyStaffAssignmentDB


def seed_delegated_staff(db):
    now = datetime.utcnow()
    business = BusinessDB(
        name="Delegated Access Client", created_by="client-owner",
        currency="USD", timezone="UTC", is_active=True,
    )
    db.add(business)
    db.flush()
    db.add(AgencyClientDB(
        agency_user_id="agency-owner", business_id=business.id,
        access_level="manager", approved_by="client-owner",
        approved_at=now, created_at=now,
    ))
    staff = AgencyStaffDB(
        agency_owner_user_id="agency-owner", staff_user_id="staff-user",
        email="staff@example.com", role="manager", status="active",
        invited_by="agency-owner", created_at=now, updated_at=now,
    )
    db.add(staff)
    db.flush()
    assignment = AgencyStaffAssignmentDB(
        staff_id=staff.id, business_id=business.id,
        access_level="analyst", created_by="agency-owner", created_at=now,
    )
    db.add(assignment)
    db.add(AgencyClientDB(
        agency_user_id="staff-user", business_id=business.id,
        access_level="manager", approved_by="agency-owner",
        approved_at=now, created_at=now,
    ))
    db.commit()
    return business, staff, assignment


def test_delegated_staff_access_uses_assignment_role_not_stale_grant_role(test_db):
    business, _, _ = seed_delegated_staff(test_db)
    access = require_business_access(business.id, {"sub": "staff-user"}, test_db)
    assert access["is_agency_access"] is True
    assert access["role"] == "analyst"


def test_delegated_staff_access_is_revoked_when_client_assignment_is_removed(test_db):
    business, _, assignment = seed_delegated_staff(test_db)
    test_db.delete(assignment)
    test_db.commit()
    with pytest.raises(HTTPException) as exc:
        require_business_access(business.id, {"sub": "staff-user"}, test_db)
    assert exc.value.status_code == 403


def test_delegated_staff_access_is_revoked_when_agency_loses_client_approval(test_db):
    business, _, _ = seed_delegated_staff(test_db)
    test_db.query(AgencyClientDB).filter_by(
        business_id=business.id, agency_user_id="agency-owner"
    ).delete()
    test_db.commit()
    with pytest.raises(HTTPException) as exc:
        require_business_access(business.id, {"sub": "staff-user"}, test_db)
    assert exc.value.status_code == 403


def test_suspended_staff_cannot_use_delegated_business_access(test_db):
    business, staff, _ = seed_delegated_staff(test_db)
    staff.status = "suspended"
    test_db.commit()
    with pytest.raises(HTTPException) as exc:
        require_business_access(business.id, {"sub": "staff-user"}, test_db)
    assert exc.value.status_code == 403
