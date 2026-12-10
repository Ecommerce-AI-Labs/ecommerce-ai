from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.security import get_current_user
from app.saas_models import NotificationDB, BusinessMembershipDB, AgencyClientDB
from datetime import datetime

router = APIRouter(prefix="/notifications", tags=["Notifications"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _allowed_business_ids(db: Session, user_id: str) -> set[int]:
    ids = {x.business_id for x in db.query(BusinessMembershipDB).filter_by(user_id=user_id).all()}
    ids.update(x.business_id for x in db.query(AgencyClientDB).filter(
        AgencyClientDB.agency_user_id == user_id,
        AgencyClientDB.approved_at.isnot(None)).all())
    return ids


@router.get("")
def list_notifications(unread_only: bool = False, limit: int = 50,
                       user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    if limit < 1 or limit > 100:
        raise HTTPException(status_code=422, detail="limit must be between 1 and 100")
    query = db.query(NotificationDB).filter(
        NotificationDB.user_id == str(user["sub"]),
        NotificationDB.business_id.in_(_allowed_business_ids(db, str(user["sub"]))),
    )
    if unread_only:
        query = query.filter(NotificationDB.read_at.is_(None))
    rows = query.order_by(NotificationDB.created_at.desc()).limit(limit).all()
    return {"notifications": [{
        "id": n.id, "business_id": n.business_id, "category": n.category,
        "title": n.title, "message": n.message, "severity": n.severity,
        "read_at": n.read_at, "created_at": n.created_at,
        "metadata": n.metadata_json,
    } for n in rows]}


@router.post("/{notification_id}/read")
def mark_read(notification_id: int, user: dict = Depends(get_current_user),
              db: Session = Depends(get_db)):
    row = db.query(NotificationDB).filter_by(
        id=notification_id, user_id=str(user["sub"])
    ).first()
    if not row or row.business_id not in _allowed_business_ids(db, str(user["sub"])):
        raise HTTPException(status_code=404, detail="Notification not found")
    row.read_at = datetime.utcnow()
    db.commit()
    return {"status": "read", "id": row.id}
