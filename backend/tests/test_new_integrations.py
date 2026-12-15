import asyncio
import json
import socket

import httpx
import pytest
from cryptography.fernet import Fernet

from app.config import settings
from app.integrations import klaviyo, woocommerce
from app.integrations.registry import PROVIDERS, missing_credentials
from app.routers import integrations
from app.saas_models import IntegrationConnectionDB
from app.services.encryption import decrypt_secret

WOO = {
    "store_url": "https://shop.example.com",
    "consumer_key": "ck_123",
    "consumer_secret": "cs_456",
}


@pytest.fixture(autouse=True)
def _env(monkeypatch):
    monkeypatch.setattr(settings, "encryption_key", Fernet.generate_key().decode())

    def public(host, port, *args, **kwargs):
        return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("93.184.216.34", port))]

    monkeypatch.setattr(socket, "getaddrinfo", public)


@pytest.fixture
def client(make_client, test_db):
    c = make_client(integrations.router)

    def override():
        yield test_db

    c.app.dependency_overrides[integrations.get_db] = override
    return c


@pytest.fixture
def store(seed_business, seed_store):
    business = seed_business(members={"viewer-1": "viewer", "manager-1": "manager"})
    return seed_store(business.id)


def _mock_http(monkeypatch, module, handler):
    real = httpx.AsyncClient

    def factory(*args, **kwargs):
        kwargs["transport"] = httpx.MockTransport(handler)
        return real(*args, **kwargs)

    monkeypatch.setattr(module.httpx, "AsyncClient", factory)


def _save(client, store_id, provider, credentials):
    return client.post(
        "/integrations/connections",
        json={"store_id": store_id, "provider": provider, "credentials": credentials},
    )


# ------------------------------------------------------------
# catalog and saving
# ------------------------------------------------------------

def test_provider_catalog(client):
    providers = {p["provider"]: p for p in client.get("/integrations/providers").json()["providers"]}

    assert {"woocommerce", "klaviyo", "shopify"} <= set(providers)
    assert providers["woocommerce"]["required_credentials"] == [
        "store_url",
        "consumer_key",
        "consumer_secret",
    ]
    assert set(providers) == set(PROVIDERS)


def test_catalog_requires_auth(client):
    from app.security import get_current_user

    client.app.dependency_overrides.pop(get_current_user)
    assert client.get("/integrations/providers").status_code == 401


def test_missing_credentials_helper():
    assert missing_credentials("klaviyo", {"api_key": "  "}) == ["api_key"]
    assert missing_credentials("klaviyo", {"api_key": "pk_1"}) == []
    assert missing_credentials("shopify", {}) == []
    assert missing_credentials("woocommerce", {"store_url": "x"}) == [
        "consumer_key",
        "consumer_secret",
    ]


def test_save_new_providers_encrypts_credentials(client, store, test_db):
    assert _save(client, store.id, "woocommerce", WOO).status_code == 201
    assert _save(client, store.id, "klaviyo", {"api_key": "pk_secret"}).status_code == 201

    rows = {r.provider: r for r in test_db.query(IntegrationConnectionDB)}
    assert json.loads(decrypt_secret(rows["woocommerce"].credentials_encrypted)) == WOO
    assert "pk_secret" not in rows["klaviyo"].credentials_encrypted


def test_save_requires_provider_fields(client, store):
    response = _save(client, store.id, "woocommerce", {"store_url": WOO["store_url"]})

    assert response.status_code == 422
    assert "consumer_key" in response.json()["detail"]
    assert _save(client, store.id, "klaviyo", {"api_key": ""}).status_code == 422


@pytest.mark.parametrize(
    "url",
    ["http://shop.example.com", "https://127.0.0.1", "https://shop.example.com:9000"],
)
def test_woocommerce_store_url_must_be_safe(client, store, url):
    response = _save(client, store.id, "woocommerce", {**WOO, "store_url": url})

    assert response.status_code == 422
    assert "store_url" in response.json()["detail"]


def test_existing_providers_unchanged(client, store):
    assert _save(client, store.id, "shopify", {"access_token": "x"}).status_code == 201
    assert _save(client, store.id, "nonsense", {"a": "b"}).status_code == 422


# ------------------------------------------------------------
# connection test endpoint
# ------------------------------------------------------------

def _test(client, store_id, provider):
    return client.post(f"/integrations/connections/{store_id}/{provider}/test")


def test_connection_test_success_marks_connected(client, store, test_db, monkeypatch):
    _save(client, store.id, "klaviyo", {"api_key": "pk_live"})
    seen = {}

    def handler(request):
        seen["auth"] = request.headers["authorization"]
        seen["revision"] = request.headers["revision"]
        return httpx.Response(200, json={"data": []})

    _mock_http(monkeypatch, klaviyo, handler)

    response = _test(client, store.id, "klaviyo")

    assert response.json() == {
        "provider": "klaviyo",
        "ok": True,
        "status": "connected",
        "error": None,
    }
    assert seen["auth"] == "Klaviyo-API-Key pk_live"
    assert seen["revision"] == klaviyo.KlaviyoClient.REVISION


def test_connection_test_woocommerce_uses_basic_auth(client, store, monkeypatch):
    _save(client, store.id, "woocommerce", WOO)
    seen = {}

    def handler(request):
        seen["url"] = str(request.url)
        seen["auth"] = request.headers["authorization"]
        return httpx.Response(200, json=[])

    _mock_http(monkeypatch, woocommerce, handler)

    assert _test(client, store.id, "woocommerce").json()["ok"] is True
    assert seen["url"].startswith("https://shop.example.com/wp-json/wc/v3/orders")
    assert seen["auth"].startswith("Basic ")


def test_connection_test_auth_failure_is_recorded_without_leaking(
    client, store, test_db, monkeypatch
):
    _save(client, store.id, "klaviyo", {"api_key": "pk_bad"})
    _mock_http(monkeypatch, klaviyo, lambda r: httpx.Response(401, json={"e": "pk_bad"}))

    body = _test(client, store.id, "klaviyo").json()

    assert body["ok"] is False
    assert body["status"] == "error"
    assert "pk_bad" not in json.dumps(body)

    row = test_db.query(IntegrationConnectionDB).one()
    test_db.refresh(row)
    assert row.status == "error"
    assert "Authentication failed" in row.last_error


def test_connection_test_network_failure(client, store, monkeypatch):
    _save(client, store.id, "klaviyo", {"api_key": "pk"})

    def handler(request):
        raise httpx.ConnectTimeout("slow")

    _mock_http(monkeypatch, klaviyo, handler)

    body = _test(client, store.id, "klaviyo").json()

    assert body["ok"] is False
    assert "ConnectTimeout" in body["error"]


def test_connection_test_rechecks_url_safety(client, store, monkeypatch):
    _save(client, store.id, "woocommerce", WOO)

    # The hostname now resolves to an internal address.
    def internal(host, port, *args, **kwargs):
        return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("10.0.0.9", port))]

    monkeypatch.setattr(socket, "getaddrinfo", internal)
    called = []
    _mock_http(monkeypatch, woocommerce, lambda r: called.append(r) or httpx.Response(200, json=[]))

    body = _test(client, store.id, "woocommerce").json()

    assert body["ok"] is False
    assert "Unsafe" in body["error"]
    assert called == []


def test_connection_test_guards(client, store):
    assert _test(client, store.id, "shopify").status_code == 422      # not testable
    assert _test(client, store.id, "klaviyo").status_code == 404      # nothing saved
    assert _test(client, 9999, "klaviyo").status_code == 404          # unknown store

    _save(client, store.id, "klaviyo", {"api_key": "pk"})
    viewer = client.current_user
    viewer.update({"sub": "viewer-1", "email": "v@example.com"})
    assert _test(client, store.id, "klaviyo").status_code == 403


# ------------------------------------------------------------
# clients
# ------------------------------------------------------------

def test_woocommerce_client_pagination_params(monkeypatch):
    seen = []

    def handler(request):
        seen.append(dict(request.url.params))
        return httpx.Response(200, json=[{"id": 1}])

    _mock_http(monkeypatch, woocommerce, handler)
    api = woocommerce.WooCommerceClient(**WOO)

    orders = asyncio.run(api.list_orders(after="2026-01-01T00:00:00", page=2, per_page=500))
    asyncio.run(api.list_products())

    assert orders == [{"id": 1}]
    assert seen[0]["page"] == "2"
    assert seen[0]["per_page"] == "100"          # capped at the API maximum
    assert seen[0]["after"] == "2026-01-01T00:00:00"
    assert seen[1]["per_page"] == "100"


def test_woocommerce_client_rejects_unsafe_url():
    with pytest.raises(Exception):
        woocommerce.WooCommerceClient("http://shop.example.com", "k", "s")


def test_clients_do_not_follow_redirects(monkeypatch):
    def handler(request):
        return httpx.Response(302, headers={"location": "http://169.254.169.254/"})

    _mock_http(monkeypatch, klaviyo, handler)

    with pytest.raises(httpx.HTTPStatusError):
        asyncio.run(klaviyo.KlaviyoClient("pk").ping())
