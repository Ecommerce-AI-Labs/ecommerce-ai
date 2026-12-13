from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.security import get_current_user
from app.saas_models import (
    AgencyClientDB,
    BusinessMembershipDB,
    NotificationDB,
)


router = APIRouter(
    prefix="/notifications",
    tags=["Notifications"],
)


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


def _allowed_business_ids(
    db: Session,
    user_id: str,
) -> set[int]:

    membership_ids = {
        row.business_id
        for row in (
            db.query(BusinessMembershipDB)
            .filter_by(user_id=user_id)
            .all()
        )
    }

    agency_ids = {
        row.business_id
        for row in (
            db.query(AgencyClientDB)
            .filter(
                AgencyClientDB.agency_user_id == user_id,
                AgencyClientDB.approved_at.isnot(None),
            )
            .all()
        )
    }

    return membership_ids | agency_ids


@router.get("")
def list_notifications(
    unread_only: bool = False,
    limit: int = Query(default=50, ge=1, le=100),
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    user_id = str(user["sub"])
    business_ids = _allowed_business_ids(
        db,
        user_id,
    )

    if not business_ids:
        return {"notifications": []}

    query = (
        db.query(NotificationDB)
        .filter(
            NotificationDB.user_id == user_id,
            NotificationDB.business_id.in_(business_ids),
        )
    )

    if unread_only:
        query = query.filter(
            NotificationDB.read_at.is_(None)
        )

    rows = (
        query
        .order_by(NotificationDB.created_at.desc())
        .limit(limit)
        .all()
    )

    return {
        "notifications": [
            {
                "id": row.id,
                "business_id": row.business_id,
                "category": row.category,
                "title": row.title,
                "message": row.message,
                "severity": row.severity,
                "read_at": row.read_at,
                "created_at": row.created_at,
                "metadata": row.metadata_json,
            }
            for row in rows
        ]
    }


@router.post("/{notification_id}/read")
def mark_read(
    notification_id: int,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    user_id = str(user["sub"])

    business_ids = _allowed_business_ids(
        db,
        user_id,
    )

    row = (
        db.query(NotificationDB)
        .filter(
            NotificationDB.id == notification_id,
            NotificationDB.user_id == user_id,
            NotificationDB.business_id.in_(business_ids),
        )
        .first()
    )

    if row is None:
        raise HTTPException(
            status_code=404,
            detail="Notification not found",
        )

    row.read_at = datetime.utcnow()

    db.commit()

    return {
        "status": "read",
        "id": row.id,
    }