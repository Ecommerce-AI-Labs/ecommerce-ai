
from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query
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

    parameters: dict[str, Any] = Field(
        default_factory=dict,
    )


def _get_report_access(
    report: ReportDB,
    user: dict,
    db: Session,
) -> dict:
    access = require_business_access(
        business_id=report.business_id,
        user=user,
        db=db,
    )

    ensure_business_permission(
        access,
        "view_reports",
    )

    return access


@router.post("", status_code=201)
def generate_report(
    payload: ReportRequest,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    access = require_business_access(
        business_id=payload.business_id,
        user=user,
        db=db,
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

    if access["role"] not in {
        "owner",
        "admin",
        "manager",
    }:
        raise HTTPException(
            status_code=403,
            detail="You do not have permission to generate reports",
        )

    try:
        report = create_report(
            db=db,
            business_id=payload.business_id,
            user_id=str(user["sub"]),
            report_type=payload.report_type,
            title=payload.title,
            parameters=payload.parameters,
        )

        db.commit()
        db.refresh(report)

    except Exception as exc:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Unable to create report",
        ) from exc

    return {
        "id": report.id,
        "business_id": report.business_id,
        "status": report.status,
        "title": report.title,
        "report_type": report.report_type,
        "result": report.result,
        "created_at": report.created_at,
    }



@router.get("")
def list_reports(
    business_id: int = Query(gt=0),
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    access = require_business_access(
        business_id=business_id,
        user=user,
        db=db,
    )
    ensure_business_permission(access, "view_reports")

    query = db.query(ReportDB).filter(ReportDB.business_id == business_id)
    total = query.count()
    rows = (
        query.order_by(ReportDB.created_at.desc(), ReportDB.id.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )
    return {
        "reports": [
            {
                "id": row.id,
                "business_id": row.business_id,
                "status": row.status,
                "title": row.title,
                "report_type": row.report_type,
                "created_at": row.created_at,
                "completed_at": row.completed_at,
            }
            for row in rows
        ],
        "total": total,
        "limit": limit,
        "offset": offset,
    }


@router.get("/{report_id}")
def get_report(
    report_id: int,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    report = (
        db.query(ReportDB)
        .filter(
            ReportDB.id == report_id,
        )
        .first()
    )

    if report is None:
        raise HTTPException(
            status_code=404,
            detail="Report not found",
        )

    _get_report_access(
        report=report,
        user=user,
        db=db,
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
