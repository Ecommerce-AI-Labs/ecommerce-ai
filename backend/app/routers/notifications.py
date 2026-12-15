
from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.security import get_current_user
from app.saas_models import NotificationDB
from app.tenant_access import (
    get_db_session,
    require_business_access,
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


@router.get("")
def list_notifications(
    unread_only: bool = False,
    limit: int = Query(default=50, ge=1, le=100),
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    user_id = str(user["sub"])

    query = (
        db.query(NotificationDB)
        .filter(NotificationDB.user_id == user_id)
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

    # Only return notifications for businesses the user
    # is currently authorised to access.
    authorised_business_ids = set()

    for row in rows:
        if row.business_id in authorised_business_ids:
            continue

        try:
            require_business_access(
                business_id=row.business_id,
                user=user,
                db=db,
            )
            authorised_business_ids.add(row.business_id)

        except HTTPException:
            continue

    authorised_rows = [
        row
        for row in rows
        if row.business_id in authorised_business_ids
    ]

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
            for row in authorised_rows
        ]
    }


@router.post("/{notification_id}/read")
def mark_read(
    notification_id: int,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    user_id = str(user["sub"])

    row = (
        db.query(NotificationDB)
        .filter(
            NotificationDB.id == notification_id,
            NotificationDB.user_id == user_id,
        )
        .first()
    )

    if row is None:
        raise HTTPException(
            status_code=404,
            detail="Notification not found",
        )

    # Confirm current access before changing the notification.
    require_business_access(
        business_id=row.business_id,
        user=user,
        db=db,
    )

    if row.read_at is None:
        row.read_at = datetime.utcnow()
        db.commit()
        db.refresh(row)

    return {
        "status": "read",
        "id": row.id,
    }


@router.post("/read-all")
def mark_all_read(
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Mark all currently accessible notifications for this user as read."""
    user_id = str(user["sub"])
    rows = (
        db.query(NotificationDB)
        .filter(
            NotificationDB.user_id == user_id,
            NotificationDB.read_at.is_(None),
        )
        .all()
    )
    now = datetime.utcnow()
    updated = 0
    checked_businesses: dict[int, bool] = {}
    for row in rows:
        if row.business_id not in checked_businesses:
            try:
                require_business_access(
                    business_id=row.business_id, user=user, db=db
                )
                checked_businesses[row.business_id] = True
            except HTTPException:
                checked_businesses[row.business_id] = False
        if checked_businesses[row.business_id]:
            row.read_at = now
            updated += 1
    if updated:
        db.commit()
    return {"status": "read", "updated": updated}
