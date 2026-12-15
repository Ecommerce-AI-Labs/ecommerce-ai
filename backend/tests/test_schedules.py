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
    schedule = ReportScheduleDB(
        business_id=business_id,
        created_by="owner-1",
        title="Daily numbers",
        report_type="business_summary",
        parameters={"period_days": 1},
        frequency=frequency,
        next_run_at=datetime(2026, 6, 15, 6, 0),
        is_active=True,
        **extra,
    )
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
