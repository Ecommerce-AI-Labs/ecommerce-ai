
from __future__ import annotations

from functools import lru_cache
from collections import deque
from typing import Any
import logging
import re
import time
import uuid
import threading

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

    # Bound parser work and memory use for attacker-controlled Authorization headers.
    if not isinstance(token, str) or not token or len(token) > 16_384:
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
        # Supabase's top-level `role` is normally the Postgres/API role
        # (for example, "authenticated"), not an application privilege.
        # Only server-controlled app_metadata may grant global app roles;
        # user_metadata is user-editable and must never grant privileges.
        app_metadata = user.get("app_metadata")
        if not isinstance(app_metadata, dict):
            app_metadata = {}

        role = app_metadata.get("role")

        if role not in allowed:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions",
            )

        return user

    return dependency



_security_logger = logging.getLogger("agencygrid.security")
_REQUEST_ID_RE = re.compile(r"^[A-Za-z0-9._-]{8,64}$")


class SecurityEventLoggingMiddleware:
    """Emit metadata-only security telemetry for anomalous HTTP outcomes.

    Never records request bodies, query strings, headers, credentials, or client IPs.
    Use a centralized log collector/alerting rule in production; this middleware is
    intentionally stateless and safe across multiple application workers.
    """

    def __init__(self, app, slow_request_seconds: float = 5.0):
        self.app = app
        self.slow_request_seconds = max(0.1, float(slow_request_seconds))

    async def __call__(self, scope, receive, send):
        if scope.get("type") != "http":
            await self.app(scope, receive, send)
            return

        headers = {key.lower(): value for key, value in scope.get("headers", [])}
        supplied = headers.get(b"x-request-id", b"").decode("ascii", "ignore")
        request_id = supplied if _REQUEST_ID_RE.fullmatch(supplied) else uuid.uuid4().hex
        started = time.perf_counter()
        status_code = 500
        path = str(scope.get("path", "/"))[:200]
        method = str(scope.get("method", "GET"))[:12]

        async def send_with_request_id(message):
            nonlocal status_code
            if message.get("type") == "http.response.start":
                status_code = int(message.get("status", 500))
                response_headers = list(message.get("headers", []))
                response_headers = [(k, v) for k, v in response_headers if k.lower() != b"x-request-id"]
                response_headers.append((b"x-request-id", request_id.encode("ascii")))
                message["headers"] = response_headers
            await send(message)

        try:
            await self.app(scope, receive, send_with_request_id)
        finally:
            duration_ms = round((time.perf_counter() - started) * 1000, 2)
            event = None
            level = logging.INFO
            if status_code in (401, 403, 429):
                event = "http.security_rejection"
                level = logging.WARNING
            elif status_code >= 500:
                event = "http.server_error"
                level = logging.ERROR
            elif duration_ms >= self.slow_request_seconds * 1000:
                event = "http.slow_request"
                level = logging.WARNING
            if event:
                _security_logger.log(
                    level, event, extra={
                        "security_event": event, "request_id": request_id,
                        "http_method": method, "http_path": path,
                        "http_status": status_code, "duration_ms": duration_ms,
                    },
                )


class RateLimitMiddleware:
    """Bound request rates per direct peer address without trusting forwarded headers.

    This process-local limiter is a safety net for a single worker. Multi-worker and
    multi-region deployments must enforce equivalent limits at a shared gateway or
    Redis-backed edge; client-supplied X-Forwarded-For is intentionally ignored.
    """

    def __init__(
        self, app, requests_per_minute: int = 300,
        auth_requests_per_minute: int = 10, window_seconds: int = 60,
        max_tracked_clients: int = 20_000,
    ):
        if min(requests_per_minute, auth_requests_per_minute, window_seconds, max_tracked_clients) <= 0:
            raise ValueError("Rate limit settings must be positive")
        self.app = app
        self.requests_per_minute = int(requests_per_minute)
        self.auth_requests_per_minute = int(auth_requests_per_minute)
        self.window_seconds = int(window_seconds)
        self.max_tracked_clients = int(max_tracked_clients)
        self._events: dict[tuple[str, str], deque[float]] = {}
        self._lock = threading.Lock()

    async def __call__(self, scope, receive, send):
        if scope.get("type") != "http":
            await self.app(scope, receive, send)
            return

        client = scope.get("client")
        # Do not accept X-Forwarded-For here: it is spoofable unless a trusted proxy
        # has already normalized it. The edge should rate-limit using its own client IP.
        peer = str(client[0]) if client and client[0] else "unknown-peer"
        path = str(scope.get("path", "/"))
        bucket = "auth" if path == "/auth" or path.startswith("/auth/") else "api"
        limit = self.auth_requests_per_minute if bucket == "auth" else self.requests_per_minute
        now = time.monotonic()
        key = (peer, bucket)

        with self._lock:
            events = self._events.get(key)
            if events is None:
                if len(self._events) >= self.max_tracked_clients:
                    # Bounded cleanup: remove expired buckets, then evict the oldest key
                    # if an attacker is still churning source addresses.
                    cutoff = now - self.window_seconds
                    for old_key, old_events in list(self._events.items()):
                        while old_events and old_events[0] <= cutoff:
                            old_events.popleft()
                        if not old_events:
                            self._events.pop(old_key, None)
                    if len(self._events) >= self.max_tracked_clients:
                        self._events.pop(next(iter(self._events)))
                events = deque()
                self._events[key] = events

            cutoff = now - self.window_seconds
            while events and events[0] <= cutoff:
                events.popleft()
            allowed = len(events) < limit
            if allowed:
                events.append(now)
            remaining = max(0, limit - len(events))
            retry_after = max(1, int(self.window_seconds - (now - events[0]))) if not allowed and events else 1

        if not allowed:
            body = b'{"detail":"Too many requests. Please retry later."}'
            headers = [
                (b"content-type", b"application/json"),
                (b"content-length", str(len(body)).encode("ascii")),
                (b"retry-after", str(retry_after).encode("ascii")),
                (b"x-ratelimit-limit", str(limit).encode("ascii")),
                (b"x-ratelimit-remaining", b"0"),
            ]
            await send({"type": "http.response.start", "status": 429, "headers": headers})
            await send({"type": "http.response.body", "body": body})
            return

        async def send_with_rate_headers(message):
            if message.get("type") == "http.response.start":
                headers = list(message.get("headers", []))
                headers.extend([
                    (b"x-ratelimit-limit", str(limit).encode("ascii")),
                    (b"x-ratelimit-remaining", str(remaining).encode("ascii")),
                ])
                message["headers"] = headers
            await send(message)

        await self.app(scope, receive, send_with_rate_headers)


class SecurityHeadersMiddleware:
    """Add baseline browser security headers to every API response."""

    def __init__(self, app, environment: str = "development"):
        self.app = app
        self.environment = environment

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        async def send_with_security_headers(message):
            if message["type"] == "http.response.start":
                headers = list(message.get("headers", []))
                existing = {key.lower() for key, _ in headers}
                defaults = {
                    b"x-content-type-options": b"nosniff",
                    b"x-frame-options": b"DENY",
                    b"referrer-policy": b"strict-origin-when-cross-origin",
                    b"permissions-policy": b"camera=(), microphone=(), geolocation=()",
                    b"cross-origin-resource-policy": b"same-site",
                }
                if self.environment == "production":
                    defaults[b"strict-transport-security"] = b"max-age=31536000; includeSubDomains"
                for key, value in defaults.items():
                    if key not in existing:
                        headers.append((key, value))
                message["headers"] = headers
            await send(message)

        await self.app(scope, receive, send_with_security_headers)


class RequestBodyLimitMiddleware:
    """Enforce a bounded request body, including chunked bodies without Content-Length.

    Bodies are buffered only up to ``max_bytes`` and replayed to the downstream ASGI
    application. This prevents multipart/JSON parsers from consuming an unbounded
    streaming request before route-level validation runs.
    """

    def __init__(self, app, max_bytes: int):
        if max_bytes <= 0:
            raise ValueError("max_bytes must be positive")
        self.app = app
        self.max_bytes = max_bytes

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope.get("method", "GET").upper() not in {
            "POST", "PUT", "PATCH", "DELETE"
        }:
            await self.app(scope, receive, send)
            return

        headers = dict(scope.get("headers", []))
        raw_length = headers.get(b"content-length")
        if raw_length is not None:
            try:
                content_length = int(raw_length)
            except (TypeError, ValueError):
                content_length = self.max_bytes + 1
            if content_length < 0 or content_length > self.max_bytes:
                await self._reject(send)
                return

        buffered = []
        total = 0
        while True:
            message = await receive()
            if message["type"] == "http.disconnect":
                buffered.append(message)
                break
            if message["type"] != "http.request":
                buffered.append(message)
                break
            chunk = message.get("body", b"")
            total += len(chunk)
            if total > self.max_bytes:
                await self._reject(send)
                return
            buffered.append(message)
            if not message.get("more_body", False):
                break

        pending = deque(buffered)

        async def replay_receive():
            if pending:
                return pending.popleft()
            return await receive()

        await self.app(scope, replay_receive, send)

    @staticmethod
    async def _reject(send):
        body = b'{"detail":"Request body too large"}'
        await send({
            "type": "http.response.start",
            "status": 413,
            "headers": [
                (b"content-type", b"application/json"),
                (b"content-length", str(len(body)).encode()),
            ],
        })
        await send({"type": "http.response.body", "body": body})
