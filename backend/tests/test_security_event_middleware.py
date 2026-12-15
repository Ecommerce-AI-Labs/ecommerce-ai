import asyncio
import logging

from app.security import SecurityEventLoggingMiddleware


def _run(app, headers=None, path="/api/test?secret=do-not-log"):
    messages = []
    async def receive():
        return {"type": "http.request", "body": b"password=never-log", "more_body": False}
    async def send(message):
        messages.append(message)
    scope = {
        "type": "http", "method": "POST", "path": path.split("?", 1)[0],
        "headers": headers or [], "query_string": b"secret=do-not-log",
    }
    asyncio.run(app(scope, receive, send))
    return messages


def test_security_rejection_emits_metadata_only_and_request_id(caplog):
    async def downstream(scope, receive, send):
        await send({"type": "http.response.start", "status": 401, "headers": []})
        await send({"type": "http.response.body", "body": b"{}"})
    middleware = SecurityEventLoggingMiddleware(downstream)
    with caplog.at_level(logging.WARNING, logger="agencygrid.security"):
        messages = _run(middleware)
    headers = dict(messages[0]["headers"])
    assert b"x-request-id" in headers
    assert len(headers[b"x-request-id"]) == 32
    assert "http.security_rejection" in caplog.text
    assert "do-not-log" not in caplog.text
    assert "password" not in caplog.text


def test_valid_correlation_id_is_preserved():
    async def downstream(scope, receive, send):
        await send({"type": "http.response.start", "status": 200, "headers": []})
        await send({"type": "http.response.body", "body": b"{}"})
    messages = _run(SecurityEventLoggingMiddleware(downstream), [(b"x-request-id", b"request-123456")])
    assert dict(messages[0]["headers"])[b"x-request-id"] == b"request-123456"


def test_invalid_correlation_id_is_replaced():
    async def downstream(scope, receive, send):
        await send({"type": "http.response.start", "status": 200, "headers": []})
        await send({"type": "http.response.body", "body": b"{}"})
    messages = _run(SecurityEventLoggingMiddleware(downstream), [(b"x-request-id", b"bad id\r\n")])
    value = dict(messages[0]["headers"])[b"x-request-id"]
    assert value != b"bad id\r\n"
    assert len(value) == 32
