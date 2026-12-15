from datetime import datetime, timedelta

from app.routers import agency_team
from app.feature_models import AgencyStaffDB, AgencyStaffInviteDB, AgencyStaffAssignmentDB
from app.saas_models import AgencyClientDB, BusinessDB


def test_invite_accept_requires_matching_email_and_creates_staff(make_client, test_db):
    owner = make_client(agency_team.router, user={"sub":"agency-owner","email":"owner@example.com"})
    created = owner.post("/agency/team/invites", json={"email":"staff@example.com","role":"analyst"})
    assert created.status_code == 201
    token = created.json()["invite_token"]
    assert token
    invite = test_db.query(AgencyStaffInviteDB).one()
    assert invite.token_hash != token
    wrong = make_client(agency_team.router, user={"sub":"staff-user","email":"wrong@example.com"})
    assert wrong.post("/agency/team/invites/accept", json={"token":token}).status_code == 403
    accepted = make_client(agency_team.router, user={"sub":"staff-user","email":"staff@example.com"})
    response = accepted.post("/agency/team/invites/accept", json={"token":token})
    assert response.status_code == 200
    assert response.json()["status"] == "accepted"
    assert test_db.query(AgencyStaffDB).filter_by(staff_user_id="staff-user").count() == 1


def test_assignment_requires_owner_approved_client_and_delegates_access(make_client, test_db):
    business = BusinessDB(name="Client Co", created_by="client-owner", currency="USD", timezone="UTC", is_active=True)
    test_db.add(business); test_db.flush()
    test_db.add(AgencyClientDB(agency_user_id="agency-owner", business_id=business.id, access_level="manager", approved_by="client-owner", approved_at=datetime.utcnow(), created_at=datetime.utcnow()))
    staff = AgencyStaffDB(agency_owner_user_id="agency-owner", staff_user_id="staff-user", email="staff@example.com", role="analyst", status="active", invited_by="agency-owner", created_at=datetime.utcnow(), updated_at=datetime.utcnow())
    test_db.add(staff); test_db.commit(); test_db.refresh(staff)
    client = make_client(agency_team.router, user={"sub":"agency-owner","email":"owner@example.com"})
    response = client.post(f"/agency/team/{staff.id}/assignments", json={"business_id":business.id,"access_level":"viewer"})
    assert response.status_code == 200
    assert test_db.query(AgencyStaffAssignmentDB).filter_by(staff_id=staff.id,business_id=business.id).count() == 1
    delegated = test_db.query(AgencyClientDB).filter_by(agency_user_id="staff-user",business_id=business.id).one()
    assert delegated.access_level == "viewer"


def test_assignment_rejected_without_client_approval(make_client, test_db):
    business = BusinessDB(name="Private Client", created_by="client-owner", currency="USD", timezone="UTC", is_active=True)
    test_db.add(business)
    staff = AgencyStaffDB(agency_owner_user_id="agency-owner", staff_user_id="staff-user", email="staff@example.com", role="analyst", status="active", invited_by="agency-owner", created_at=datetime.utcnow(), updated_at=datetime.utcnow())
    test_db.add(staff); test_db.commit(); test_db.refresh(staff)
    client = make_client(agency_team.router, user={"sub":"agency-owner","email":"owner@example.com"})
    response = client.post(f"/agency/team/{staff.id}/assignments", json={"business_id":business.id})
    assert response.status_code == 403


def test_suspending_staff_revokes_delegated_client_access(make_client, test_db):
    business = BusinessDB(name="Client Co", created_by="client-owner", currency="USD", timezone="UTC", is_active=True)
    test_db.add(business); test_db.flush()
    staff = AgencyStaffDB(agency_owner_user_id="agency-owner", staff_user_id="staff-user", email="staff@example.com", role="analyst", status="active", invited_by="agency-owner", created_at=datetime.utcnow(), updated_at=datetime.utcnow())
    test_db.add(staff); test_db.flush()
    test_db.add(AgencyStaffAssignmentDB(staff_id=staff.id,business_id=business.id,access_level="analyst",created_by="agency-owner",created_at=datetime.utcnow()))
    test_db.add(AgencyClientDB(agency_user_id="staff-user",business_id=business.id,access_level="analyst",approved_by="agency-owner",approved_at=datetime.utcnow(),created_at=datetime.utcnow()))
    test_db.commit()
    client = make_client(agency_team.router, user={"sub":"agency-owner","email":"owner@example.com"})
    response=client.patch(f"/agency/team/{staff.id}/status",json={"status":"suspended"})
    assert response.status_code==200
    assert test_db.query(AgencyClientDB).filter_by(agency_user_id="staff-user",business_id=business.id).count()==0
    assert test_db.query(AgencyStaffAssignmentDB).filter_by(staff_id=staff.id).count()==1


def test_active_staff_cannot_administer_a_separate_agency_workspace(make_client, test_db):
    test_db.add(AgencyStaffDB(agency_owner_user_id="real-owner", staff_user_id="staff-user", email="staff@example.com", role="manager", status="active", invited_by="real-owner", created_at=datetime.utcnow(), updated_at=datetime.utcnow()))
    test_db.commit()
    client = make_client(agency_team.router, user={"sub":"staff-user","email":"staff@example.com"})
    response = client.post("/agency/team/invites", json={"email":"other@example.com","role":"viewer"})
    assert response.status_code == 403


def test_staff_role_caps_client_access_and_preserves_independent_client_links(make_client, test_db):
    business = BusinessDB(name="Client Co", created_by="client-owner", currency="USD", timezone="UTC", is_active=True)
    test_db.add(business); test_db.flush()
    test_db.add(AgencyClientDB(agency_user_id="agency-owner", business_id=business.id, access_level="manager", approved_by="client-owner", approved_at=datetime.utcnow(), created_at=datetime.utcnow()))
    staff = AgencyStaffDB(agency_owner_user_id="agency-owner", staff_user_id="staff-user", email="staff@example.com", role="analyst", status="active", invited_by="agency-owner", created_at=datetime.utcnow(), updated_at=datetime.utcnow())
    test_db.add(staff)
    # This staff user's own client approval must not be overwritten or deleted by agency delegation.
    test_db.add(AgencyClientDB(agency_user_id="staff-user", business_id=business.id, access_level="viewer", approved_by="client-owner", approved_at=datetime.utcnow(), created_at=datetime.utcnow()))
    test_db.commit(); test_db.refresh(staff)
    client = make_client(agency_team.router, user={"sub":"agency-owner","email":"owner@example.com"})
    too_high = client.post(f"/agency/team/{staff.id}/assignments", json={"business_id":business.id,"access_level":"manager"})
    assert too_high.status_code == 403
    allowed = client.post(f"/agency/team/{staff.id}/assignments", json={"business_id":business.id,"access_level":"analyst"})
    assert allowed.status_code == 409
    direct = test_db.query(AgencyClientDB).filter_by(agency_user_id="staff-user",business_id=business.id).one()
    assert direct.approved_by == "client-owner" and direct.access_level == "viewer"


def test_role_downgrade_reduces_existing_client_permissions(make_client, test_db):
    business = BusinessDB(name="Client Co", created_by="client-owner", currency="USD", timezone="UTC", is_active=True)
    test_db.add(business); test_db.flush()
    staff = AgencyStaffDB(agency_owner_user_id="agency-owner", staff_user_id="staff-user", email="staff@example.com", role="manager", status="active", invited_by="agency-owner", created_at=datetime.utcnow(), updated_at=datetime.utcnow())
    test_db.add(staff); test_db.flush()
    test_db.add(AgencyStaffAssignmentDB(staff_id=staff.id,business_id=business.id,access_level="manager",created_by="agency-owner",created_at=datetime.utcnow()))
    test_db.add(AgencyClientDB(agency_user_id="staff-user",business_id=business.id,access_level="manager",approved_by="agency-owner",approved_at=datetime.utcnow(),created_at=datetime.utcnow()))
    test_db.commit(); test_db.refresh(staff)
    client=make_client(agency_team.router,user={"sub":"agency-owner","email":"owner@example.com"})
    response=client.patch(f"/agency/team/{staff.id}/role",json={"role":"viewer"})
    assert response.status_code==200
    assignment=test_db.query(AgencyStaffAssignmentDB).filter_by(staff_id=staff.id).one()
    delegated=test_db.query(AgencyClientDB).filter_by(agency_user_id="staff-user",business_id=business.id).one()
    assert assignment.access_level=="viewer" and delegated.access_level=="viewer"
