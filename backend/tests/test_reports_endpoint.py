
from datetime import datetime

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.routers import reports
from app.security import get_current_user
from app.saas_models import (
    AgencyClientDB,
    BusinessDB,
    BusinessMembershipDB,
    ReportDB,
)
from app.tenant_access import get_db_session


@pytest.fixture
def report_user():
    return {
        "sub": "report-test-user",
        "email": "reports@example.com",
        "role": "authenticated",
    }


@pytest.fixture
def report_business(test_db, report_user):
    business = BusinessDB(
        name="Reports Test Business",
        created_by=report_user["sub"],
    )
    test_db.add(business)
    test_db.flush()

    membership = BusinessMembershipDB(
        business_id=business.id,
        user_id=report_user["sub"],
        role="owner",
    )
    test_db.add(membership)
    test_db.commit()

    return business


@pytest.fixture
def report_client(test_db, report_user):
    app = FastAPI()
    app.include_router(reports.router)

    def override_db():
        yield test_db

    def override_user():
        return report_user

    app.dependency_overrides[reports.get_db] = override_db
    app.dependency_overrides[get_db_session] = override_db
    app.dependency_overrides[get_current_user] = override_user

    with TestClient(app) as client:
        yield client

    app.dependency_overrides.clear()


def add_report(test_db, business_id, user_id="report-test-user"):
    report = ReportDB(
        business_id=business_id,
        created_by=user_id,
        report_type="business_summary",
        title="Test report",
        parameters={"period": "30d"},
        result={"revenue": 1000},
        status="completed",
        completed_at=datetime.utcnow(),
    )
    test_db.add(report)
    test_db.commit()
    test_db.refresh(report)
    return report


def test_reports_requires_authentication(
    report_client,
    report_business,
):
    report_client.app.dependency_overrides.pop(get_current_user)

    response = report_client.post(
        "/reports",
        json={"business_id": report_business.id},
    )

    assert response.status_code == 401


def test_reports_rejects_nonexistent_business(report_client):
    response = report_client.post(
        "/reports",
        json={"business_id": 999999},
    )

    assert response.status_code == 404


def test_reports_rejects_user_without_business_access(
    report_client,
    test_db,
):
    business = BusinessDB(
        name="Private Business",
        created_by="another-user",
    )
    test_db.add(business)
    test_db.commit()

    response = report_client.post(
        "/reports",
        json={"business_id": business.id},
    )

    assert response.status_code == 403


def test_reports_rejects_viewer_creating_report(
    report_client,
    test_db,
    report_business,
    report_user,
):
    membership = (
        test_db.query(BusinessMembershipDB)
        .filter(
            BusinessMembershipDB.business_id == report_business.id,
            BusinessMembershipDB.user_id == report_user["sub"],
        )
        .first()
    )
    membership.role = "viewer"
    test_db.commit()

    response = report_client.post(
        "/reports",
        json={"business_id": report_business.id},
    )

    assert response.status_code == 403


def test_reports_rejects_agency_user_creating_report(
    report_client,
    test_db,
    report_business,
    report_user,
):
    test_db.query(BusinessMembershipDB).filter(
        BusinessMembershipDB.business_id == report_business.id,
        BusinessMembershipDB.user_id == report_user["sub"],
    ).delete()

    agency = AgencyClientDB(
        agency_user_id=report_user["sub"],
        business_id=report_business.id,
        access_level="analyst",
        approved_at=datetime.utcnow(),
    )
    test_db.add(agency)
    test_db.commit()

    response = report_client.post(
        "/reports",
        json={"business_id": report_business.id},
    )

    assert response.status_code == 403


def test_reports_creates_report_successfully(
    report_client,
    report_business,
):
    response = report_client.post(
        "/reports",
        json={
            "business_id": report_business.id,
            "report_type": "sales_summary",
            "title": "Monthly sales",
            "parameters": {"period": "30d"},
        },
    )

    assert response.status_code == 201

    result = response.json()

    assert result["business_id"] == report_business.id
    assert result["status"] == "pending"
    assert result["title"] == "Monthly sales"
    assert result["report_type"] == "sales_summary"
    assert result["result"] is None
    assert result["id"] is not None


def test_reports_uses_default_values(
    report_client,
    report_business,
):
    response = report_client.post(
        "/reports",
        json={"business_id": report_business.id},
    )

    assert response.status_code == 201

    result = response.json()

    assert result["title"] == "Business report"
    assert result["report_type"] == "business_summary"


def test_reports_rejects_invalid_request(
    report_client,
    report_business,
):
    response = report_client.post(
        "/reports",
        json={
            "business_id": 0,
            "title": "",
        },
    )

    assert response.status_code == 422


def test_reports_retrieves_existing_report(
    report_client,
    test_db,
    report_business,
):
    report = add_report(test_db, report_business.id)

    response = report_client.get(
        f"/reports/{report.id}"
    )

    assert response.status_code == 200

    result = response.json()

    assert result["id"] == report.id
    assert result["business_id"] == report_business.id
    assert result["title"] == "Test report"
    assert result["status"] == "completed"
    assert result["result"] == {"revenue": 1000}


def test_reports_returns_404_for_missing_report(report_client):
    response = report_client.get("/reports/999999")

    assert response.status_code == 404


def test_reports_rejects_user_without_report_access(
    report_client,
    test_db,
    report_business,
    report_user,
):
    report = add_report(test_db, report_business.id)

    test_db.query(BusinessMembershipDB).filter(
        BusinessMembershipDB.business_id == report_business.id,
        BusinessMembershipDB.user_id == report_user["sub"],
    ).delete()
    test_db.commit()

    response = report_client.get(
        f"/reports/{report.id}"
    )

    assert response.status_code == 403


def test_reports_lists_business_history_with_pagination(
    report_client, test_db, report_business
):
    first = add_report(test_db, report_business.id)
    second = add_report(test_db, report_business.id)

    response = report_client.get(
        f"/reports?business_id={report_business.id}&limit=1&offset=0"
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["total"] == 2
    assert payload["limit"] == 1
    assert len(payload["reports"]) == 1
    assert payload["reports"][0]["id"] == second.id
    assert "result" not in payload["reports"][0]


def test_reports_history_requires_business_access(report_client, test_db):
    business = BusinessDB(name="Private history", created_by="another-user")
    test_db.add(business)
    test_db.commit()

    response = report_client.get(f"/reports?business_id={business.id}")
    assert response.status_code == 403
