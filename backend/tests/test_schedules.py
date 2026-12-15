import uuid
from datetime import datetime, timedelta

from app.feature_models import ReportScheduleDB
from app.models import ShopifyOrder
from app.routers import schedules
from app.saas_models import NotificationDB, ReportDB
from app.services.audit import utc_now
from app.services.schedules import (
    advance,
    build_business_summary,
    first_run,
    next_after,
    run_due_schedules,
)


def _client(make_client, user=None):
    return make_client(schedules.router, user=user)


def _body(**overrides):
    body = {"title": "Weekly summary", "frequency": "weekly"}
    body.update(overrides)
    return body


# ------------------------------------------------------------
# time arithmetic
# ------------------------------------------------------------

def test_first_run_is_next_occurrence_of_hour():
    assert first_run(datetime(2026, 3, 10, 5, 0), 6) == datetime(2026, 3, 10, 6, 0)
    assert first_run(datetime(2026, 3, 10, 6, 0), 6) == datetime(2026, 3, 11, 6, 0)
    assert first_run(datetime(2026, 3, 10, 9, 30), 6) == datetime(2026, 3, 11, 6, 0)


def test_monthly_advance_clamps_to_month_end():
    assert advance(datetime(2026, 1, 31, 6), "monthly") == datetime(2026, 2, 28, 6)
    assert advance(datetime(2026, 12, 15, 6), "monthly") == datetime(2027, 1, 15, 6)
    assert advance(datetime(2024, 1, 31, 6), "monthly") == datetime(2024, 2, 29, 6)


def test_next_after_skips_missed_occurrences():
    scheduled = datetime(2026, 3, 1, 6)
    now = datetime(2026, 3, 5, 12)

    assert next_after(scheduled, "daily", now) == datetime(2026, 3, 6, 6)


# ------------------------------------------------------------
# API
# ------------------------------------------------------------

def test_create_and_list_schedule(make_client, seed_business):
    business = seed_business(members={"viewer-1": "viewer"})
    client = _client(make_client)
    url = f"/businesses/{business.id}/report-schedules"

    created = client.post(url, json=_body(hour_utc=8))
    assert created.status_code == 201
    body = created.json()
    assert body["parameters"] == {"period_days": 7}
    assert datetime.fromisoformat(body["next_run_at"]).hour == 8

    viewer = _client(make_client, {"sub": "viewer-1", "email": "v@example.com"})
    assert len(viewer.get(url).json()["schedules"]) == 1
    assert viewer.post(url, json=_body()).status_code == 403


def test_schedule_validation(make_client, seed_business):
    business = seed_business()
    client = _client(make_client)
    url = f"/businesses/{business.id}/report-schedules"

    for bad in (
        _body(frequency="hourly"),
        _body(report_type="payroll"),
        _body(parameters={"period_days": 0}),
        _body(parameters={"period_days": 1000}),
        _body(hour_utc=24),
    ):
        assert client.post(url, json=bad).status_code == 422, bad


def test_update_pause_resume_delete(make_client, seed_business, test_db):
    business = seed_business()
    client = _client(make_client)
    base = f"/businesses/{business.id}/report-schedules"
    schedule_id = client.post(base, json=_body()).json()["id"]

    assert client.patch(
        f"{base}/{schedule_id}", json={"is_active": False}
    ).json()["is_active"] is False

    # Resuming schedules a future run rather than an immediate catch-up.
    row = test_db.get(ReportScheduleDB, schedule_id)
    row.next_run_at = utc_now() - timedelta(days=30)
    test_db.commit()

    resumed = client.patch(f"{base}/{schedule_id}", json={"is_active": True}).json()
    assert datetime.fromisoformat(resumed["next_run_at"]) > utc_now()

    assert client.patch(
        f"{base}/{schedule_id}", json={"parameters": {"period_days": 500}}
    ).status_code == 422

    assert client.delete(f"{base}/{schedule_id}").status_code == 200
    assert client.delete(f"{base}/{schedule_id}").status_code == 404


def test_schedule_belongs_to_its_business(make_client, seed_business):
    first = seed_business(owner="owner-1")
    second = seed_business(owner="owner-2")
    schedule_id = _client(make_client).post(
        f"/businesses/{first.id}/report-schedules", json=_body()
    ).json()["id"]

    other = _client(make_client, {"sub": "owner-2", "email": "o@example.com"})
    assert other.delete(
        f"/businesses/{second.id}/report-schedules/{schedule_id}"
    ).status_code == 404


# ------------------------------------------------------------
# execution
# ------------------------------------------------------------

def _orders(db, store_id, now, days_ago_counts, price=20.0):
    today = datetime(now.year, now.month, now.day)
    n = 0

    for days_ago, count in days_ago_counts.items():
        for k in range(count):
            n += 1
            db.add(
                ShopifyOrder(
                    store_id=store_id,
                    shopify_id=f"s{store_id}-{uuid.uuid4().hex}",
                    order_name=f"#{n}",
                    created_at=today - timedelta(days=days_ago) + timedelta(hours=k + 1),
                    total_price=price,
                    currency="USD",
                )
            )

    db.commit()


def test_summary_compares_with_previous_period(
    seed_business, seed_store, test_db
):
    business = seed_business()
    store = seed_store(business.id)
    now = datetime(2026, 6, 15, 7, 0)

    # Current 2-day window = Jun 13-14 (2 + 4 orders);
    # previous window = Jun 11-12 (3 orders).
    _orders(test_db, store.id, now, {1: 4, 2: 2, 3: 2, 4: 1})
    # An order today must be excluded from the period.
    _orders(test_db, store.id, now, {0: 5})

    summary = build_business_summary(test_db, business.id, 2, now)

    assert summary["period_start"] == "2026-06-13"
    assert summary["period_end"] == "2026-06-14"
    assert summary["totals"]["orders"] == 6
    assert summary["totals"]["revenue"] == 120.0
    assert summary["totals"]["orders_change_pct"] == 100.0
    assert summary["stores"][0]["average_order_value"] == 20.0


def test_summary_change_is_none_without_prior_data(
    seed_business, seed_store, test_db
):
    business = seed_business()
    store = seed_store(business.id)
    now = datetime(2026, 6, 15, 7, 0)
    _orders(test_db, store.id, now, {1: 3})

    summary = build_business_summary(test_db, business.id, 1, now)

    assert summary["totals"]["revenue_change_pct"] is None


def _due_schedule(db, business_id, frequency="daily", **extra):
    values = {
        "business_id": business_id,
        "created_by": "owner-1",
        "title": "Daily numbers",
        "report_type": "business_summary",
        "parameters": {"period_days": 1},
        "frequency": frequency,
        "next_run_at": datetime(2026, 6, 15, 6, 0),
        "is_active": True,
    }
    values.update(extra)
    schedule = ReportScheduleDB(**values)
    db.add(schedule)
    db.commit()
    db.refresh(schedule)
    return schedule


def test_run_due_creates_report_notifies_and_advances(
    seed_business, seed_store, test_db
):
    business = seed_business(members={"admin-1": "admin", "viewer-1": "viewer"})
    store = seed_store(business.id)
    now = datetime(2026, 6, 15, 7, 0)
    _orders(test_db, store.id, now, {1: 3})
    schedule = _due_schedule(test_db, business.id)

    results = run_due_schedules(test_db, now)

    assert [r["status"] for r in results] == ["completed"]

    report = test_db.query(ReportDB).one()
    assert report.status == "completed"
    assert report.result["totals"]["orders"] == 3

    test_db.refresh(schedule)
    assert schedule.next_run_at == datetime(2026, 6, 16, 6, 0)
    assert schedule.last_status == "completed"
    assert schedule.last_report_id == report.id

    notified = {n.user_id for n in test_db.query(NotificationDB).all()}
    assert notified == {"owner-1", "admin-1"}


def test_run_due_ignores_future_and_paused(seed_business, test_db):
    business = seed_business()
    now = datetime(2026, 6, 15, 7, 0)

    future = _due_schedule(test_db, business.id)
    future.next_run_at = now + timedelta(hours=1)
    paused = _due_schedule(test_db, business.id)
    paused.is_active = False
    test_db.commit()

    assert run_due_schedules(test_db, now) == []


def test_run_due_is_idempotent_for_same_occurrence(seed_business, test_db):
    business = seed_business()
    now = datetime(2026, 6, 15, 7, 0)
    _due_schedule(test_db, business.id)

    assert len(run_due_schedules(test_db, now)) == 1
    assert run_due_schedules(test_db, now) == []
    assert test_db.query(ReportDB).count() == 1


def test_missed_runs_do_not_burst(seed_business, test_db):
    business = seed_business()
    schedule = _due_schedule(test_db, business.id)
    schedule.next_run_at = datetime(2026, 6, 1, 6, 0)
    test_db.commit()

    now = datetime(2026, 6, 15, 7, 0)
    run_due_schedules(test_db, now)
    run_due_schedules(test_db, now)

    # One catch-up report, not fourteen.
    assert test_db.query(ReportDB).count() == 1


def test_failure_is_recorded_and_does_not_block_others(
    seed_business, test_db, monkeypatch
):
    business = seed_business()
    now = datetime(2026, 6, 15, 7, 0)
    bad = _due_schedule(test_db, business.id)
    good = _due_schedule(test_db, business.id)

    import app.services.schedules as svc

    original = svc.build_business_summary
    calls = {"n": 0}

    def flaky(*args, **kwargs):
        calls["n"] += 1

        if calls["n"] == 1:
            raise RuntimeError("boom")

        return original(*args, **kwargs)

    monkeypatch.setattr(svc, "build_business_summary", flaky)

    results = run_due_schedules(test_db, now)

    assert [r["status"] for r in results] == ["failed", "completed"]

    test_db.refresh(bad)
    test_db.refresh(good)
    assert bad.last_status == "failed"
    assert bad.next_run_at > now  # no retry loop
    assert good.last_status == "completed"


def test_inactive_business_is_skipped(seed_business, test_db):
    business = seed_business()
    business.is_active = False
    test_db.commit()
    _due_schedule(test_db, business.id)

    results = run_due_schedules(test_db, datetime(2026, 6, 15, 7, 0))

    assert results[0]["status"] == "skipped"
    assert test_db.query(ReportDB).count() == 0


def test_schedule_accepts_all_implemented_report_types(make_client, seed_business):
    business = seed_business()
    client = _client(make_client)
    base = f"/businesses/{business.id}/report-schedules"

    cases = [
        ("sales_performance", {"period_days": 30}),
        ("inventory_snapshot", {"low_stock_threshold": 8}),
        ("customer_insights", {}),
    ]
    for report_type, parameters in cases:
        response = client.post(base, json=_body(report_type=report_type, parameters=parameters))
        assert response.status_code == 201, response.text
        assert response.json()["report_type"] == report_type
        assert response.json()["parameters"] == parameters


def test_inventory_snapshot_report(seed_business, seed_store, test_db):
    from app.models import ShopifyProduct
    from app.services.schedules import build_inventory_snapshot

    business = seed_business()
    store = seed_store(business.id)
    test_db.add_all([
        ShopifyProduct(store_id=store.id, shopify_id="p-1", title="Out of stock", total_inventory=0),
        ShopifyProduct(store_id=store.id, shopify_id="p-2", title="Low stock", total_inventory=3),
        ShopifyProduct(store_id=store.id, shopify_id="p-3", title="Healthy stock", total_inventory=20),
        ShopifyProduct(store_id=store.id, shopify_id="p-4", title="Untracked", total_inventory=None),
    ])
    test_db.commit()

    report = build_inventory_snapshot(test_db, business.id, low_stock_threshold=5)
    assert report["product_count"] == 4
    assert report["tracked_product_count"] == 3
    assert report["untracked_product_count"] == 1
    assert report["out_of_stock_count"] == 1
    assert report["low_stock_count"] == 1
    assert report["total_units_on_hand"] == 23


def test_customer_insights_report_aggregates_without_exposing_pii(seed_business, seed_store, test_db):
    from app.models import ShopifyCustomer
    from app.services.schedules import build_customer_insights

    business = seed_business()
    store = seed_store(business.id)
    test_db.add_all([
        ShopifyCustomer(store_id=store.id, shopify_id="c-1", email="private1@example.com", number_of_orders=3, amount_spent=120.0),
        ShopifyCustomer(store_id=store.id, shopify_id="c-2", email="private2@example.com", number_of_orders=1, amount_spent=30.0),
    ])
    test_db.commit()

    report = build_customer_insights(test_db, business.id)
    assert report["customer_count"] == 2
    assert report["repeat_customer_count"] == 1
    assert report["repeat_customer_rate_pct"] == 50.0
    assert report["total_customer_lifetime_value"] == 150.0
    assert report["average_customer_lifetime_value"] == 75.0
    assert "email" not in report


def test_due_inventory_schedule_generates_report(seed_business, seed_store, test_db):
    from app.models import ShopifyProduct

    business = seed_business()
    store = seed_store(business.id)
    test_db.add(ShopifyProduct(store_id=store.id, shopify_id="inventory-1", title="Low stock item", total_inventory=2))
    test_db.commit()
    schedule = _due_schedule(test_db, business.id, report_type="inventory_snapshot", parameters={"low_stock_threshold": 5})

    result = run_due_schedules(test_db, datetime(2026, 6, 15, 7, 0))
    assert result[0]["status"] == "completed"
    report = test_db.query(ReportDB).one()
    assert report.result["report_type"] == "inventory_snapshot"
    assert report.result["low_stock_count"] == 1
    test_db.refresh(schedule)
    assert schedule.last_status == "completed"


def test_due_customer_schedule_generates_aggregated_report(seed_business, seed_store, test_db):
    from app.models import ShopifyCustomer

    business = seed_business()
    store = seed_store(business.id)
    test_db.add(ShopifyCustomer(store_id=store.id, shopify_id="customer-1", email="private@example.com", number_of_orders=2, amount_spent=90))
    test_db.commit()
    _due_schedule(test_db, business.id, report_type="customer_insights", parameters={})

    result = run_due_schedules(test_db, datetime(2026, 6, 15, 7, 0))
    assert result[0]["status"] == "completed"
    report = test_db.query(ReportDB).one()
    assert report.result["repeat_customer_count"] == 1
    assert "email" not in report.result


def test_failed_schedule_persists_failed_report_history(seed_business, test_db, monkeypatch):
    business = seed_business()
    schedule = _due_schedule(test_db, business.id)

    import app.services.schedules as svc
    monkeypatch.setattr(svc, "build_business_summary", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("private detail")))

    result = run_due_schedules(test_db, datetime(2026, 6, 15, 7, 0))
    report = test_db.query(ReportDB).one()
    assert result[0]["status"] == "failed"
    assert report.status == "failed"
    assert report.result == {"error": "Report generation failed", "error_type": "RuntimeError"}
    test_db.refresh(schedule)
    assert schedule.last_status == "failed"


def test_completed_schedule_dispatches_report_completed_event(seed_business, seed_store, test_db):
    business = seed_business()
    _due_schedule(test_db, business.id)
    delivered = []

    def dispatch(db, business_id, event, data):
        delivered.append((business_id, event, data))
        return 2

    result = run_due_schedules(test_db, datetime(2026, 6, 15, 7, 0), dispatch_event=dispatch)
    assert delivered[0][0] == business.id
    assert delivered[0][1] == "report.completed"
    assert delivered[0][2]["report_id"] == test_db.query(ReportDB).one().id
    assert any(item["status"] == "delivered" and item["webhooks_delivered"] == 2 for item in result)


def test_marketing_attribution_schedule_validation_and_execution(
    make_client, seed_business, seed_store, test_db
):
    from app.services.schedules import build_scheduled_report

    business = seed_business()
    store = seed_store(business.id)
    now = datetime(2026, 6, 15, 7, 0)
    order = ShopifyOrder(
        store_id=store.id, shopify_id=f"marketing-{uuid.uuid4().hex}",
        order_name="#M1", created_at=now - timedelta(days=1),
        total_price=125.50, currency="USD", utm_source="newsletter",
        utm_medium="email", utm_campaign="summer_launch",
    )
    test_db.add(order)
    test_db.commit()

    client = _client(make_client)
    url = f"/businesses/{business.id}/report-schedules"
    created = client.post(url, json=_body(
        report_type="marketing_attribution_summary",
        parameters={"period_days": 30},
    ))
    assert created.status_code == 201
    assert created.json()["parameters"] == {"period_days": 30}

    schedule = test_db.get(ReportScheduleDB, created.json()["id"])
    report = build_scheduled_report(test_db, schedule, now)
    assert report["totals_by_currency"]["USD"] == {"orders": 1, "revenue": 125.5}
    assert report["campaigns"][0]["source"] == "newsletter"
    assert report["campaigns"][0]["campaign"] == "summer_launch"
    assert any("Advertising spend" in x for x in report["limitations"])

    invalid = client.post(url, json=_body(
        report_type="marketing_attribution_summary",
        parameters={"period_days": 500},
    ))
    assert invalid.status_code == 422
