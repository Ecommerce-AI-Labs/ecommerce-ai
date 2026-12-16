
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

SUPPORTED_ASYMMETRIC_ALGORITHMS = {"RS256", "ES256"}
SUPPORTED_ALGORITHMS = SUPPORTED_ASYMMETRIC_ALGORITHMS | {"HS256"}

SUPABASE_AUDIENCE = "authenticated"


def _unauthorized() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired access token",
        headers={"WWW-Authenticate": "Bearer"},
    )


def _configuration_error(message: str) -> RuntimeError:
    return RuntimeError(f"Authentication configuration error: {message}")


def _get_issuer() -> str:
    if not settings.supabase_url:
        raise _configuration_error(
            "SUPABASE_URL must be configured"
        )

    return f"{settings.supabase_url.rstrip('/')}/auth/v1"


@lru_cache(maxsize=1)
def _jwks_client() -> PyJWKClient:
    if not settings.supabase_jwks_url:
        raise _configuration_error(
            "SUPABASE_JWKS_URL or SUPABASE_URL must be configured"
        )

    return PyJWKClient(
        settings.supabase_jwks_url,
        cache_keys=True,
        lifespan=300,
    )


def decode_supabase_token(token: str) -> dict[str, Any]:
    """
    Verify a Supabase access token and return its claims.

    Asymmetric tokens are verified against the Supabase JWKS endpoint.
    HS256 is supported for projects still using the legacy JWT secret.
    """

    if not token:
        raise _unauthorized()

    try:
        header = jwt.get_unverified_header(token)
        algorithm = header.get("alg")

        if algorithm not in SUPPORTED_ALGORITHMS:
            raise _unauthorized()

        issuer = _get_issuer()

        if algorithm == "HS256":
            if not settings.supabase_jwt_secret:
                raise _configuration_error(
                    "SUPABASE_JWT_SECRET is not configured"
                )

            signing_key = settings.supabase_jwt_secret

        else:
            signing_key = (
                _jwks_client()
                .get_signing_key_from_jwt(token)
                .key
            )

        claims = jwt.decode(
            token,
            signing_key,
            algorithms=[algorithm],
            issuer=issuer,
            audience=SUPABASE_AUDIENCE,
            options={
                "require": ["exp", "sub", "iss", "aud"],
                "verify_signature": True,
                "verify_exp": True,
                "verify_iss": True,
                "verify_aud": True,
                "verify_nbf": True,
            },
        )

        subject = claims.get("sub")

        if not isinstance(subject, str) or not subject.strip():
            raise _unauthorized()

        if claims.get("role") == "anon":
            raise _unauthorized()

        return claims

    except HTTPException:
        raise

    except RuntimeError:
        # Do not hide a missing server-side authentication setting.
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
    """
    Require a global Supabase application role.

    This is separate from business membership permissions.
    """

    allowed = set(allowed_roles)

    if not allowed:
        raise ValueError("At least one role must be provided")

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
