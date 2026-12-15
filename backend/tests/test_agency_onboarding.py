from datetime import datetime

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.feature_models import AgencyAccessRequestDB
from app.routers import agency_onboarding
from app.saas_models import AgencyClientDB, BusinessDB, BusinessMembershipDB
from app.security import get_current_user


def _client(db, user):
    app = FastAPI()
    app.include_router(agency_onboarding.router)
    def override_db():
        yield db
    app.dependency_overrides[agency_onboarding.get_db] = override_db
    app.dependency_overrides[get_current_user] = lambda: user
    return TestClient(app)


def _business(db):
    business = BusinessDB(name="Onboarding Client", created_by="owner-1", currency="USD", timezone="UTC", is_active=True)
    db.add(business)
    db.flush()
    db.add(BusinessMembershipDB(business_id=business.id, user_id="owner-1", role="owner", created_at=datetime.utcnow()))
    db.commit()
    return business


def test_agency_request_requires_active_business_and_creates_pending_request(test_db):
    business = _business(test_db)
    with _client(test_db, {"sub": "agency-1"}) as client:
        response = client.post("/agency/clients/requests", json={"business_id": business.id, "access_level": "analyst", "message": "Please connect our agency."})
        assert response.status_code == 201
        assert response.json()["status"] == "pending"
        assert client.post("/agency/clients/requests", json={"business_id": business.id}).status_code == 409
        assert client.get("/agency/clients/requests").json()["requests"][0]["business_name"] == "Onboarding Client"


def test_only_client_owner_or_admin_can_review_and_approval_grants_scoped_access(test_db):
    business = _business(test_db)
    request = AgencyAccessRequestDB(agency_user_id="agency-1", business_id=business.id, requested_access_level="manager", status="pending", created_at=datetime.utcnow())
    test_db.add(request)
    test_db.commit()
    with _client(test_db, {"sub": "random-user"}) as client:
        assert client.get(f"/businesses/{business.id}/agency-access-requests").status_code == 403
    with _client(test_db, {"sub": "owner-1"}) as client:
        listed = client.get(f"/businesses/{business.id}/agency-access-requests")
        assert listed.status_code == 200 and len(listed.json()["requests"]) == 1
        response = client.post(f"/businesses/{business.id}/agency-access-requests/{request.id}/decision", json={"decision": "approved"})
        assert response.status_code == 200
        link = test_db.query(AgencyClientDB).filter_by(business_id=business.id, agency_user_id="agency-1").first()
        assert link is not None and link.approved_at is not None and link.access_level == "manager"
        assert client.post(f"/businesses/{business.id}/agency-access-requests/{request.id}/decision", json={"decision": "approved"}).status_code == 409


def test_client_can_reject_and_agency_can_cancel_only_pending_requests(test_db):
    business = _business(test_db)
    with _client(test_db, {"sub": "agency-1"}) as agency:
        created = agency.post("/agency/clients/requests", json={"business_id": business.id}).json()
        request_id = created["id"]
    with _client(test_db, {"sub": "owner-1"}) as owner:
        assert owner.post(f"/businesses/{business.id}/agency-access-requests/{request_id}/decision", json={"decision": "rejected"}).status_code == 200
    with _client(test_db, {"sub": "agency-1"}) as agency:
        assert agency.delete(f"/agency/clients/requests/{request_id}").status_code == 409
        second = agency.post("/agency/clients/requests", json={"business_id": business.id}).json()
        assert agency.delete(f"/agency/clients/requests/{second['id']}").status_code == 200


def test_invalid_access_level_and_decision_are_rejected(test_db):
    business = _business(test_db)
    with _client(test_db, {"sub": "agency-1"}) as agency:
        assert agency.post("/agency/clients/requests", json={"business_id": business.id, "access_level": "owner"}).status_code == 422
    with _client(test_db, {"sub": "owner-1"}) as owner:
        assert owner.post(f"/businesses/{business.id}/agency-access-requests/1/decision", json={"decision": "maybe"}).status_code == 422
