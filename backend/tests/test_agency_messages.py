from datetime import datetime
from fastapi import FastAPI
from fastapi.testclient import TestClient
from app.routers import agency_messages
from app.security import get_current_user
from app.saas_models import AgencyClientDB, BusinessDB, BusinessMembershipDB
from app.feature_models import AgencyMessageDB

def make_client(db,user):
    app=FastAPI();app.include_router(agency_messages.router)
    def override_db():
        yield db
    app.dependency_overrides[agency_messages.get_db]=override_db
    app.dependency_overrides[get_current_user]=lambda:user
    return TestClient(app)
def setup(db):
    b=BusinessDB(name="Messages Client",created_by="client-owner",currency="USD",timezone="UTC",is_active=True);db.add(b);db.flush()
    db.add(AgencyClientDB(agency_user_id="agency-1",business_id=b.id,access_level="manager",approved_by="client-owner",approved_at=datetime.utcnow(),created_at=datetime.utcnow()))
    db.add(BusinessMembershipDB(business_id=b.id,user_id="client-owner",role="owner",created_at=datetime.utcnow()));db.commit();return b

def test_agency_and_client_can_exchange_messages_and_read_receipts(test_db):
    b=setup(test_db);agency=make_client(test_db,{"sub":"agency-1"});client=make_client(test_db,{"sub":"client-owner"})
    sent=agency.post(f"/agency/messages/{b.id}",json={"body":"Welcome aboard"});assert sent.status_code==201,sent.text
    assert client.get(f"/agency/messages/{b.id}").json()["messages"][0]["body"]=="Welcome aboard"
    assert test_db.query(AgencyMessageDB).first().read_at is not None
    reply=client.post(f"/agency/messages/{b.id}",json={"body":"Thank you"});assert reply.status_code==201,reply.text
    assert agency.get(f"/agency/messages/{b.id}/unread-count").json()["unread_count"]==1

def test_unapproved_business_and_unrelated_user_cannot_access_messages(test_db):
    b=setup(test_db); outsider=make_client(test_db,{"sub":"outsider"})
    assert outsider.get(f"/agency/messages/{b.id}").status_code in (403,404)
    test_db.query(AgencyClientDB).filter_by(business_id=b.id).delete();test_db.commit()
    assert make_client(test_db,{"sub":"agency-1"}).post(f"/agency/messages/{b.id}",json={"body":"No access"}).status_code in (403,404)

def test_empty_message_is_rejected(test_db):
    b=setup(test_db);c=make_client(test_db,{"sub":"agency-1"})
    assert c.post(f"/agency/messages/{b.id}",json={"body":"   "}).status_code==422


def test_client_must_select_agency_thread_when_multiple_agencies_are_approved(test_db):
    business = setup(test_db)
    now = datetime.utcnow()
    test_db.add(AgencyClientDB(
        agency_user_id="agency-2", business_id=business.id,
        access_level="analyst", approved_by="client-owner",
        approved_at=now, created_at=now,
    ))
    test_db.add(AgencyMessageDB(
        business_id=business.id, agency_owner_user_id="agency-2",
        sender_user_id="agency-2", body="Private second agency thread",
        created_at=now,
    ))
    test_db.commit()
    client = make_client(test_db, {"sub": "client-owner"})
    assert client.get(f"/agency/messages/{business.id}").status_code == 409
    selected = client.get(f"/agency/messages/{business.id}?agency_user_id=agency-2")
    assert selected.status_code == 200
    assert [m["body"] for m in selected.json()["messages"]] == ["Private second agency thread"]
    assert client.get(f"/agency/messages/{business.id}?agency_user_id=not-approved").status_code == 404
