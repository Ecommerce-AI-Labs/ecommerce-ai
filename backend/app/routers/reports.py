from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.security import get_current_user
from app.saas_models import ReportDB, BusinessMembershipDB, AgencyClientDB
from app.services.reports import create_report

router = APIRouter(prefix="/reports", tags=["Reports"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _can_access(db: Session, business_id: int, user_id: str) -> bool:
    member = db.query(BusinessMembershipDB).filter_by(business_id=business_id, user_id=user_id).first()
    agency = db.query(AgencyClientDB).filter_by(
        business_id=business_id, agency_user_id=user_id
    ).filter(AgencyClientDB.approved_at.isnot(None)).first()
    return bool(member or agency)


class ReportRequest(BaseModel):
    business_id: int
    report_type: str = Field(default="business_summary", max_length=48)
    title: str = Field(default="Business report", max_length=180)
    parameters: dict = Field(default_factory=dict)


@router.post("", status_code=201)
def generate_report(payload: ReportRequest, user: dict = Depends(get_current_user),
                    db: Session = Depends(get_db)):
    user_id = str(user["sub"])
    if not _can_access(db, payload.business_id, user_id):
        raise HTTPException(status_code=403, detail="Business access denied")
    report = create_report(db, payload.business_id, user_id,
                           payload.report_type, payload.title, payload.parameters)
    return {"id": report.id, "status": report.status, "title": report.title,
            "report_type": report.report_type, "result": report.result}


@router.get("/{report_id}")
def get_report(report_id: int, user: dict = Depends(get_current_user),
               db: Session = Depends(get_db)):
    row = db.query(ReportDB).filter_by(id=report_id).first()
    if not row or not _can_access(db, row.business_id, str(user["sub"])):
        raise HTTPException(status_code=404, detail="Report not found")
    return {"id": row.id, "status": row.status, "title": row.title,
            "report_type": row.report_type, "result": row.result,
            "created_at": row.created_at, "completed_at": row.completed_at}
