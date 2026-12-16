
from __future__ import annotations

from sqlalchemy.orm import Session

from app.saas_models import NotificationDB


def create_notification(
    db: Session,
    *,
    business_id: int,
    user_id: str,
    title: str,
    message: str,
    category: str = "system",
    severity: str = "info",
    metadata: dict | None = None,
    commit: bool = True,
) -> NotificationDB:

    item = NotificationDB(
        business_id=business_id,
        user_id=user_id,
        title=title,
        message=message,
        category=category,
        severity=severity,
        metadata_json=metadata or {},
    )

    try:
        db.add(item)
        db.flush()

        if commit:
            db.commit()
            db.refresh(item)

        return item

    except Exception:
        if commit:
            db.rollback()
        raise
