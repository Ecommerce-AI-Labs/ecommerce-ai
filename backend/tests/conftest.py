
import pytest

from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base
from app import saas_models
from app.feature_models import AgencyStaffDB, AgencyStaffInviteDB, AgencyStaffAssignmentDB
from app.routers import businesses
from app.security import get_current_user


@pytest.fixture
def test_db():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
    )

    Base.metadata.create_all(bind=engine)
    AgencyStaffInviteDB.__table__.create(bind=engine, checkfirst=True)
    AgencyStaffDB.__table__.create(bind=engine, checkfirst=True)
    AgencyStaffAssignmentDB.__table__.create(bind=engine, checkfirst=True)

    db = TestingSessionLocal()

    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


@pytest.fixture
def client(test_db):
    app = FastAPI()
    app.include_router(businesses.router)

    def override_get_db():
        yield test_db

    def override_get_current_user():
        return {
            "sub": "test-user-123",
            "email": "test@example.com",
            "role": "authenticated",
        }

    app.dependency_overrides[businesses.get_db] = override_get_db
    app.dependency_overrides[get_current_user] = override_get_current_user

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


# ------------------------------------------------------------
# Shared helpers for the team / alerts / schedules / webhooks tests
# ------------------------------------------------------------

from app.feature_models import (  # noqa: E402,F401  (registers tables)
    AlertEventDB,
    AlertRuleDB,
    BusinessInviteDB,
    InboundWebhookEventDB,
    ReportScheduleDB,
    WebhookEndpointDB,
    AgencyStaffDB,
    AgencyStaffInviteDB,
    AgencyStaffAssignmentDB,
)
from app.saas_models import BusinessDB, BusinessMembershipDB, StoreDB  # noqa: E402
from app.tenant_access import get_db_session  # noqa: E402


@pytest.fixture
def make_client(test_db):
    """Build a TestClient for the given routers; the caller can switch users."""

    created = []

    def _make(*routers, user=None):
        app = FastAPI()

        for router in routers:
            app.include_router(router)

        current = dict(
            user
            or {
                "sub": "owner-1",
                "email": "owner@example.com",
                "role": "authenticated",
            }
        )

        def override_db():
            yield test_db

        app.dependency_overrides[get_db_session] = override_db
        app.dependency_overrides[get_current_user] = lambda: current

        client = TestClient(app)
        client.current_user = current
        created.append(client)
        return client

    yield _make

    for client in created:
        client.close()


@pytest.fixture
def seed_business(test_db):
    """Create a business with an owner plus extra members {user_id: role}."""

    def _seed(members=None, owner="owner-1"):
        business = BusinessDB(
            name="Seed Business",
            created_by=owner,
            currency="USD",
            timezone="UTC",
            is_active=True,
        )
        test_db.add(business)
        test_db.flush()

        test_db.add(
            BusinessMembershipDB(
                business_id=business.id, user_id=owner, role="owner"
            )
        )

        for user_id, role in (members or {}).items():
            test_db.add(
                BusinessMembershipDB(
                    business_id=business.id, user_id=user_id, role=role
                )
            )

        test_db.commit()
        return business

    return _seed


@pytest.fixture
def seed_store(test_db):
    def _seed(business_id, name="Main Store", domain="shop.example.myshopify.com"):
        store = StoreDB(
            business_id=business_id,
            name=name,
            platform="shopify",
            external_store_id=f"ext-{business_id}-{name}",
            domain=domain,
            is_active=True,
        )
        test_db.add(store)
        test_db.commit()
        test_db.refresh(store)
        return store

    return _seed
