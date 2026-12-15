import asyncio

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.security import RateLimitMiddleware


def _app(api_limit=3, auth_limit=2):
    app = FastAPI()
    app.add_middleware(
        RateLimitMiddleware,
        requests_per_minute=api_limit,
        auth_requests_per_minute=auth_limit,
        window_seconds=60,
        max_tracked_clients=10,
    )

    @app.get("/api/data")
    async def data():
        return {"ok": True}

    @app.get("/auth/me")
    async def auth():
        return {"ok": True}

    return app


def test_api_limit_returns_429_and_retry_headers():
    with TestClient(_app(api_limit=2)) as client:
        assert client.get("/api/data").status_code == 200
        assert client.get("/api/data").status_code == 200
        response = client.get("/api/data")
    assert response.status_code == 429
    assert response.json()["detail"] == "Too many requests. Please retry later."
    assert int(response.headers["retry-after"]) >= 1
    assert response.headers["x-ratelimit-remaining"] == "0"


def test_auth_routes_have_a_separate_stricter_limit():
    with TestClient(_app(api_limit=20, auth_limit=1)) as client:
        assert client.get("/api/data").status_code == 200
        assert client.get("/auth/me").status_code == 200
        response = client.get("/auth/me")
    assert response.status_code == 429
    # API traffic has its own independent bucket.
    assert response.headers["x-ratelimit-limit"] == "1"


def test_forwarded_for_header_does_not_override_peer_identity():
    async def downstream(scope, receive, send):
        await send({"type": "http.response.start", "status": 200, "headers": []})
        await send({"type": "http.response.body", "body": b"ok"})

    middleware = RateLimitMiddleware(downstream, requests_per_minute=1, auth_requests_per_minute=1)
    async def invoke(forwarded):
        sent = []
        async def receive():
            return {"type": "http.request", "body": b"", "more_body": False}
        async def send(message):
            sent.append(message)
        scope = {
            "type": "http", "method": "GET", "path": "/api/data",
            "headers": [(b"x-forwarded-for", forwarded)],
            "client": ("198.51.100.10", 12345),
        }
        await middleware(scope, receive, send)
        return sent[0]["status"]

    assert asyncio.run(invoke(b"203.0.113.1")) == 200
    assert asyncio.run(invoke(b"203.0.113.2")) == 429


def test_rate_limit_state_is_bounded():
    async def downstream(scope, receive, send):
        await send({"type": "http.response.start", "status": 200, "headers": []})
        await send({"type": "http.response.body", "body": b"ok"})

    middleware = RateLimitMiddleware(downstream, max_tracked_clients=2)
    async def invoke(peer):
        sent = []
        async def receive():
            return {"type": "http.request", "body": b"", "more_body": False}
        async def send(message):
            sent.append(message)
        await middleware(
            {"type": "http", "method": "GET", "path": "/api/data", "headers": [], "client": (peer, 1)},
            receive, send,
        )
    asyncio.run(invoke("192.0.2.1"))
    asyncio.run(invoke("192.0.2.2"))
    asyncio.run(invoke("192.0.2.3"))
    assert len(middleware._events) <= 2
