import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.security import RequestBodyLimitMiddleware, SecurityHeadersMiddleware


def make_app(max_bytes=1024, environment="development"):
    app = FastAPI()
    app.add_middleware(RequestBodyLimitMiddleware, max_bytes=max_bytes)
    app.add_middleware(SecurityHeadersMiddleware, environment=environment)

    @app.post("/echo")
    async def echo(payload: dict):
        return payload

    @app.get("/health")
    async def health():
        return {"status": "ok"}

    return app


def test_security_headers_are_added_to_responses():
    with TestClient(make_app()) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["x-frame-options"] == "DENY"
    assert response.headers["referrer-policy"] == "strict-origin-when-cross-origin"
    assert "camera=()" in response.headers["permissions-policy"]


def test_hsts_is_added_only_in_production():
    with TestClient(make_app(environment="production")) as client:
        response = client.get("/health")
    assert response.headers["strict-transport-security"].startswith("max-age=31536000")

    with TestClient(make_app(environment="development")) as client:
        response = client.get("/health")
    assert "strict-transport-security" not in response.headers


def test_oversized_request_is_rejected_before_handler():
    with TestClient(make_app(max_bytes=10)) as client:
        response = client.post("/echo", content=b'{"value":"this is too long"}', headers={"content-type": "application/json"})

    assert response.status_code == 413
    assert response.json()["detail"] == "Request body too large"


def test_request_within_limit_reaches_handler():
    with TestClient(make_app(max_bytes=100)) as client:
        response = client.post("/echo", json={"ok": True})

    assert response.status_code == 200
    assert response.json() == {"ok": True}


def test_chunked_request_without_content_length_is_limited():
    import asyncio

    async def downstream(scope, receive, send):
        # If the middleware calls this app, the request was not rejected early.
        await send({"type": "http.response.start", "status": 200, "headers": []})
        await send({"type": "http.response.body", "body": b"ok"})

    messages = [
        {"type": "http.request", "body": b"123456", "more_body": True},
        {"type": "http.request", "body": b"789012", "more_body": False},
    ]

    async def receive():
        return messages.pop(0)

    sent = []

    async def send(message):
        sent.append(message)

    app = RequestBodyLimitMiddleware(downstream, max_bytes=10)
    scope = {"type": "http", "method": "POST", "headers": []}
    asyncio.run(app(scope, receive, send))

    assert sent[0]["status"] == 413
    assert b"Request body too large" in sent[1]["body"]


def test_chunked_request_within_limit_is_replayed_to_application():
    import asyncio

    received = bytearray()

    async def downstream(scope, receive, send):
        while True:
            message = await receive()
            if message["type"] == "http.disconnect":
                break
            received.extend(message.get("body", b""))
            if not message.get("more_body", False):
                break
        await send({"type": "http.response.start", "status": 200, "headers": []})
        await send({"type": "http.response.body", "body": b"ok"})

    messages = [
        {"type": "http.request", "body": b"12345", "more_body": True},
        {"type": "http.request", "body": b"67890", "more_body": False},
    ]

    async def receive():
        if messages:
            return messages.pop(0)
        return {"type": "http.disconnect"}

    sent = []

    async def send(message):
        sent.append(message)

    app = RequestBodyLimitMiddleware(downstream, max_bytes=10)
    scope = {"type": "http", "method": "POST", "headers": []}
    asyncio.run(app(scope, receive, send))

    assert sent[0]["status"] == 200
    assert received == b"1234567890"
