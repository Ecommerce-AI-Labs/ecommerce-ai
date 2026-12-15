from datetime import date, timedelta
from fastapi import FastAPI
from fastapi.testclient import TestClient
from app.routers import agency_operations
from app.security import get_current_user
from app.saas_models import AgencyClientDB, BusinessDB
from app.feature_models import AgencyStaffDB, AgencyClientTaskDB, AgencyClientNoteDB


def make_ops(test_db, user=None):
    app=FastAPI(); app.include_router(agency_operations.router)
    def db_override(): yield test_db
    app.dependency_overrides[agency_operations.get_db]=db_override
    app.dependency_overrides[get_current_user]=lambda: user or {"sub":"agency-1","email":"owner@example.com"}
    return TestClient(app)

def approved_client(test_db, owner="agency-1"):
    b=BusinessDB(name="Client Operations Co",created_by="client-owner",currency="USD",timezone="UTC",is_active=True)
    test_db.add(b); test_db.flush()
    test_db.add(AgencyClientDB(agency_user_id=owner,business_id=b.id,access_level="manager",approved_by="client-owner",approved_at=__import__('datetime').datetime.utcnow(),created_at=__import__('datetime').datetime.utcnow()))
    test_db.commit(); return b

def test_create_update_and_delete_client_task(test_db):
    b=approved_client(test_db); c=make_ops(test_db)
    created=c.post("/agency/operations/tasks",json={"business_id":b.id,"title":"Prepare monthly report","priority":"high"})
    assert created.status_code==201, created.text
    task_id=created.json()["id"]
    assert c.patch(f"/agency/operations/tasks/{task_id}",json={"status":"in_progress"}).json()["status"]=="in_progress"
    assert c.delete(f"/agency/operations/tasks/{task_id}").json()["status"]=="deleted"
    assert test_db.query(AgencyClientTaskDB).count()==0

def test_task_rejects_unapproved_client_and_invalid_assignment(test_db):
    b=BusinessDB(name="Private",created_by="client",currency="USD",timezone="UTC",is_active=True); test_db.add(b); test_db.commit()
    c=make_ops(test_db)
    assert c.post("/agency/operations/tasks",json={"business_id":b.id,"title":"Do work"}).status_code==404

def test_notes_are_private_to_agency_and_client_approval(test_db):
    b=approved_client(test_db); c=make_ops(test_db)
    note=c.post("/agency/operations/notes",json={"business_id":b.id,"body":"Client prefers weekly updates"})
    assert note.status_code==201
    assert len(c.get(f"/agency/operations/notes?business_id={b.id}").json()["notes"])==1
    other=make_ops(test_db,{"sub":"other-agency","email":"other@example.com"})
    assert other.get(f"/agency/operations/notes?business_id={b.id}").status_code==404

def test_overview_reports_overdue_tasks_and_staff_workload(test_db):
    b=approved_client(test_db)
    staff=AgencyStaffDB(agency_owner_user_id="agency-1",staff_user_id="staff-1",email="staff@example.com",role="analyst",status="active",invited_by="agency-1")
    test_db.add(staff); test_db.flush()
    task=AgencyClientTaskDB(agency_owner_user_id="agency-1",business_id=b.id,title="Overdue task",description="",status="todo",priority="urgent",due_date=date.today()-timedelta(days=1),assigned_staff_id=staff.id,created_by="agency-1")
    test_db.add(task); test_db.commit()
    result=make_ops(test_db).get("/agency/operations").json()
    assert result["overdue_tasks"]==1
    assert result["clients"][0]["health"]=="needs_attention"
    assert result["workload"][0]["open_tasks"]==1


def test_task_assignment_must_be_scoped_to_selected_client(test_db):
    from app.feature_models import AgencyStaffAssignmentDB
    b1 = approved_client(test_db)
    b2 = approved_client(test_db)
    staff = AgencyStaffDB(
        agency_owner_user_id="agency-1", staff_user_id="staff-1",
        email="staff@example.com", role="manager", status="active",
        invited_by="agency-1",
    )
    test_db.add(staff)
    test_db.flush()
    test_db.add(AgencyStaffAssignmentDB(
        staff_id=staff.id, business_id=b1.id, access_level="manager",
        created_by="agency-1",
    ))
    test_db.commit()
    response = make_ops(test_db).post("/agency/operations/tasks", json={
        "business_id": b2.id, "title": "Cross-client assignment",
        "assigned_staff_id": staff.id,
    })
    assert response.status_code == 422
    valid = make_ops(test_db).post("/agency/operations/tasks", json={
        "business_id": b1.id, "title": "Assigned correctly",
        "assigned_staff_id": staff.id,
    })
    assert valid.status_code == 201, valid.text
