
from datetime import datetime

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app import saas_models
from app.routers import notifications
from app.security import get_current_user
from app.tenant_access import get_db_session
from app.saas_models import (
    BusinessDB,
    BusinessMembershipDB,
    NotificationDB,
)


TEST_USER = {
    "sub": "notification-test-user",
    "email": "notifications@example.com",
    "role": "authenticated",
}


@pytest.fixture
def notification_client(test_db):
    app = FastAPI()
    app.include_router(notifications.router)

    def override_get_db():
        yield test_db

    app.dependency_overrides[notifications.get_db] = override_get_db
    app.dependency_overrides[get_db_session] = override_get_db
    app.dependency_overrides[get_current_user] = lambda: TEST_USER

    with TestClient(app) as client:
        yield client

    app.dependency_overrides.clear()


@pytest.fixture
def notification_business(test_db):
    business = BusinessDB(
        name="Notification Test Business",
        created_by=TEST_USER["sub"],
        currency="USD",
        timezone="UTC",
        is_active=True,
    )
    test_db.add(business)
    test_db.flush()

    membership = BusinessMembershipDB(
        business_id=business.id,
        user_id=TEST_USER["sub"],
        role="owner",
    )
    test_db.add(membership)
    test_db.commit()
    test_db.refresh(business)

    return business


def create_notification(
    db,
    business_id,
    user_id=TEST_USER["sub"],
    title="Test notification",
    read_at=None,
    category="system",
):
    notification = NotificationDB(
        business_id=business_id,
        user_id=user_id,
        category=category,
        title=title,
        message=f"Message for {title}",
        severity="info",
        read_at=read_at,
        created_at=datetime(2026, 1, 1, 12, 0, 0),
        metadata_json={},
    )
    db.add(notification)
    db.commit()
    db.refresh(notification)
    return notification


def test_notifications_require_authentication(
    notification_client,
):
    notification_client.app.dependency_overrides.pop(
        get_current_user
    )

    response = notification_client.get("/notifications")

    assert response.status_code == 401


def test_notifications_only_return_current_users_notifications(
    notification_client,
    notification_business,
    test_db,
):
    create_notification(
        test_db,
        notification_business.id,
        user_id=TEST_USER["sub"],
        title="My notification",
    )

    create_notification(
        test_db,
        notification_business.id,
        user_id="another-user",
        title="Other user's notification",
    )

    response = notification_client.get("/notifications")

    assert response.status_code == 200

    data = response.json()["notifications"]

    assert len(data) == 1
    assert data[0]["title"] == "My notification"


def test_notifications_unread_only_filter(
    notification_client,
    notification_business,
    test_db,
):
    create_notification(
        test_db,
        notification_business.id,
        title="Unread notification",
    )

    create_notification(
        test_db,
        notification_business.id,
        title="Read notification",
        read_at=datetime(2026, 1, 2, 12, 0, 0),
    )

    response = notification_client.get(
        "/notifications",
        params={"unread_only": "true"},
    )

    assert response.status_code == 200

    data = response.json()["notifications"]

    assert len(data) == 1
    assert data[0]["title"] == "Unread notification"


def test_notifications_respect_limit(
    notification_client,
    notification_business,
    test_db,
):
    for number in range(5):
        create_notification(
            test_db,
            notification_business.id,
            title=f"Notification {number}",
        )

    response = notification_client.get(
        "/notifications",
        params={"limit": 2},
    )

    assert response.status_code == 200
    assert len(response.json()["notifications"]) == 2


def test_notifications_hide_inaccessible_business_notifications(
    notification_client,
    notification_business,
    test_db,
):
    other_business = BusinessDB(
        name="Other Business",
        created_by="another-user",
        currency="USD",
        timezone="UTC",
        is_active=True,
    )
    test_db.add(other_business)
    test_db.commit()
    test_db.refresh(other_business)

    create_notification(
        test_db,
        notification_business.id,
        title="Accessible notification",
    )

    create_notification(
        test_db,
        other_business.id,
        title="Inaccessible notification",
    )

    response = notification_client.get("/notifications")

    assert response.status_code == 200

    data = response.json()["notifications"]

    assert len(data) == 1
    assert data[0]["title"] == "Accessible notification"


def test_notifications_mark_as_read(
    notification_client,
    notification_business,
    test_db,
):
    notification = create_notification(
        test_db,
        notification_business.id,
        title="Mark me as read",
    )

    response = notification_client.post(
        f"/notifications/{notification.id}/read"
    )

    assert response.status_code == 200
    assert response.json()["status"] == "read"
    assert response.json()["id"] == notification.id

    test_db.refresh(notification)

    assert notification.read_at is not None


def test_notifications_mark_read_returns_404_for_missing_notification(
    notification_client,
):
    response = notification_client.post(
        "/notifications/99999/read"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Notification not found"


def test_notifications_cannot_mark_another_users_notification(
    notification_client,
    notification_business,
    test_db,
):
    notification = create_notification(
        test_db,
        notification_business.id,
        user_id="another-user",
        title="Another user's notification",
    )

    response = notification_client.post(
        f"/notifications/{notification.id}/read"
    )

    assert response.status_code == 404

    test_db.refresh(notification)

    assert notification.read_at is None


def test_notifications_cannot_mark_read_without_business_access(
    notification_client,
    test_db,
):
    other_business = BusinessDB(
        name="Private Business",
        created_by="another-user",
        currency="USD",
        timezone="UTC",
        is_active=True,
    )
    test_db.add(other_business)
    test_db.commit()
    test_db.refresh(other_business)

    notification = create_notification(
        test_db,
        other_business.id,
        title="Private notification",
    )

    response = notification_client.post(
        f"/notifications/{notification.id}/read"
    )

    assert response.status_code == 403

    test_db.refresh(notification)

    assert notification.read_at is None


def test_notifications_reject_invalid_limit(
    notification_client,
):
    response = notification_client.get(
        "/notifications",
        params={"limit": 0},
    )

    assert response.status_code == 422


def test_notifications_mark_all_read_only_for_accessible_businesses(
    notification_client, notification_business, test_db,
):
    first = create_notification(test_db, notification_business.id, title="First")
    second = create_notification(test_db, notification_business.id, title="Second")
    response = notification_client.post("/notifications/read-all")
    assert response.status_code == 200
    assert response.json()["updated"] == 2
    test_db.refresh(first)
    test_db.refresh(second)
    assert first.read_at is not None
    assert second.read_at is not None
