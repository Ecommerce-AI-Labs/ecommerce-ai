from __future__ import annotations

from typing import Any
from functools import lru_cache

import jwt
from jwt import PyJWKClient
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.config import settings

bearer_scheme = HTTPBearer(auto_error=False)


@lru_cache(maxsize=1)
def _jwks_client() -> PyJWKClient:
    if not settings.supabase_jwks_url:
        raise RuntimeError("SUPABASE_URL or SUPABASE_JWKS_URL is not configured")
    return PyJWKClient(settings.supabase_jwks_url, cache_keys=True)


def decode_supabase_token(token: str) -> dict[str, Any]:
    """Validate a Supabase access token using its configured signing key."""
    try:
        header = jwt.get_unverified_header(token)
        algorithm = header.get("alg")
        if algorithm not in {"RS256", "ES256", "HS256"}:
            raise ValueError("Unsupported JWT signing algorithm")

        if algorithm == "HS256":
            if not settings.supabase_jwt_secret:
                raise RuntimeError("SUPABASE_JWT_SECRET is not configured")
            signing_key = settings.supabase_jwt_secret
        else:
            signing_key = _jwks_client().get_signing_key_from_jwt(token).key

        options = {"verify_aud": False}
        claims = jwt.decode(
            token,
            signing_key,
            algorithms=[algorithm],
            options=options,
            issuer=f"{settings.supabase_url}/auth/v1" if settings.supabase_url else None,
        )
        if not claims.get("sub"):
            raise ValueError("Token has no subject")
        return claims
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired access token",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> dict[str, Any]:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return decode_supabase_token(credentials.credentials)


def require_role(*allowed_roles: str):
    def dependency(user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
        role = user.get("app_metadata", {}).get("role") or user.get("role")
        if role not in allowed_roles:
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        return user
    return dependency
