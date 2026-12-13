from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.security import get_current_user
from app.saas_models import ReportDB
from app.services.reports import create_report
from app.tenant_access import (
    ensure_business_permission,
    require_business_access,
)


router = APIRouter(
    prefix="/reports",
    tags=["Reports"],
)


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


class ReportRequest(BaseModel):
    business_id: int = Field(gt=0)

    report_type: str = Field(
        default="business_summary",
        min_length=1,
        max_length=48,
    )

    title: str = Field(
        default="Business report",
        min_length=1,
        max_length=180,
    )

    parameters: dict = Field(
        default_factory=dict,
    )


@router.post("", status_code=201)
def generate_report(
    payload: ReportRequest,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    access = require_business_access(
        payload.business_id,
        user,
        db,
    )

    ensure_business_permission(
        access,
        "view_reports",
    )

    if access["is_agency_access"]:
        raise HTTPException(
            status_code=403,
            detail="Agency users cannot generate business reports",
        )

    if access["role"] not in {"owner", "admin", "manager"}:
        raise HTTPException(
            status_code=403,
            detail="You do not have permission to generate reports",
        )

    report = create_report(
        db=db,
        business_id=payload.business_id,
        user_id=str(user["sub"]),
        report_type=payload.report_type,
        title=payload.title,
        parameters=payload.parameters,
    )

    return {
        "id": report.id,
        "business_id": report.business_id,
        "status": report.status,
        "title": report.title,
        "report_type": report.report_type,
        "result": report.result,
        "created_at": report.created_at,
    }


@router.get("/{report_id}")
def get_report(
    report_id: int,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    report = (
        db.query(ReportDB)
        .filter(ReportDB.id == report_id)
        .first()
    )

    if report is None:
        raise HTTPException(
            status_code=404,
            detail="Report not found",
        )

    access = require_business_access(
        report.business_id,
        user,
        db,
    )

    ensure_business_permission(
        access,
        "view_reports",
    )

    return {
        "id": report.id,
        "business_id": report.business_id,
        "status": report.status,
        "title": report.title,
        "report_type": report.report_type,
        "result": report.result,
        "created_at": report.created_at,
        "completed_at": report.completed_at,
    }