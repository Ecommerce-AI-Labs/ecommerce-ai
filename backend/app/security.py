from __future__ import annotations

from functools import lru_cache
from typing import Any

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import (
    HTTPAuthorizationCredentials,
    HTTPBearer,
)
from jwt import PyJWKClient

from app.config import settings


bearer_scheme = HTTPBearer(auto_error=False)

SUPPORTED_ALGORITHMS = {"RS256", "ES256", "HS256"}


def _unauthorized() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired access token",
        headers={"WWW-Authenticate": "Bearer"},
    )


@lru_cache(maxsize=1)
def _jwks_client() -> PyJWKClient:
    if not settings.supabase_jwks_url:
        raise RuntimeError(
            "SUPABASE_URL or SUPABASE_JWKS_URL must be configured"
        )

    return PyJWKClient(
        settings.supabase_jwks_url,
        cache_keys=True,
    )


def decode_supabase_token(token: str) -> dict[str, Any]:
    try:
        if not token:
            raise _unauthorized()

        header = jwt.get_unverified_header(token)
        algorithm = header.get("alg")

        if algorithm not in SUPPORTED_ALGORITHMS:
            raise _unauthorized()

        if algorithm == "HS256":
            if not settings.supabase_jwt_secret:
                raise RuntimeError(
                    "SUPABASE_JWT_SECRET is not configured"
                )

            signing_key = settings.supabase_jwt_secret

        else:
            signing_key = (
                _jwks_client()
                .get_signing_key_from_jwt(token)
                .key
            )

        issuer = (
            f"{settings.supabase_url}/auth/v1"
            if settings.supabase_url
            else None
        )

        decode_options: dict[str, Any] = {
            "require": ["exp", "sub"],
            "verify_aud": False,
        }

        claims = jwt.decode(
            token,
            signing_key,
            algorithms=[algorithm],
            issuer=issuer,
            options=decode_options,
        )

        subject = claims.get("sub")

        if not isinstance(subject, str) or not subject.strip():
            raise _unauthorized()

        return claims

    except HTTPException:
        raise

    except Exception as exc:
        raise _unauthorized() from exc


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(
        bearer_scheme
    ),
) -> dict[str, Any]:

    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Bearer authentication required",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return decode_supabase_token(credentials.credentials)


def require_role(*allowed_roles: str):
    allowed = set(allowed_roles)

    def dependency(
        user: dict[str, Any] = Depends(get_current_user),
    ) -> dict[str, Any]:

        app_metadata = user.get("app_metadata") or {}

        role = (
            app_metadata.get("role")
            or user.get("role")
        )

        if role not in allowed:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions",
            )

        return user

    return dependency