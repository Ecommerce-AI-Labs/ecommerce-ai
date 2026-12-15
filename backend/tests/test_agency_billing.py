from datetime import date, datetime
from fastapi import FastAPI
from fastapi.testclient import TestClient
from app.routers import agency_billing
from app.security import get_current_user
from app.saas_models import AgencyClientDB, BusinessDB, BusinessMembershipDB
from app.feature_models import AgencyInvoiceDB, AgencyInvoiceLineDB, AgencyRetainerDB


def make_client(db, user_id="agency-1"):
    app=FastAPI(); app.include_router(agency_billing.router)
    def override_db(): yield db
    app.dependency_overrides[agency_billing.get_db]=override_db
    app.dependency_overrides[get_current_user]=lambda:{"sub":user_id}
    return TestClient(app)


def seed(db):
    now=datetime.utcnow()
    b=BusinessDB(name="Invoice Client",created_by="client-owner",currency="USD",timezone="UTC",is_active=True)
    db.add(b);db.flush()
    db.add(AgencyClientDB(agency_user_id="agency-1",business_id=b.id,access_level="manager",approved_by="client-owner",approved_at=now,created_at=now))
    db.add(BusinessMembershipDB(business_id=b.id,user_id="client-owner",role="owner",created_at=now))
    db.commit();return b


def payload(bid,number="AG-100"):
    return {"business_id":bid,"invoice_number":number,"currency":"USD","issue_date":"2026-12-15","due_date":"2026-12-30","tax_rate":15,"notes":"Monthly retainer","lines":[{"description":"Agency services","quantity":10,"unit_price":100}]}


def test_invoice_create_issue_payment_and_client_visibility(test_db):
    b=seed(test_db); agency=make_client(test_db)
    created=agency.post("/agency/billing",json=payload(b.id));assert created.status_code==201,created.text
    inv=created.json();assert inv["subtotal"]==1000 and inv["tax_amount"]==150 and inv["total"]==1150
    assert agency.post(f"/agency/billing/{inv['id']}/send").status_code==200
    paid=agency.post(f"/agency/billing/{inv['id']}/payments",json={"amount":400});assert paid.status_code==200,paid.text
    assert paid.json()["status"]=="partially_paid" and paid.json()["balance_due"]==750
    client=make_client(test_db,"client-owner");listed=client.get("/agency/billing").json()["invoices"]
    assert len(listed)==1 and listed[0]["invoice_number"]=="AG-100"
    assert client.post(f"/agency/billing/{inv['id']}/payments",json={"amount":1}).status_code==403


def test_invoice_rejects_duplicate_number_overpayment_and_intruder(test_db):
    b=seed(test_db); agency=make_client(test_db)
    inv=agency.post("/agency/billing",json=payload(b.id)).json()
    assert agency.post("/agency/billing",json=payload(b.id)).status_code==409
    assert make_client(test_db,"intruder").get("/agency/billing").json()["invoices"]==[]
    assert agency.post(f"/agency/billing/{inv['id']}/payments",json={"amount":1}).status_code==409
    agency.post(f"/agency/billing/{inv['id']}/send")
    assert agency.post(f"/agency/billing/{inv['id']}/payments",json={"amount":2000}).status_code==422


def test_retainer_template_is_created_and_scoped(test_db):
    b=seed(test_db); agency=make_client(test_db)
    r=agency.post("/agency/billing/retainers",json={"business_id":b.id,"name":"Monthly support","amount":2500,"currency":"USD","frequency":"monthly","next_invoice_date":"2027-01-01"})
    assert r.status_code==201,r.text
    assert len(agency.get("/agency/billing/retainers").json()["retainers"])==1
    assert make_client(test_db,"intruder").get("/agency/billing/retainers").json()["retainers"]==[]


def test_billable_time_can_be_invoiced_once_and_nonbillable_time_is_rejected(test_db):
    from app.feature_models import AgencyTimeEntryDB, AgencyInvoiceLineDB
    b=seed(test_db); now=datetime.utcnow()
    billable=AgencyTimeEntryDB(agency_owner_user_id="agency-1",business_id=b.id,description="Strategy session",work_date=date(2026,12,14),hours=2,billable=True,created_by="agency-1",created_at=now)
    nonbillable=AgencyTimeEntryDB(agency_owner_user_id="agency-1",business_id=b.id,description="Internal admin",work_date=date(2026,12,14),hours=1,billable=False,created_by="agency-1",created_at=now)
    test_db.add_all([billable,nonbillable]);test_db.commit()
    agency=make_client(test_db)
    p=payload(b.id,"AG-TIME");p["lines"]=[];p["time_entry_ids"]=[billable.id];p["hourly_rate"]=125
    created=agency.post("/agency/billing",json=p);assert created.status_code==201,created.text
    assert created.json()["subtotal"]==250
    assert test_db.query(AgencyInvoiceLineDB).filter_by(time_entry_id=billable.id).count()==1
    p2=payload(b.id,"AG-TIME-2");p2["lines"]=[];p2["time_entry_ids"]=[billable.id];p2["hourly_rate"]=125
    assert agency.post("/agency/billing",json=p2).status_code==409
    p3=payload(b.id,"AG-TIME-3");p3["lines"]=[];p3["time_entry_ids"]=[nonbillable.id];p3["hourly_rate"]=125
    assert agency.post("/agency/billing",json=p3).status_code==422


def test_client_cannot_read_draft_invoice_or_use_invalid_membership_role(test_db):
    b = seed(test_db)
    agency = make_client(test_db)
    invoice = agency.post("/agency/billing", json=payload(b.id, "AG-DRAFT-PRIVATE"))
    assert invoice.status_code == 201
    invoice_id = invoice.json()["id"]
    # The collection endpoint must never expose a draft to the client.
    client = make_client(test_db, "client-owner")
    assert client.get("/agency/billing").json()["invoices"] == []
    from app.saas_models import BusinessMembershipDB
    test_db.add(BusinessMembershipDB(business_id=b.id, user_id="invalid-role", role="superuser", created_at=datetime.utcnow()))
    test_db.commit()
    # Even with a malformed membership row, the invoice collection stays empty.
    assert make_client(test_db, "invalid-role").get("/agency/billing").json()["invoices"] == []
