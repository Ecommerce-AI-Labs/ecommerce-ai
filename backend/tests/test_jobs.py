from datetime import datetime, timedelta

import pytest

from app.config import settings
from app.feature_models import AlertEventDB, AlertRuleDB, ReportScheduleDB
from app.models import ShopifyOrder
from app.routers import jobs
from app.saas_models import ReportDB
from app.services.audit import utc_now


@pytest.fixture
def jobs_client(make_client, monkeypatch):
    monkeypatch.setattr(settings, "job_runner_token", "s3cret-token")
    monkeypatch.setattr(jobs, "dispatch_event", lambda *a, **k: 0)
    return make_client(jobs.router)


def test_job_runner_not_configured(make_client, monkeypatch):
    monkeypatch.setattr(settings, "job_runner_token", None)
    client = make_client(jobs.router)

    response = client.post("/jobs/run-due", headers={"X-Job-Token": "anything"})
    assert response.status_code == 503


def test_job_runner_requires_valid_token(jobs_client):
    assert jobs_client.post("/jobs/run-due").status_code == 401
    assert (
        jobs_client.post("/jobs/run-due", headers={"X-Job-Token": "nope"}).status_code
        == 401
    )


def test_job_runner_runs_reports_and_alerts(
    jobs_client, seed_business, seed_store, test_db
):
    business = seed_business()
    store = seed_store(business.id)

    today = utc_now().replace(hour=0, minute=0, second=0, microsecond=0)
    counts = [10, 12, 9, 11, 10, 13, 8, 11, 10, 12, 9, 10, 11, 10, 1]
    n = 0

    for index, count in enumerate(counts):
        day = today - timedelta(days=len(counts) - index)

        for k in range(count):
            n += 1
            test_db.add(
                ShopifyOrder(
                    store_id=store.id,
                    shopify_id=f"o{n}",
                    order_name=f"#{n}",
                    created_at=day + timedelta(hours=1 + k % 20),
                    total_price=50.0,
                    currency="USD",
                )
            )

    test_db.add(
        AlertRuleDB(
            business_id=business.id,
            store_id=store.id,
            name="Revenue drop",
            metric="revenue",
            rule_type="anomaly",
            params={"z_threshold": 3.5, "direction": "drop", "min_points": 7},
            severity="critical",
            cooldown_hours=24,
            created_by="owner-1",
        )
    )
    test_db.add(
        ReportScheduleDB(
            business_id=business.id,
            created_by="owner-1",
            title="Daily",
            report_type="business_summary",
            parameters={"period_days": 1},
            frequency="daily",
            next_run_at=utc_now() - timedelta(minutes=5),
            is_active=True,
        )
    )
    test_db.commit()

    response = jobs_client.post(
        "/jobs/run-due", headers={"X-Job-Token": "s3cret-token"}
    )

    assert response.status_code == 200
    body = response.json()
    assert body["reports"]["ran"] == 1
    assert body["alerts"]["triggered"] == 1
    assert test_db.query(ReportDB).count() == 1
    assert test_db.query(AlertEventDB).count() == 1

    # A second immediate run is a no-op: schedule claimed, alert in cooldown.
    again = jobs_client.post(
        "/jobs/run-due", headers={"X-Job-Token": "s3cret-token"}
    ).json()
    assert again["reports"]["ran"] == 0
    assert again["alerts"]["triggered"] == 0


def test_job_runner_skips_inactive_business_rules(
    jobs_client, seed_business, seed_store, test_db
):
    business = seed_business()
    store = seed_store(business.id)
    business.is_active = False
    test_db.add(
        AlertRuleDB(
            business_id=business.id,
            store_id=store.id,
            name="x",
            metric="low_stock",
            rule_type="threshold",
            params={"threshold": 5},
            created_by="owner-1",
        )
    )
    test_db.commit()

    body = jobs_client.post(
        "/jobs/run-due", headers={"X-Job-Token": "s3cret-token"}
    ).json()

    assert body["alerts"]["rules_evaluated"] == 0


def test_job_runner_rejects_oversized_token(jobs_client):
    response = jobs_client.post(
        "/jobs/run-due", headers={"X-Job-Token": "x" * 513}
    )
    assert response.status_code == 401
