from datetime import datetime, timedelta

import pytest

from app.feature_models import AlertEventDB, AlertRuleDB
from app.models import ShopifyOrder, ShopifyProduct
from app.routers import alerts
from app.saas_models import NotificationDB
from app.services.anomaly import detect_anomaly
from app.services.audit import utc_now


# ------------------------------------------------------------
# anomaly detection (pure)
# ------------------------------------------------------------

HISTORY = [100, 110, 95, 105, 98, 102, 108, 97, 103, 101]


def test_anomaly_needs_enough_history():
    result = detect_anomaly([100, 101], 5)
    assert result["is_anomaly"] is False
    assert result["reason"] == "insufficient_history"


def test_anomaly_detects_drop_and_spike():
    drop = detect_anomaly(HISTORY, 20)
    assert drop["is_anomaly"] and drop["direction"] == "drop"

    spike = detect_anomaly(HISTORY, 400)
    assert spike["is_anomaly"] and spike["direction"] == "spike"


def test_anomaly_ignores_normal_values():
    assert detect_anomaly(HISTORY, 104)["is_anomaly"] is False


def test_anomaly_direction_filter():
    assert detect_anomaly(HISTORY, 400, direction="drop")["is_anomaly"] is False
    assert detect_anomaly(HISTORY, 20, direction="spike")["is_anomaly"] is False
    assert detect_anomaly(HISTORY, 20, direction="both")["is_anomaly"] is True


def test_anomaly_is_robust_to_past_outlier():
    # One huge past outlier must not mask a real drop (std-dev would).
    noisy = HISTORY + [5000]
    assert detect_anomaly(noisy, 20)["is_anomaly"] is True


def test_anomaly_flat_history_uses_relative_change():
    flat = [100.0] * 10
    assert detect_anomaly(flat, 100.0)["is_anomaly"] is False
    assert detect_anomaly(flat, 90.0)["is_anomaly"] is False
    assert detect_anomaly(flat, 10.0)["is_anomaly"] is True


def test_anomaly_rejects_bad_direction():
    with pytest.raises(ValueError):
        detect_anomaly(HISTORY, 1, direction="sideways")


# ------------------------------------------------------------
# helpers
# ------------------------------------------------------------

@pytest.fixture
def sent(monkeypatch):
    """Capture outbound webhook dispatches instead of making requests."""

    calls = []
    monkeypatch.setattr(
        alerts,
        "dispatch_event_background",
        lambda business_id, event, data: calls.append((business_id, event, data)),
    )
    return calls


def _client(make_client, user=None):
    return make_client(alerts.router, user=user)


def _seed_orders(db, store_id, per_day, price=50.0):
    """per_day lists order counts for consecutive days ending yesterday."""

    today = utc_now().replace(hour=0, minute=0, second=0, microsecond=0)
    n = 0

    for index, count in enumerate(per_day):
        day = today - timedelta(days=len(per_day) - index)

        for k in range(count):
            n += 1
            db.add(
                ShopifyOrder(
                    store_id=store_id,
                    shopify_id=f"o-{store_id}-{n}",
                    order_name=f"#{n}",
                    created_at=day + timedelta(hours=1 + (k % 20)),
                    total_price=price,
                    currency="USD",
                )
            )

    db.commit()


NORMAL_DAYS = [10, 12, 9, 11, 10, 13, 8, 11, 10, 12, 9, 10, 11, 10]


def _rule_body(store_id, **overrides):
    body = {
        "store_id": store_id,
        "name": "Revenue drop",
        "metric": "revenue",
        "rule_type": "anomaly",
        "params": {},
    }
    body.update(overrides)
    return body


# ------------------------------------------------------------
# rule management
# ------------------------------------------------------------

def test_create_rule_applies_defaults(make_client, seed_business, seed_store):
    business = seed_business()
    store = seed_store(business.id)
    client = _client(make_client)

    response = client.post(
        f"/businesses/{business.id}/alerts/rules", json=_rule_body(store.id)
    )

    assert response.status_code == 201
    body = response.json()
    assert body["params"] == {
        "z_threshold": 3.5,
        "direction": "drop",
        "min_points": 7,
    }
    assert body["is_active"] is True


def test_rule_validation(make_client, seed_business, seed_store):
    business = seed_business()
    store = seed_store(business.id)
    client = _client(make_client)
    url = f"/businesses/{business.id}/alerts/rules"

    bad = [
        _rule_body(store.id, metric="nonsense"),
        _rule_body(store.id, rule_type="nonsense"),
        _rule_body(store.id, severity="apocalyptic"),
        _rule_body(store.id, params={"z_threshold": 0}),
        _rule_body(store.id, params={"direction": "up"}),
        _rule_body(store.id, rule_type="threshold", params={"operator": "lt"}),
        _rule_body(
            store.id,
            rule_type="threshold",
            params={"operator": "eq", "value": 1},
        ),
        _rule_body(store.id, metric="low_stock", rule_type="anomaly"),
        _rule_body(
            store.id,
            metric="low_stock",
            rule_type="threshold",
            params={"threshold": -1},
        ),
    ]

    for body in bad:
        assert client.post(url, json=body).status_code == 422, body


def test_cannot_attach_rule_to_other_business_store(
    make_client, seed_business, seed_store
):
    mine = seed_business(owner="owner-1")
    theirs = seed_business(owner="owner-2")
    foreign_store = seed_store(theirs.id)
    client = _client(make_client)

    response = client.post(
        f"/businesses/{mine.id}/alerts/rules", json=_rule_body(foreign_store.id)
    )

    assert response.status_code == 404


def test_permissions_on_rules(make_client, seed_business, seed_store):
    business = seed_business(
        members={"manager-1": "manager", "viewer-1": "viewer"}
    )
    store = seed_store(business.id)
    url = f"/businesses/{business.id}/alerts/rules"

    manager = _client(make_client, {"sub": "manager-1", "email": "m@example.com"})
    assert manager.post(url, json=_rule_body(store.id)).status_code == 201

    viewer = _client(make_client, {"sub": "viewer-1", "email": "v@example.com"})
    assert viewer.get(url).status_code == 200
    assert viewer.post(url, json=_rule_body(store.id)).status_code == 403
    assert (
        viewer.post(f"/businesses/{business.id}/alerts/evaluate").status_code
        == 403
    )

    outsider = _client(make_client, {"sub": "nobody", "email": "n@example.com"})
    assert outsider.get(url).status_code == 403


def test_update_and_delete_rule(make_client, seed_business, seed_store, test_db):
    business = seed_business()
    store = seed_store(business.id)
    client = _client(make_client)
    base = f"/businesses/{business.id}/alerts/rules"

    rule_id = client.post(base, json=_rule_body(store.id)).json()["id"]

    updated = client.patch(
        f"{base}/{rule_id}",
        json={"is_active": False, "params": {"z_threshold": 5, "direction": "both"}},
    ).json()
    assert updated["is_active"] is False
    assert updated["params"]["z_threshold"] == 5.0

    assert (
        client.patch(f"{base}/{rule_id}", json={"params": {"z_threshold": 999}})
        .status_code
        == 422
    )
    assert client.patch(f"{base}/9999", json={"is_active": True}).status_code == 404

    assert client.delete(f"{base}/{rule_id}").status_code == 200
    assert test_db.query(AlertRuleDB).count() == 0


def test_rules_are_scoped_to_their_business(make_client, seed_business, seed_store):
    first = seed_business(owner="owner-1")
    second = seed_business(owner="owner-2")
    store = seed_store(first.id)

    rule_id = _client(make_client).post(
        f"/businesses/{first.id}/alerts/rules", json=_rule_body(store.id)
    ).json()["id"]

    other = _client(make_client, {"sub": "owner-2", "email": "o2@example.com"})
    response = other.delete(f"/businesses/{second.id}/alerts/rules/{rule_id}")
    assert response.status_code == 404


# ------------------------------------------------------------
# evaluation
# ------------------------------------------------------------

def test_revenue_drop_triggers_event_notifications_and_webhook(
    make_client, seed_business, seed_store, test_db, sent
):
    business = seed_business(members={"admin-1": "admin", "viewer-1": "viewer"})
    store = seed_store(business.id)
    _seed_orders(test_db, store.id, NORMAL_DAYS + [1])
    client = _client(make_client)

    client.post(
        f"/businesses/{business.id}/alerts/rules", json=_rule_body(store.id)
    )
    response = client.post(f"/businesses/{business.id}/alerts/evaluate")

    assert response.status_code == 200
    body = response.json()
    assert body["evaluated_rules"] == 1
    assert body["triggered"] == 1
    assert "dropped" in body["events"][0]["message"]

    # Owners and admins are notified; viewers are not.
    notified = {n.user_id for n in test_db.query(NotificationDB).all()}
    assert notified == {"owner-1", "admin-1"}

    assert [(b, e) for b, e, _ in sent] == [(business.id, "alert.triggered")]


def test_normal_day_does_not_trigger(
    make_client, seed_business, seed_store, test_db, sent
):
    business = seed_business()
    store = seed_store(business.id)
    _seed_orders(test_db, store.id, NORMAL_DAYS + [11])
    client = _client(make_client)

    client.post(
        f"/businesses/{business.id}/alerts/rules", json=_rule_body(store.id)
    )
    body = client.post(f"/businesses/{business.id}/alerts/evaluate").json()

    assert body["triggered"] == 0
    assert sent == []


def test_cooldown_suppresses_repeat_alerts(
    make_client, seed_business, seed_store, test_db, sent
):
    business = seed_business()
    store = seed_store(business.id)
    _seed_orders(test_db, store.id, NORMAL_DAYS + [1])
    client = _client(make_client)
    url = f"/businesses/{business.id}/alerts/evaluate"

    client.post(
        f"/businesses/{business.id}/alerts/rules", json=_rule_body(store.id)
    )

    assert client.post(url).json()["triggered"] == 1
    assert client.post(url).json()["triggered"] == 0
    assert test_db.query(AlertEventDB).count() == 1

    # After the cooldown it can fire again.
    rule = test_db.query(AlertRuleDB).one()
    rule.last_triggered_at = utc_now() - timedelta(hours=25)
    test_db.commit()
    assert client.post(url).json()["triggered"] == 1


def test_new_store_with_little_history_does_not_alert(
    make_client, seed_business, seed_store, test_db, sent
):
    business = seed_business()
    store = seed_store(business.id)
    _seed_orders(test_db, store.id, [10, 10, 1])
    client = _client(make_client)

    client.post(
        f"/businesses/{business.id}/alerts/rules", json=_rule_body(store.id)
    )

    assert client.post(f"/businesses/{business.id}/alerts/evaluate").json()[
        "triggered"
    ] == 0


def test_store_with_no_orders_does_not_alert(
    make_client, seed_business, seed_store, sent
):
    business = seed_business()
    store = seed_store(business.id)
    client = _client(make_client)

    client.post(
        f"/businesses/{business.id}/alerts/rules", json=_rule_body(store.id)
    )

    assert client.post(f"/businesses/{business.id}/alerts/evaluate").json()[
        "triggered"
    ] == 0


def test_todays_partial_orders_are_ignored(
    make_client, seed_business, seed_store, test_db, sent
):
    business = seed_business()
    store = seed_store(business.id)
    _seed_orders(test_db, store.id, NORMAL_DAYS + [11])

    # Today has only just started: must not look like a drop.
    today = utc_now().replace(hour=0, minute=0, second=0, microsecond=0)
    test_db.add(
        ShopifyOrder(
            store_id=store.id,
            shopify_id="today-1",
            order_name="#today",
            created_at=today + timedelta(minutes=1),
            total_price=10.0,
            currency="USD",
        )
    )
    test_db.commit()

    client = _client(make_client)
    client.post(
        f"/businesses/{business.id}/alerts/rules", json=_rule_body(store.id)
    )

    assert client.post(f"/businesses/{business.id}/alerts/evaluate").json()[
        "triggered"
    ] == 0


def test_threshold_rule_on_orders(
    make_client, seed_business, seed_store, test_db, sent
):
    business = seed_business()
    store = seed_store(business.id)
    _seed_orders(test_db, store.id, [10, 10, 4])
    client = _client(make_client)

    client.post(
        f"/businesses/{business.id}/alerts/rules",
        json=_rule_body(
            store.id,
            name="Few orders",
            metric="orders",
            rule_type="threshold",
            params={"operator": "lt", "value": 5},
            severity="critical",
        ),
    )
    body = client.post(f"/businesses/{business.id}/alerts/evaluate").json()

    assert body["triggered"] == 1
    assert body["events"][0]["severity"] == "critical"
    assert body["events"][0]["value"] == 4.0


def test_low_stock_rule(make_client, seed_business, seed_store, test_db, sent):
    business = seed_business()
    store = seed_store(business.id)

    for index, (title, stock, status) in enumerate(
        [
            ("Out of stock", 0, "ACTIVE"),
            ("Almost out", 3, "ACTIVE"),
            ("Plenty", 80, "ACTIVE"),
            ("Draft item", 0, "DRAFT"),
        ]
    ):
        test_db.add(
            ShopifyProduct(
                store_id=store.id,
                shopify_id=f"p-{index}",
                title=title,
                status=status,
                total_inventory=stock,
            )
        )
    test_db.commit()

    client = _client(make_client)
    client.post(
        f"/businesses/{business.id}/alerts/rules",
        json=_rule_body(
            store.id,
            name="Low stock",
            metric="low_stock",
            rule_type="threshold",
            params={"threshold": 5},
        ),
    )
    body = client.post(f"/businesses/{business.id}/alerts/evaluate").json()

    assert body["triggered"] == 1
    titles = [p["title"] for p in body["events"][0]["details"]["products"]]
    assert titles == ["Out of stock", "Almost out"]


def test_inactive_rules_are_skipped(
    make_client, seed_business, seed_store, test_db, sent
):
    business = seed_business()
    store = seed_store(business.id)
    _seed_orders(test_db, store.id, NORMAL_DAYS + [1])
    client = _client(make_client)
    base = f"/businesses/{business.id}/alerts"

    rule_id = client.post(f"{base}/rules", json=_rule_body(store.id)).json()["id"]
    client.patch(f"{base}/rules/{rule_id}", json={"is_active": False})

    assert client.post(f"{base}/evaluate").json()["evaluated_rules"] == 0


def test_events_listing_and_acknowledge(
    make_client, seed_business, seed_store, test_db, sent
):
    business = seed_business(members={"viewer-1": "viewer"})
    store = seed_store(business.id)
    _seed_orders(test_db, store.id, NORMAL_DAYS + [1])
    owner = _client(make_client)
    base = f"/businesses/{business.id}/alerts"

    owner.post(f"{base}/rules", json=_rule_body(store.id))
    event_id = owner.post(f"{base}/evaluate").json()["events"][0]["id"]

    assert len(owner.get(f"{base}/events?status=open").json()["events"]) == 1
    assert owner.get(f"{base}/events?status=bogus").status_code == 422

    viewer = _client(make_client, {"sub": "viewer-1", "email": "v@example.com"})
    assert viewer.get(f"{base}/events").status_code == 200
    assert viewer.post(f"{base}/events/{event_id}/acknowledge").status_code == 403

    acked = owner.post(f"{base}/events/{event_id}/acknowledge").json()
    assert acked["status"] == "acknowledged"
    assert owner.get(f"{base}/events?status=open").json()["events"] == []
    assert owner.post(f"{base}/events/999/acknowledge").status_code == 404
