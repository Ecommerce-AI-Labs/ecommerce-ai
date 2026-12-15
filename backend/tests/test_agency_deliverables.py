from datetime import datetime
from fastapi import FastAPI
from fastapi.testclient import TestClient
from app.routers import agency_deliverables
from app.security import get_current_user
from app.saas_models import AgencyClientDB, BusinessDB, BusinessMembershipDB
from app.feature_models import AgencyDeliverableDB, AgencyDeliverableReviewDB


def make_client(db, user_id="agency-1"):
    app=FastAPI(); app.include_router(agency_deliverables.router)
    def override_db(): yield db
    app.dependency_overrides[agency_deliverables.get_db]=override_db
    app.dependency_overrides[get_current_user]=lambda:{"sub":user_id}
    return TestClient(app)


def seed(db):
    now=datetime.utcnow()
    business=BusinessDB(name="Deliverable Client",created_by="client-owner",currency="USD",timezone="UTC",is_active=True)
    db.add(business);db.flush()
    db.add(AgencyClientDB(agency_user_id="agency-1",business_id=business.id,access_level="manager",approved_by="client-owner",approved_at=now,created_at=now))
    db.add(BusinessMembershipDB(business_id=business.id,user_id="client-owner",role="owner",created_at=now))
    db.commit();return business


def test_deliverable_upload_review_history_and_download(test_db,tmp_path,monkeypatch):
    monkeypatch.setenv("AGENCY_DELIVERABLE_STORAGE_DIR",str(tmp_path))
    business=seed(test_db); agency=make_client(test_db)
    created=agency.post("/agency/deliverables",json={"business_id":business.id,"title":"Homepage design","description":"Final desktop mockup"})
    assert created.status_code==201,created.text
    did=created.json()["id"]
    content=b"%PDF-1.4\nAgencyGrid sample file\n%%EOF"
    uploaded=agency.put(f"/agency/deliverables/{did}/file",content=content,headers={"content-type":"application/pdf","x-file-name":"homepage.pdf"})
    assert uploaded.status_code==200,uploaded.text
    client=make_client(test_db,"client-owner")
    download=client.get(f"/agency/deliverables/{did}/file")
    assert download.status_code==200 and download.content==content
    review=client.post(f"/agency/deliverables/{did}/review",json={"action":"revision_requested","comment":"Please adjust the hero section."})
    assert review.status_code==200 and review.json()["status"]=="revision_requested"
    history=client.get(f"/agency/deliverables/{did}/history").json()["history"]
    assert len(history)==1 and history[0]["comment"]=="Please adjust the hero section."
    assert test_db.query(AgencyDeliverableDB).count()==1
    assert test_db.query(AgencyDeliverableReviewDB).count()==1


def test_deliverable_rejects_unauthorized_access_and_bad_file_signature(test_db,tmp_path,monkeypatch):
    monkeypatch.setenv("AGENCY_DELIVERABLE_STORAGE_DIR",str(tmp_path))
    business=seed(test_db); agency=make_client(test_db)
    did=agency.post("/agency/deliverables",json={"business_id":business.id,"title":"Report"}).json()["id"]
    bad=agency.put(f"/agency/deliverables/{did}/file",content=b"not a pdf",headers={"content-type":"application/pdf","x-file-name":"fake.pdf"})
    assert bad.status_code==415
    assert make_client(test_db,"intruder").get(f"/agency/deliverables/{did}/file").status_code==404
    assert make_client(test_db,"client-owner").put(f"/agency/deliverables/{did}/file",content=b"%PDF-1.4",headers={"content-type":"application/pdf","x-file-name":"client.pdf"}).status_code==403


def test_client_cannot_review_before_upload_and_agency_cannot_review_own_work(test_db):
    business=seed(test_db); agency=make_client(test_db)
    did=agency.post("/agency/deliverables",json={"business_id":business.id,"title":"Campaign report"}).json()["id"]
    assert make_client(test_db,"client-owner").post(f"/agency/deliverables/{did}/review",json={"action":"approved"}).status_code==409
    assert agency.post(f"/agency/deliverables/{did}/review",json={"action":"approved"}).status_code==403


def test_viewer_can_download_but_cannot_approve_deliverables(test_db, tmp_path, monkeypatch):
    monkeypatch.setenv("AGENCY_DELIVERABLE_STORAGE_DIR", str(tmp_path))
    business = seed(test_db)
    agency = make_client(test_db)
    created = agency.post("/agency/deliverables", json={"business_id": business.id, "title": "Quarterly report"})
    did = created.json()["id"]
    content = b"%PDF-1.4\nReport\n%%EOF"
    assert agency.put(f"/agency/deliverables/{did}/file", content=content,
                      headers={"content-type": "application/pdf", "x-file-name": "report.pdf"}).status_code == 200

    from app.saas_models import BusinessMembershipDB
    test_db.add(BusinessMembershipDB(business_id=business.id, user_id="client-viewer", role="viewer", created_at=datetime.utcnow()))
    test_db.commit()
    viewer = make_client(test_db, "client-viewer")
    assert viewer.get(f"/agency/deliverables/{did}/file").status_code == 200
    assert viewer.post(f"/agency/deliverables/{did}/review", json={"action": "approved"}).status_code == 403


def test_invalid_membership_role_cannot_access_deliverable(test_db):
    business = seed(test_db)
    agency = make_client(test_db)
    did = agency.post("/agency/deliverables", json={"business_id": business.id, "title": "Restricted"}).json()["id"]
    from app.saas_models import BusinessMembershipDB
    test_db.add(BusinessMembershipDB(business_id=business.id, user_id="bad-role", role="owner_admin", created_at=datetime.utcnow()))
    test_db.commit()
    assert make_client(test_db, "bad-role").get(f"/agency/deliverables/{did}/history").status_code == 404


def test_office_upload_requires_valid_bounded_ooxml_archive(test_db, tmp_path, monkeypatch):
    import io
    import zipfile

    monkeypatch.setenv("AGENCY_DELIVERABLE_STORAGE_DIR", str(tmp_path))
    business = seed(test_db)
    agency = make_client(test_db)
    did = agency.post("/agency/deliverables", json={"business_id": business.id, "title": "Spreadsheet"}).json()["id"]

    malformed = agency.put(f"/agency/deliverables/{did}/file", content=b"PK\x03\x04not-a-real-office-file",
                           headers={"content-type": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                                    "x-file-name": "report.xlsx"})
    assert malformed.status_code == 415

    archive_bytes = io.BytesIO()
    with zipfile.ZipFile(archive_bytes, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", "<Types></Types>")
        archive.writestr("xl/workbook.xml", "<workbook></workbook>")
    valid = agency.put(f"/agency/deliverables/{did}/file", content=archive_bytes.getvalue(),
                       headers={"content-type": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                                "x-file-name": "report.xlsx"})
    assert valid.status_code == 200, valid.text


def test_text_upload_rejects_non_utf8_and_control_characters(test_db, tmp_path, monkeypatch):
    monkeypatch.setenv("AGENCY_DELIVERABLE_STORAGE_DIR", str(tmp_path))
    business = seed(test_db)
    agency = make_client(test_db)
    did = agency.post("/agency/deliverables", json={"business_id": business.id, "title": "Data export"}).json()["id"]
    headers = {"content-type": "text/csv", "x-file-name": "export.csv"}
    assert agency.put(f"/agency/deliverables/{did}/file", content=b"name,value\n\xff,bad", headers=headers).status_code == 415
    assert agency.put(f"/agency/deliverables/{did}/file", content=b"name,value\nabc,\x00", headers=headers).status_code == 415
    assert agency.put(f"/agency/deliverables/{did}/file", content=b"name,value\nabc,123\n", headers=headers).status_code == 200


def test_upload_rejects_control_characters_in_filename(test_db, tmp_path, monkeypatch):
    monkeypatch.setenv("AGENCY_DELIVERABLE_STORAGE_DIR", str(tmp_path))
    business = seed(test_db)
    agency = make_client(test_db)
    did = agency.post("/agency/deliverables", json={"business_id": business.id, "title": "Report"}).json()["id"]
    response = agency.put(f"/agency/deliverables/{did}/file", content=b"%PDF-1.4\nvalid",
                          headers={"content-type": "application/pdf", "x-file-name": "report.pdf\r\nX-Evil: yes"})
    assert response.status_code == 400
