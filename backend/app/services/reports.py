
from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy.orm import Session

from app.saas_models import ReportDB


def create_report(
    db: Session,
    *,
    business_id: int,
    user_id: str,
    report_type: str,
    title: str,
    parameters: dict[str, Any] | None = None,
) -> ReportDB:
    report = ReportDB(
        business_id=business_id,
        created_by=user_id,
        report_type=report_type,
        title=title,
        parameters=parameters or {},
        result=None,
        status="pending",
    )

    db.add(report)
    db.flush()
    return report


def complete_report(
    db: Session,
    report: ReportDB,
    result: dict[str, Any],
) -> ReportDB:
    report.result = result
    report.status = "completed"
    report.completed_at = datetime.utcnow()

    db.add(report)
    db.flush()
    return report


def fail_report(
    db: Session,
    report: ReportDB,
    error_message: str,
) -> ReportDB:
    report.result = {
        "error": error_message,
    }
    report.status = "failed"
    report.completed_at = datetime.utcnow()

    db.add(report)
    db.flush()
    return report


def get_business_reports(
    db: Session,
    business_id: int,
    limit: int = 50,
) -> list[ReportDB]:
    return (
        db.query(ReportDB)
        .filter(ReportDB.business_id == business_id)
        .order_by(ReportDB.created_at.desc())
        .limit(limit)
        .all()
    )


def get_report(
    db: Session,
    business_id: int,
    report_id: int,
) -> ReportDB | None:
    return (
        db.query(ReportDB)
        .filter(
            ReportDB.business_id == business_id,
            ReportDB.id == report_id,
        )
        .first()
    )
