
from datetime import datetime, timedelta, timezone

import jwt
import pytest

from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

from app.config import settings
from app.routers.auth import router as auth_router
from app.security import (
    SUPABASE_AUDIENCE,
    decode_supabase_token,
    get_current_user,
    require_role,
)


TEST_SECRET = "test-secret-for-auth-tests-32-chars"


def make_token(**overrides):
    now = datetime.now(timezone.utc)

    payload = {
        "sub": "test-user-123",
        "iss": f"{settings.supabase_url.rstrip('/')}/auth/v1",
        "aud": SUPABASE_AUDIENCE,
        "exp": now + timedelta(minutes=5),
        "role": "authenticated",
    }

    payload.update(overrides)

    return jwt.encode(
        payload,
        TEST_SECRET,
        algorithm="HS256",
    )


@pytest.fixture
def auth_settings(monkeypatch):
    monkeypatch.setattr(
        settings,
        "supabase_url",
        "https://example.supabase.co",
    )
    monkeypatch.setattr(
        settings,
        "supabase_jwt_secret",
        TEST_SECRET,
    )


def test_valid_token_is_decoded(auth_settings):
    token = make_token()

    claims = decode_supabase_token(token)

    assert claims["sub"] == "test-user-123"
    assert claims["role"] == "authenticated"


def test_expired_token_is_rejected(auth_settings):
    expired = datetime.now(timezone.utc) - timedelta(minutes=5)

    token = make_token(exp=expired)

    with pytest.raises(HTTPException) as exc:
        decode_supabase_token(token)

    assert exc.value.status_code == 401


def test_wrong_issuer_is_rejected(auth_settings):
    token = make_token(
        iss="https://wrong.supabase.co/auth/v1"
    )

    with pytest.raises(HTTPException) as exc:
        decode_supabase_token(token)

    assert exc.value.status_code == 401


def test_wrong_audience_is_rejected(auth_settings):
    token = make_token(aud="wrong-audience")

    with pytest.raises(HTTPException) as exc:
        decode_supabase_token(token)

    assert exc.value.status_code == 401


def test_anonymous_role_is_rejected(auth_settings):
    token = make_token(role="anon")

    with pytest.raises(HTTPException) as exc:
        decode_supabase_token(token)

    assert exc.value.status_code == 401


def test_unsupported_algorithm_is_rejected(auth_settings):
    token = jwt.encode(
        {"sub": "test-user-123"},
        TEST_SECRET,
        algorithm="HS512",
    )

    with pytest.raises(HTTPException) as exc:
        decode_supabase_token(token)

    assert exc.value.status_code == 401


def test_missing_supabase_url_raises_configuration_error(
    monkeypatch,
):
    monkeypatch.setattr(settings, "supabase_url", "")

    # Create a structurally valid JWT so the configuration
    # check is reached before token verification.
    token = make_token()

    with pytest.raises(RuntimeError, match="SUPABASE_URL"):
        decode_supabase_token(token)


def test_missing_jwt_secret_raises_configuration_error(
    monkeypatch,
):
    monkeypatch.setattr(
        settings,
        "supabase_url",
        "https://example.supabase.co",
    )
    monkeypatch.setattr(
        settings,
        "supabase_jwt_secret",
        None,
    )

    token = make_token()

    with pytest.raises(RuntimeError, match="SUPABASE_JWT_SECRET"):
        decode_supabase_token(token)


def test_auth_me_returns_user_profile():
    app = FastAPI()
    app.include_router(auth_router)

    def override_user():
        return {
            "sub": "test-user-123",
            "email": "test@example.com",
            "role": "authenticated",
            "email_verified": True,
            "user_metadata": {
                "full_name": "Test User",
                "avatar_url": "https://example.com/avatar.png",
            },
            "app_metadata": {
                "role": "owner",
            },
        }

    app.dependency_overrides[get_current_user] = override_user

    with TestClient(app) as client:
        response = client.get("/auth/me")

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == "test-user-123"
    assert data["email"] == "test@example.com"
    assert data["role"] == "owner"
    assert data["email_verified"] is True
    assert data["user_metadata"]["full_name"] == "Test User"
    assert data["user_metadata"]["avatar_url"] == (
        "https://example.com/avatar.png"
    )


def test_auth_me_rejects_missing_token():
    app = FastAPI()
    app.include_router(auth_router)

    with TestClient(app) as client:
        response = client.get("/auth/me")

    assert response.status_code == 401


def test_oversized_access_token_is_rejected_before_jwt_parsing():
    with pytest.raises(HTTPException) as exc:
        decode_supabase_token("x" * 16_385)
    assert exc.value.status_code == 401


def test_global_role_requires_server_controlled_app_metadata():
    app = FastAPI()

    @app.get("/admin")
    def admin(user=__import__("fastapi").Depends(require_role("admin"))):
        return {"id": user["sub"]}

    app.dependency_overrides[get_current_user] = lambda: {
        "sub": "ordinary-user",
        "role": "admin",  # Supabase API role is not an app privilege.
        "user_metadata": {"role": "admin"},  # User-editable.
        "app_metadata": {},
    }

    with TestClient(app) as client:
        response = client.get("/admin")

    assert response.status_code == 403


def test_global_role_accepts_server_controlled_app_metadata():
    app = FastAPI()

    @app.get("/admin")
    def admin(user=__import__("fastapi").Depends(require_role("admin"))):
        return {"id": user["sub"]}

    app.dependency_overrides[get_current_user] = lambda: {
        "sub": "trusted-admin",
        "role": "authenticated",
        "app_metadata": {"role": "admin"},
    }

    with TestClient(app) as client:
        response = client.get("/admin")

    assert response.status_code == 200
    assert response.json() == {"id": "trusted-admin"}
