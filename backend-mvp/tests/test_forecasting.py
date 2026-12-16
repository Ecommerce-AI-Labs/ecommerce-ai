
from datetime import date
from types import SimpleNamespace

import pytest

from app.services.forecasting import (
    forecast_store_snapshots,
)


def make_snapshot(
    snapshot_date,
    revenue,
    cost,
    profit,
    orders=10,
):
    return SimpleNamespace(
        snapshot_date=snapshot_date,
        total_revenue=revenue,
        total_cost=cost,
        total_profit=profit,
        total_orders=orders,
    )


def test_empty_snapshots_return_insufficient_data():
    result = forecast_store_snapshots([], periods=6)

    assert result["status"] == "insufficient_data"
    assert result["historical_periods"] == 0
    assert result["forecast_periods"] == 6
    assert result["forecasts"] == {}


def test_single_snapshot_repeats_values():
    snapshots = [
        make_snapshot(date(2026, 1, 1), 1000, 400, 600)
    ]

    result = forecast_store_snapshots(snapshots, periods=3)

    assert result["status"] == "success"
    assert result["forecasts"]["revenue"] == [
        1000.00,
        1000.00,
        1000.00,
    ]
    assert result["forecasts"]["cost"] == [
        400.00,
        400.00,
        400.00,
    ]
    assert result["forecasts"]["profit"] == [
        600.00,
        600.00,
        600.00,
    ]


def test_linear_revenue_trend_is_forecast():
    snapshots = [
        make_snapshot(date(2026, 1, 1), 100, 40, 60),
        make_snapshot(date(2026, 2, 1), 200, 80, 120),
        make_snapshot(date(2026, 3, 1), 300, 120, 180),
    ]

    result = forecast_store_snapshots(snapshots, periods=2)

    assert result["forecasts"]["revenue"] == [
        400.00,
        500.00,
    ]


def test_forecast_does_not_return_negative_values():
    snapshots = [
        make_snapshot(date(2026, 1, 1), 300, 100, 200),
        make_snapshot(date(2026, 2, 1), 200, 100, 100),
        make_snapshot(date(2026, 3, 1), 100, 100, 0),
    ]

    result = forecast_store_snapshots(snapshots, periods=3)

    assert all(
        value >= 0
        for value in result["forecasts"]["revenue"]
    )


def test_incomplete_cost_data_returns_unknown_forecasts():
    snapshots = [
        make_snapshot(date(2026, 1, 1), 100, 40, 60),
        make_snapshot(date(2026, 2, 1), 200, None, None),
    ]

    result = forecast_store_snapshots(snapshots, periods=2)

    assert result["forecasts"]["revenue"] is not None
    assert result["forecasts"]["cost"] is None
    assert result["forecasts"]["profit"] is None


def test_snapshots_are_sorted_by_date():
    snapshots = [
        make_snapshot(date(2026, 3, 1), 300, 120, 180),
        make_snapshot(date(2026, 1, 1), 100, 40, 60),
        make_snapshot(date(2026, 2, 1), 200, 80, 120),
    ]

    result = forecast_store_snapshots(snapshots, periods=1)

    assert result["historical_periods"] == 3
    assert result["last_snapshot_date"] == "2026-03-01"
    assert result["forecasts"]["revenue"] == [400.00]


@pytest.mark.parametrize("periods", [0, 37, -1])
def test_invalid_forecast_periods_are_rejected(periods):
    with pytest.raises(
        ValueError,
        match="periods must be between 1 and 36",
    ):
        forecast_store_snapshots([], periods=periods)
