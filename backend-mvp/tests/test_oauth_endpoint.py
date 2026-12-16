
import json
from datetime import datetime, timedelta
from urllib.parse import parse_qs, urlparse

import pytest
from cryptography.fernet import Fernet
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.config import settings
from app.tenant_access import get_db_session
from app.oauth_models import OAuthStateDB
from app.routers import oauth
from app.saas_models import (
    BusinessDB,
    BusinessMembershipDB,
    IntegrationConnectionDB,
    StoreDB,
)
from app.security import get_current_user
from app.services.encryption import decrypt_secret


TEST_USER = {
    "sub": "oauth-test-user",
    "email": "oauth-test@example.com",
    "role": "authenticated",
}


@pytest.fixture
def oauth_client(test_db, monkeypatch):
    app = FastAPI()
    app.include_router(oauth.router)

    def override_get_db():
        yield test_db

    app.dependency_overrides[oauth.get_db] = override_get_db
    app.dependency_overrides[get_db_session] = override_get_db
    app.dependency_overrides[get_current_user] = lambda: TEST_USER

    encryption_key = Fernet.generate_key().decode("utf-8")

    monkeypatch.setattr(
        settings,
        "encryption_key",
        encryption_key,
    )

    with TestClient(app) as client:
        yield client

    app.dependency_overrides.clear()


@pytest.fixture
def oauth_store(test_db):
    business = BusinessDB(
        name="OAuth Test Business",
        created_by=TEST_USER["sub"],
    )
    test_db.add(business)
    test_db.flush()

    membership = BusinessMembershipDB(
        business_id=business.id,
        user_id=TEST_USER["sub"],
        role="owner",
    )
    test_db.add(membership)

    store = StoreDB(
        business_id=business.id,
        name="OAuth Test Store",
        platform="shopify",
        external_store_id="oauth-test-store",
        domain="oauth-test.myshopify.com",
    )
    test_db.add(store)
    test_db.commit()
    test_db.refresh(store)

    return store


def configure_google_oauth(monkeypatch):
    monkeypatch.setenv(
        "GOOGLE_ANALYTICS_CLIENT_ID",
        "test-client-id",
    )
    monkeypatch.setenv(
        "GOOGLE_ANALYTICS_CLIENT_SECRET",
        "test-client-secret",
    )
    monkeypatch.setenv(
        "GOOGLE_ANALYTICS_REDIRECT_URI",
        "https://example.com/oauth/callback",
    )


def create_oauth_state(test_db, store, state="test-oauth-state-123456"):
    pending = OAuthStateDB(
        state=state,
        provider="google_analytics",
        store_id=store.id,
        business_id=store.business_id,
        user_id=TEST_USER["sub"],
        client_id="test-client-id",
        redirect_uri="https://example.com/oauth/callback",
        expires_at=datetime.utcnow() + timedelta(minutes=10),
    )

    test_db.add(pending)
    test_db.commit()

    return state


def test_oauth_authorize_requires_authentication(
    test_db,
    monkeypatch,
):
    app = FastAPI()
    app.include_router(oauth.router)

    def override_get_db():
        yield test_db

    app.dependency_overrides[oauth.get_db] = override_get_db
    app.dependency_overrides[get_db_session] = override_get_db

    with TestClient(app) as client:
        response = client.get(
            "/oauth/google_analytics/authorize",
            params={"store_id": 1},
        )

    assert response.status_code == 401

    app.dependency_overrides.clear()


def test_oauth_authorize_successfully(
    oauth_client,
    oauth_store,
    test_db,
    monkeypatch,
):
    configure_google_oauth(monkeypatch)

    response = oauth_client.get(
        "/oauth/google_analytics/authorize",
        params={"store_id": oauth_store.id},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["expires_in_seconds"] == 600
    assert "authorization_url" in data

    parsed_url = urlparse(data["authorization_url"])
    query = parse_qs(parsed_url.query)

    assert query["client_id"] == ["test-client-id"]
    assert query["response_type"] == ["code"]
    assert query["state"]

    saved_state = (
        test_db.query(OAuthStateDB)
        .filter_by(provider="google_analytics")
        .first()
    )

    assert saved_state is not None
    assert saved_state.store_id == oauth_store.id
    assert saved_state.user_id == TEST_USER["sub"]


def test_oauth_rejects_unsupported_provider(oauth_client):
    response = oauth_client.get(
        "/oauth/unsupported/authorize",
        params={"store_id": 1},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "OAuth provider not supported"


def test_oauth_rejects_missing_provider_credentials(
    oauth_client,
    oauth_store,
    monkeypatch,
):
    monkeypatch.delenv(
        "GOOGLE_ANALYTICS_CLIENT_ID",
        raising=False,
    )
    monkeypatch.delenv(
        "GOOGLE_ANALYTICS_CLIENT_SECRET",
        raising=False,
    )
    monkeypatch.delenv(
        "GOOGLE_ANALYTICS_REDIRECT_URI",
        raising=False,
    )

    response = oauth_client.get(
        "/oauth/google_analytics/authorize",
        params={"store_id": oauth_store.id},
    )

    assert response.status_code == 503


def test_oauth_viewer_cannot_authorize(
    oauth_client,
    oauth_store,
    test_db,
    monkeypatch,
):
    configure_google_oauth(monkeypatch)

    membership = (
        test_db.query(BusinessMembershipDB)
        .filter_by(
            business_id=oauth_store.business_id,
            user_id=TEST_USER["sub"],
        )
        .first()
    )

    membership.role = "viewer"
    test_db.commit()

    response = oauth_client.get(
        "/oauth/google_analytics/authorize",
        params={"store_id": oauth_store.id},
    )

    assert response.status_code == 403


def test_oauth_callback_rejects_invalid_state(oauth_client):
    response = oauth_client.get(
        "/oauth/google_analytics/callback",
        params={
            "code": "test-code",
            "state": "invalid-oauth-state-12345",
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid or expired OAuth state"


def test_oauth_callback_rejects_expired_state(
    oauth_client,
    oauth_store,
    test_db,
):
    state = create_oauth_state(test_db, oauth_store)

    pending = (
        test_db.query(OAuthStateDB)
        .filter_by(state=state)
        .first()
    )
    pending.expires_at = datetime.utcnow() - timedelta(minutes=1)
    test_db.commit()

    response = oauth_client.get(
        "/oauth/google_analytics/callback",
        params={
            "code": "test-code",
            "state": state,
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "OAuth state expired"

    assert (
        test_db.query(OAuthStateDB)
        .filter_by(state=state)
        .first()
        is None
    )


def test_oauth_callback_saves_encrypted_tokens(
    oauth_client,
    oauth_store,
    test_db,
    monkeypatch,
):
    configure_google_oauth(monkeypatch)

    state = create_oauth_state(test_db, oauth_store)

    async def mock_exchange_code(**kwargs):
        assert kwargs["provider"] == "google_analytics"
        assert kwargs["code"] == "test-auth-code"
        assert kwargs["client_id"] == "test-client-id"

        return {
            "access_token": "test-access-token",
            "refresh_token": "test-refresh-token",
            "scope": "analytics.readonly",
            "token_type": "Bearer",
        }

    monkeypatch.setattr(
        oauth,
        "exchange_code",
        mock_exchange_code,
    )

    response = oauth_client.get(
        "/oauth/google_analytics/callback",
        params={
            "code": "test-auth-code",
            "state": state,
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "connected"
    assert data["provider"] == "google_analytics"
    assert data["store_id"] == oauth_store.id

    connection = (
        test_db.query(IntegrationConnectionDB)
        .filter_by(
            store_id=oauth_store.id,
            provider="google_analytics",
        )
        .first()
    )

    assert connection is not None
    assert connection.status == "connected"

    decrypted = json.loads(
        decrypt_secret(connection.credentials_encrypted)
    )

    assert decrypted["access_token"] == "test-access-token"
    assert decrypted["refresh_token"] == "test-refresh-token"

    # The state must be consumed after callback processing.
    assert (
        test_db.query(OAuthStateDB)
        .filter_by(state=state)
        .first()
        is None
    )


def test_oauth_callback_handles_token_exchange_failure(
    oauth_client,
    oauth_store,
    test_db,
    monkeypatch,
):
    configure_google_oauth(monkeypatch)

    state = create_oauth_state(test_db, oauth_store)

    async def mock_exchange_code(**kwargs):
        raise RuntimeError("Simulated provider failure")

    monkeypatch.setattr(
        oauth,
        "exchange_code",
        mock_exchange_code,
    )

    response = oauth_client.get(
        "/oauth/google_analytics/callback",
        params={
            "code": "test-auth-code",
            "state": state,
        },
    )

    assert response.status_code == 502
    assert response.json()["detail"] == "OAuth token exchange failed"
