from datetime import date, datetime
from fastapi import FastAPI
from fastapi.testclient import TestClient
from app.routers import agency_projects
from app.security import get_current_user
from app.saas_models import AgencyClientDB, BusinessDB
from app.feature_models import AgencyProjectDB, AgencyProjectMilestoneDB, AgencyTimeEntryDB

def client_for(db,user=None):
 app=FastAPI(); app.include_router(agency_projects.router)
 def db_override(): yield db
 app.dependency_overrides[agency_projects.get_db]=db_override
 app.dependency_overrides[get_current_user]=lambda:user or {"sub":"agency-1"}
 return TestClient(app)

def approved(db):
 b=BusinessDB(name="Project Client",created_by="client-owner",currency="USD",timezone="UTC",is_active=True);db.add(b);db.flush()
 db.add(AgencyClientDB(agency_user_id="agency-1",business_id=b.id,access_level="manager",approved_by="client-owner",approved_at=datetime.utcnow(),created_at=datetime.utcnow()));db.commit();return b

def test_project_milestones_and_time_tracking(test_db):
 b=approved(test_db); c=client_for(test_db)
 p=c.post("/agency/projects",json={"business_id":b.id,"name":"Store redesign","status":"active"});assert p.status_code==201,p.text
 pid=p.json()["id"]
 m=c.post(f"/agency/projects/{pid}/milestones",json={"title":"Discovery complete"});assert m.status_code==201,m.text
 mid=m.json()["id"]
 assert c.patch(f"/agency/projects/milestones/{mid}?status=completed").json()["status"]=="completed"
 t=c.post("/agency/projects/time",json={"business_id":b.id,"project_id":pid,"description":"UX design","work_date":date.today().isoformat(),"hours":2.5,"billable":True});assert t.status_code==201,t.text
 data=c.get("/agency/projects/time").json()
 assert data["totals"]=={"hours":2.5,"billable_hours":2.5,"non_billable_hours":0}
 project=c.get("/agency/projects").json()["projects"][0]
 assert project["milestone_progress"]==100
 assert test_db.query(AgencyProjectDB).count()==1 and test_db.query(AgencyProjectMilestoneDB).count()==1 and test_db.query(AgencyTimeEntryDB).count()==1

def test_projects_and_time_are_limited_to_approved_client(test_db):
 b=BusinessDB(name="Not Approved",created_by="someone",currency="USD",timezone="UTC",is_active=True);test_db.add(b);test_db.commit();c=client_for(test_db)
 assert c.post("/agency/projects",json={"business_id":b.id,"name":"Forbidden project"}).status_code==404
 assert c.post("/agency/projects/time",json={"business_id":b.id,"description":"Work","work_date":date.today().isoformat(),"hours":1}).status_code==404

def test_time_entry_rejects_project_from_another_client(test_db):
 b1=approved(test_db); b2=BusinessDB(name="Other",created_by="client",currency="USD",timezone="UTC",is_active=True);test_db.add(b2);test_db.flush();test_db.add(AgencyClientDB(agency_user_id="agency-1",business_id=b2.id,access_level="manager",approved_by="client-owner",approved_at=datetime.utcnow(),created_at=datetime.utcnow()));test_db.commit()
 c=client_for(test_db);p=c.post("/agency/projects",json={"business_id":b1.id,"name":"Project A"}).json()
 response=c.post("/agency/projects/time",json={"business_id":b2.id,"project_id":p["id"],"description":"Cross-client attempt","work_date":date.today().isoformat(),"hours":1})
 assert response.status_code==422


def test_time_entry_staff_must_be_assigned_to_selected_client(test_db):
    from app.feature_models import AgencyStaffDB, AgencyStaffAssignmentDB
    b1 = approved(test_db)
    b2 = BusinessDB(name="Second Client", created_by="client-owner", currency="USD", timezone="UTC", is_active=True)
    test_db.add(b2)
    test_db.flush()
    test_db.add(AgencyClientDB(agency_user_id="agency-1", business_id=b2.id, access_level="manager", approved_by="client-owner", approved_at=datetime.utcnow(), created_at=datetime.utcnow()))
    staff = AgencyStaffDB(agency_owner_user_id="agency-1", staff_user_id="staff-1", email="staff@example.com", role="manager", status="active", invited_by="agency-1")
    test_db.add(staff)
    test_db.flush()
    test_db.add(AgencyStaffAssignmentDB(staff_id=staff.id, business_id=b1.id, access_level="manager", created_by="agency-1"))
    test_db.commit()
    response = client_for(test_db).post("/agency/projects/time", json={
        "business_id": b2.id, "staff_id": staff.id,
        "description": "Cross-client time entry",
        "work_date": date.today().isoformat(), "hours": 1,
    })
    assert response.status_code == 422
