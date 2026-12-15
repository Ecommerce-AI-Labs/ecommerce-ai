from datetime import date, datetime
from fastapi import FastAPI
from fastapi.testclient import TestClient
from app.routers import client_portal
from app.security import get_current_user
from app.saas_models import AgencyClientDB, BusinessDB, BusinessMembershipDB, ReportDB
from app.feature_models import AgencyClientTaskDB, AgencyClientNoteDB, AgencyProjectDB, AgencyProjectMilestoneDB, AgencyMessageDB


def make_client(db, user_id="client-owner"):
    app = FastAPI()
    app.include_router(client_portal.router)
    def override_db():
        yield db
    app.dependency_overrides[client_portal.get_db] = override_db
    app.dependency_overrides[get_current_user] = lambda: {"sub": user_id}
    return TestClient(app)


def seed_workspace(db):
    now = datetime.utcnow()
    business = BusinessDB(name="Client Portal Store", created_by="client-owner", currency="USD", timezone="UTC", is_active=True)
    db.add(business); db.flush()
    db.add(BusinessMembershipDB(business_id=business.id, user_id="client-owner", role="owner", created_at=now))
    db.add(AgencyClientDB(agency_user_id="agency-1", business_id=business.id, access_level="manager", approved_by="client-owner", approved_at=now, created_at=now))
    project = AgencyProjectDB(agency_owner_user_id="agency-1", business_id=business.id, name="Store redesign", description="Shared project", status="active", created_by="agency-1", created_at=now, updated_at=now)
    db.add(project); db.flush()
    db.add(AgencyProjectMilestoneDB(project_id=project.id, title="Discovery", due_date=date.today(), status="pending", created_at=now))
    db.add(AgencyClientTaskDB(agency_owner_user_id="agency-1", business_id=business.id, title="Approve homepage", description="Review draft", status="todo", priority="high", due_date=date.today(), created_by="agency-1", created_at=now, updated_at=now))
    db.add(AgencyClientNoteDB(agency_owner_user_id="agency-1", business_id=business.id, body="PRIVATE INTERNAL NOTE", created_by="agency-1", created_at=now))
    db.add(AgencyMessageDB(business_id=business.id, agency_owner_user_id="agency-1", sender_user_id="agency-1", body="Welcome to the project", created_at=now))
    db.add(ReportDB(business_id=business.id, created_by="agency-1", report_type="business_summary", title="Monthly summary", parameters={}, status="completed", created_at=now, completed_at=now))
    db.commit()
    return business


def test_client_portal_returns_only_shared_client_workspace_data(test_db):
    business = seed_workspace(test_db)
    response = make_client(test_db).get("/client-portal")
    assert response.status_code == 200, response.text
    data = response.json()
    assert data["summary"] == {"projects": 1, "open_tasks": 1, "overdue_tasks": 0, "unread_messages": 1}
    client = data["clients"][0]
    assert client["business_id"] == business.id
    assert client["projects"][0]["milestones"][0]["title"] == "Discovery"
    assert client["tasks"][0]["title"] == "Approve homepage"
    assert client["reports"][0]["title"] == "Monthly summary"
    assert client["recent_messages"][0]["body"] == "Welcome to the project"
    assert "PRIVATE INTERNAL NOTE" not in response.text


def test_client_portal_does_not_expose_business_without_membership(test_db):
    seed_workspace(test_db)
    response = make_client(test_db, "unrelated-user").get("/client-portal")
    assert response.status_code == 200
    assert response.json()["clients"] == []


def test_client_portal_omits_agency_data_when_no_approved_agency_link(test_db):
    business = BusinessDB(name="No Agency", created_by="client-owner", currency="USD", timezone="UTC", is_active=True)
    test_db.add(business); test_db.flush()
    test_db.add(BusinessMembershipDB(business_id=business.id, user_id="client-owner", role="owner", created_at=datetime.utcnow()))
    test_db.commit()
    response = make_client(test_db).get("/client-portal")
    assert response.status_code == 200
    client = response.json()["clients"][0]
    assert client["agency_connected"] is False
    assert client["projects"] == [] and client["tasks"] == [] and client["reports"] == []


def test_client_portal_includes_each_approved_agency_workspace(test_db):
    business = seed_workspace(test_db)
    now = datetime.utcnow()
    test_db.add(AgencyClientDB(
        agency_user_id="agency-2", business_id=business.id,
        access_level="analyst", approved_by="client-owner",
        approved_at=now, created_at=now,
    ))
    test_db.add(AgencyProjectDB(
        agency_owner_user_id="agency-2", business_id=business.id,
        name="Second agency project", description="Separate workspace",
        status="active", created_by="agency-2", created_at=now, updated_at=now,
    ))
    test_db.add(AgencyMessageDB(
        business_id=business.id, agency_owner_user_id="agency-2",
        sender_user_id="agency-2", body="Second agency message", created_at=now,
    ))
    test_db.commit()
    response = make_client(test_db).get("/client-portal")
    assert response.status_code == 200, response.text
    client = response.json()["clients"][0]
    assert {p["agency_user_id"] for p in client["projects"]} == {"agency-1", "agency-2"}
    assert {m["agency_user_id"] for m in client["recent_messages"]} == {"agency-1", "agency-2"}


def test_client_portal_rejects_invalid_membership_role(test_db):
    business = BusinessDB(name="Invalid role", created_by="bad-user", currency="USD", timezone="UTC", is_active=True)
    test_db.add(business)
    test_db.flush()
    test_db.add(BusinessMembershipDB(business_id=business.id, user_id="bad-user", role="superuser", created_at=datetime.utcnow()))
    test_db.commit()
    response = make_client(test_db, "bad-user").get("/client-portal")
    assert response.status_code == 200
    assert response.json()["clients"] == []
