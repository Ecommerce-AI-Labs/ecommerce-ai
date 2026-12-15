import base64
import hashlib
import hmac
import json
import socket

import httpx
import pytest
from cryptography.fernet import Fernet

from app.config import settings
from app.feature_models import InboundWebhookEventDB, WebhookEndpointDB
from app.routers import inbound_webhooks, webhook_endpoints
from app.saas_models import IntegrationConnectionDB, NotificationDB
from app.services import outbound_webhooks
from app.services.encryption import decrypt_secret
from app.services.netsafety import UnsafeURLError, validate_public_https_url


@pytest.fixture(autouse=True)
def encryption_key(monkeypatch):
    monkeypatch.setattr(
        settings, "encryption_key", Fernet.generate_key().decode()
    )


def _resolve_to(monkeypatch, *addresses):
    def fake(host, port, *args, **kwargs):
        return [
            (socket.AF_INET, socket.SOCK_STREAM, 6, "", (address, port))
            for address in addresses
        ]

    monkeypatch.setattr(socket, "getaddrinfo", fake)


# ------------------------------------------------------------
# SSRF guard
# ------------------------------------------------------------

@pytest.mark.parametrize(
    "url",
    [
        "http://example.com/hook",          # not https
        "https://user:pw@example.com/",     # credentials
        "https://example.com:8443/",        # non-default port
        "https:///nohost",
        "",
        "ftp://example.com",
    ],
)
def test_rejects_bad_urls(url, monkeypatch):
    _resolve_to(monkeypatch, "93.184.216.34")

    with pytest.raises(UnsafeURLError):
        validate_public_https_url(url)


@pytest.mark.parametrize(
    "address",
    [
        "127.0.0.1",
        "10.0.0.5",
        "192.168.1.10",
        "172.16.0.1",
        "169.254.169.254",  # cloud metadata
        "0.0.0.0",
    ],
)
def test_rejects_non_public_addresses(address, monkeypatch):
    _resolve_to(monkeypatch, address)

    with pytest.raises(UnsafeURLError):
        validate_public_https_url("https://internal.example.com/hook")


def test_rejects_if_any_resolved_address_is_private(monkeypatch):
    _resolve_to(monkeypatch, "93.184.216.34", "10.0.0.1")

    with pytest.raises(UnsafeURLError):
        validate_public_https_url("https://mixed.example.com/")


def test_accepts_public_https(monkeypatch):
    _resolve_to(monkeypatch, "93.184.216.34")

    assert (
        validate_public_https_url("https://hooks.example.com/a")
        == "https://hooks.example.com/a"
    )


# ------------------------------------------------------------
# endpoint management
# ------------------------------------------------------------

def _endpoints(make_client, user=None):
    return make_client(webhook_endpoints.router, user=user)


def test_create_endpoint_returns_secret_once(
    make_client, seed_business, test_db, monkeypatch
):
    _resolve_to(monkeypatch, "93.184.216.34")
    business = seed_business()
    client = _endpoints(make_client)
    base = f"/businesses/{business.id}/webhook-endpoints"

    created = client.post(
        base,
        json={
            "url": "https://hooks.example.com/in",
            "events": ["alert.triggered", "alert.triggered"],
        },
    )

    assert created.status_code == 201
    body = created.json()
    assert body["secret"].startswith("whsec_")
    assert body["events"] == ["alert.triggered"]

    stored = test_db.query(WebhookEndpointDB).one()
    assert stored.secret_encrypted != body["secret"]
    assert decrypt_secret(stored.secret_encrypted) == body["secret"]

    listing = client.get(base).json()["endpoints"][0]
    assert "secret" not in listing and "secret_encrypted" not in listing


def test_create_endpoint_rejects_unsafe_and_unknown(
    make_client, seed_business, monkeypatch
):
    business = seed_business()
    client = _endpoints(make_client)
    base = f"/businesses/{business.id}/webhook-endpoints"

    _resolve_to(monkeypatch, "169.254.169.254")
    assert client.post(
        base, json={"url": "https://metadata.example.com/", "events": ["alert.triggered"]}
    ).status_code == 422

    _resolve_to(monkeypatch, "93.184.216.34")
    assert client.post(
        base, json={"url": "https://hooks.example.com/", "events": ["order.deleted"]}
    ).status_code == 422
    assert client.post(
        base, json={"url": "https://hooks.example.com/", "events": []}
    ).status_code == 422


def test_endpoint_permissions(make_client, seed_business, monkeypatch):
    _resolve_to(monkeypatch, "93.184.216.34")
    business = seed_business(
        members={"admin-1": "admin", "manager-1": "manager", "viewer-1": "viewer"}
    )
    base = f"/businesses/{business.id}/webhook-endpoints"
    body = {"url": "https://hooks.example.com/", "events": ["alert.triggered"]}

    admin = _endpoints(make_client, {"sub": "admin-1", "email": "a@example.com"})
    assert admin.post(base, json=body).status_code == 201

    for user_id in ("manager-1", "viewer-1"):
        client = _endpoints(make_client, {"sub": user_id, "email": "x@example.com"})
        assert client.post(base, json=body).status_code == 403
        assert client.get(base).status_code == 403


def test_update_and_delete_endpoint(make_client, seed_business, test_db, monkeypatch):
    _resolve_to(monkeypatch, "93.184.216.34")
    business = seed_business()
    client = _endpoints(make_client)
    base = f"/businesses/{business.id}/webhook-endpoints"
    endpoint_id = client.post(
        base, json={"url": "https://hooks.example.com/", "events": ["alert.triggered"]}
    ).json()["id"]

    row = test_db.get(WebhookEndpointDB, endpoint_id)
    row.is_active = False
    row.consecutive_failures = 10
    test_db.commit()

    reenabled = client.patch(f"{base}/{endpoint_id}", json={"is_active": True}).json()
    assert reenabled["consecutive_failures"] == 0

    assert client.patch(
        f"{base}/{endpoint_id}", json={"events": ["nope"]}
    ).status_code == 422
    assert client.delete(f"{base}/{endpoint_id}").status_code == 200
    assert client.delete(f"{base}/{endpoint_id}").status_code == 404


def test_endpoint_limit(make_client, seed_business, monkeypatch):
    _resolve_to(monkeypatch, "93.184.216.34")
    business = seed_business()
    client = _endpoints(make_client)
    base = f"/businesses/{business.id}/webhook-endpoints"

    for i in range(webhook_endpoints.MAX_ENDPOINTS_PER_BUSINESS):
        assert client.post(
            base,
            json={"url": f"https://hooks.example.com/{i}", "events": ["alert.triggered"]},
        ).status_code == 201

    assert client.post(
        base, json={"url": "https://hooks.example.com/x", "events": ["alert.triggered"]}
    ).status_code == 409


# ------------------------------------------------------------
# outbound delivery
# ------------------------------------------------------------

class _Recorder:
    def __init__(self, status=200, error=None):
        self.status = status
        self.error = error
        self.calls = []

    def __call__(self, url, **kwargs):
        self.calls.append((url, kwargs))

        if self.error:
            raise self.error

        return httpx.Response(self.status)


def _make_endpoint(db, business_id, secret="whsec_test", **extra):
    from app.services.encryption import encrypt_secret

    endpoint = WebhookEndpointDB(
        business_id=business_id,
        url="https://hooks.example.com/in",
        secret_encrypted=encrypt_secret(secret),
        events=["alert.triggered"],
        is_active=True,
        created_by="owner-1",
        **extra,
    )
    db.add(endpoint)
    db.commit()
    db.refresh(endpoint)
    return endpoint


def test_delivery_is_signed_and_verifiable(
    seed_business, test_db, monkeypatch
):
    _resolve_to(monkeypatch, "93.184.216.34")
    recorder = _Recorder()
    monkeypatch.setattr(outbound_webhooks.httpx, "post", recorder)
    business = seed_business()
    endpoint = _make_endpoint(test_db, business.id, secret="whsec_abc")

    assert outbound_webhooks.deliver(endpoint, "alert.triggered", {"x": 1}) is True

    _, kwargs = recorder.calls[0]
    headers = kwargs["headers"]
    body = kwargs["content"]

    expected = hmac.new(
        b"whsec_abc",
        headers["X-Webhook-Timestamp"].encode() + b"." + body,
        hashlib.sha256,
    ).hexdigest()

    assert headers["X-Webhook-Signature"] == f"sha256={expected}"
    assert json.loads(body)["event"] == "alert.triggered"
    assert kwargs["follow_redirects"] is False
    assert endpoint.last_status_code == 200
    assert endpoint.consecutive_failures == 0


def test_failures_are_counted_and_endpoint_auto_disables(
    seed_business, test_db, monkeypatch
):
    _resolve_to(monkeypatch, "93.184.216.34")
    monkeypatch.setattr(outbound_webhooks.httpx, "post", _Recorder(status=500))
    business = seed_business()
    endpoint = _make_endpoint(test_db, business.id)

    for _ in range(outbound_webhooks.AUTO_DISABLE_AFTER_FAILURES):
        assert outbound_webhooks.deliver(endpoint, "alert.triggered", {}) is False

    assert endpoint.is_active is False
    assert endpoint.last_error == "HTTP 500"


def test_network_error_is_recorded_not_raised(
    seed_business, test_db, monkeypatch
):
    _resolve_to(monkeypatch, "93.184.216.34")
    monkeypatch.setattr(
        outbound_webhooks.httpx, "post", _Recorder(error=httpx.ConnectTimeout("t"))
    )
    business = seed_business()
    endpoint = _make_endpoint(test_db, business.id)

    assert outbound_webhooks.deliver(endpoint, "alert.triggered", {}) is False
    assert endpoint.last_error == "ConnectTimeout"


def test_delivery_revalidates_url_at_send_time(
    seed_business, test_db, monkeypatch
):
    """DNS may have changed to a private address since the endpoint was saved."""

    recorder = _Recorder()
    monkeypatch.setattr(outbound_webhooks.httpx, "post", recorder)
    _resolve_to(monkeypatch, "10.0.0.8")
    business = seed_business()
    endpoint = _make_endpoint(test_db, business.id)

    assert outbound_webhooks.deliver(endpoint, "alert.triggered", {}) is False
    assert recorder.calls == []


def test_dispatch_only_hits_subscribed_active_endpoints(
    seed_business, test_db, monkeypatch
):
    _resolve_to(monkeypatch, "93.184.216.34")
    recorder = _Recorder()
    monkeypatch.setattr(outbound_webhooks.httpx, "post", recorder)
    business = seed_business()
    other = seed_business(owner="owner-2")

    _make_endpoint(test_db, business.id)
    paused = _make_endpoint(test_db, business.id)
    paused.is_active = False
    unsubscribed = _make_endpoint(test_db, business.id)
    unsubscribed.events = ["report.completed"]
    _make_endpoint(test_db, other.id)
    test_db.commit()

    delivered = outbound_webhooks.dispatch_event(
        test_db, business.id, "alert.triggered", {}
    )

    assert delivered == 1
    assert len(recorder.calls) == 1


def test_test_endpoint_sends_ping(make_client, seed_business, test_db, monkeypatch):
    _resolve_to(monkeypatch, "93.184.216.34")
    recorder = _Recorder()
    monkeypatch.setattr(outbound_webhooks.httpx, "post", recorder)
    business = seed_business()
    endpoint = _make_endpoint(test_db, business.id)

    client = _endpoints(make_client)
    response = client.post(
        f"/businesses/{business.id}/webhook-endpoints/{endpoint.id}/test"
    )

    assert response.json() == {"delivered": True, "status_code": 200, "error": None}
    assert json.loads(recorder.calls[0][1]["content"])["event"] == "webhook.test"


# ------------------------------------------------------------
# inbound Shopify webhooks
# ------------------------------------------------------------

SECRET = "shpss_test_secret"
SHOP = "shop.example.myshopify.com"


def _sign(body: bytes, secret: str = SECRET) -> str:
    return base64.b64encode(
        hmac.new(secret.encode(), body, hashlib.sha256).digest()
    ).decode()


def _post(client, body=b'{"id": 1}', topic="orders/create", webhook_id="wh-1",
          shop=SHOP, signature=None):
    return client.post(
        "/webhooks/shopify",
        content=body,
        headers={
            "X-Shopify-Hmac-Sha256": signature if signature is not None else _sign(body),
            "X-Shopify-Topic": topic,
            "X-Shopify-Shop-Domain": shop,
            "X-Shopify-Webhook-Id": webhook_id,
            "Content-Type": "application/json",
        },
    )


@pytest.fixture
def shopify_client(make_client, monkeypatch):
    monkeypatch.setattr(settings, "shopify_webhook_secret", SECRET)
    return make_client(inbound_webhooks.router)


def test_shopify_webhook_not_configured(make_client, monkeypatch):
    monkeypatch.setattr(settings, "shopify_webhook_secret", None)
    client = make_client(inbound_webhooks.router)

    assert _post(client).status_code == 503


def test_shopify_rejects_bad_signature(shopify_client, seed_business, seed_store, test_db):
    store = seed_store(seed_business().id, domain=SHOP)

    for signature in ("", "bogus", _sign(b'{"id": 1}', "wrong-secret")):
        assert _post(shopify_client, signature=signature).status_code == 401

    assert test_db.query(InboundWebhookEventDB).count() == 0
    assert store.id


def test_shopify_signature_covers_the_body(shopify_client, seed_business, seed_store):
    seed_store(seed_business().id, domain=SHOP)
    signature = _sign(b'{"id": 1}')

    # Valid signature for a different body must fail.
    assert _post(shopify_client, body=b'{"id": 2}', signature=signature).status_code == 401


def test_shopify_requires_headers(shopify_client, seed_business, seed_store):
    seed_store(seed_business().id, domain=SHOP)
    body = b"{}"

    response = shopify_client.post(
        "/webhooks/shopify",
        content=body,
        headers={"X-Shopify-Hmac-Sha256": _sign(body)},
    )

    assert response.status_code == 400


def test_shopify_unknown_shop_is_acknowledged(shopify_client, test_db):
    response = _post(shopify_client, shop="unknown.myshopify.com")

    assert response.status_code == 200
    assert response.json() == {"status": "ignored"}
    assert test_db.query(InboundWebhookEventDB).count() == 0


def test_shopify_records_event_and_dedupes(shopify_client, seed_business, seed_store, test_db):
    seed_store(seed_business().id, domain=SHOP)

    first = _post(shopify_client, webhook_id="same")
    again = _post(shopify_client, webhook_id="same")

    assert first.json()["status"] == "processed"
    assert again.json() == {"status": "duplicate"}
    assert test_db.query(InboundWebhookEventDB).count() == 1


def test_shop_domain_match_is_case_insensitive(shopify_client, seed_business, seed_store):
    seed_store(seed_business().id, domain=SHOP)

    assert _post(shopify_client, shop=SHOP.upper()).json()["status"] == "processed"


def test_app_uninstalled_disconnects_and_notifies(
    shopify_client, seed_business, seed_store, test_db
):
    business = seed_business(members={"viewer-1": "viewer"})
    store = seed_store(business.id, domain=SHOP)
    test_db.add(
        IntegrationConnectionDB(
            store_id=store.id,
            provider="shopify",
            credentials_encrypted="secret-token",
            status="connected",
            scopes=[],
        )
    )
    test_db.commit()

    response = _post(shopify_client, topic="app/uninstalled")

    assert response.json()["status"] == "processed"

    connection = test_db.query(IntegrationConnectionDB).one()
    test_db.refresh(connection)
    assert connection.status == "disconnected"
    assert connection.credentials_encrypted is None

    notified = {n.user_id for n in test_db.query(NotificationDB).all()}
    assert notified == {"owner-1"}


def test_privacy_topics_notify_admins(shopify_client, seed_business, seed_store, test_db):
    seed_store(seed_business().id, domain=SHOP)

    _post(shopify_client, topic="customers/redact", webhook_id="p1")

    notification = test_db.query(NotificationDB).one()
    assert notification.category == "privacy"


def test_commerce_webhook_creates_safe_activity_notifications(
    shopify_client, seed_business, seed_store, test_db
):
    business = seed_business(members={"manager-1": "manager", "viewer-1": "viewer"})
    seed_store(business.id, domain=SHOP)

    response = _post(
        shopify_client,
        body=b'{"id":987,"email":"customer@example.com","total_price":"42.00"}',
        topic="orders/create",
        webhook_id="order-event-1",
    )

    assert response.json()["status"] == "processed"
    rows = test_db.query(NotificationDB).filter_by(business_id=business.id).all()
    assert {row.user_id for row in rows} == {"owner-1", "manager-1"}
    assert all("customer@example.com" not in row.message for row in rows)
    assert all(row.metadata_json["topic"] == "orders/create" for row in rows)
