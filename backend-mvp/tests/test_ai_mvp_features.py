from datetime import datetime

from app.services.ai_orchestrator import process_business_question
from app.services.analytics_snapshots import get_store_snapshots, save_daily_snapshot
from app.services.conversation_memory import (
    add_message,
    create_conversation,
    get_owned_conversation,
    get_recent_messages,
)
from app.saas_models import BusinessDB, BusinessMembershipDB, StoreDB
from query_engine import answer_business_question


def test_orchestrator_breaks_multi_part_product_question_into_tasks():
    result = process_business_question(
        question=(
            "Which product generates the most revenue and "
            "which has the highest profit?"
        ),
        store_data={"store_summary": {"total_revenue": 1000, "total_orders": 10}},
        product_data={"products": [
            {"product_name": "Revenue Leader", "total_revenue": 800, "total_profit": 100, "units_sold": 20, "current_stock": 8},
            {"product_name": "Profit Leader", "total_revenue": 500, "total_profit": 250, "units_sold": 10, "current_stock": 4},
        ]},
        customer_data={"customers": []},
        historical_snapshots=[],
    )

    assert len(result["analyses"]) == 2
    assert result["analyses"][0]["understanding"]["intent"] == "product_revenue"
    assert result["analyses"][1]["understanding"]["intent"] == "product_profitability"
    assert "Revenue Leader" in result["answer"]
    assert "Profit Leader" in result["answer"]
    assert 0 <= result["confidence"] <= 1


def test_unknown_inventory_is_not_selected_as_zero_stock():
    result = answer_business_question(
        "inventory",
        {
            "direction": "lowest",
            "products": [
                {"product_name": "Unknown Stock", "current_stock": None},
                {"product_name": "Known Stock", "current_stock": 4},
            ],
        },
    )

    assert result["evidence"]["product_name"] == "Known Stock"
    assert result["evidence"]["current_stock"] == 4


def test_snapshot_upsert_preserves_unknown_cost_metrics(test_db):
    business = BusinessDB(name="Snapshot business", created_by="snapshot-user")
    test_db.add(business)
    test_db.flush()
    store = StoreDB(business_id=business.id, name="Snapshot store", platform="shopify")
    test_db.add(store)
    test_db.flush()

    analytics = {
        "store_summary": {
            "total_revenue": 1200.0,
            "total_cost": None,
            "total_profit": None,
            "total_orders": 12,
            "total_customers": 9,
            "average_order_value": 100.0,
            "profit_margin_percentage": None,
            "cost_data_complete": False,
            "costed_line_items": 4,
            "uncosted_line_items": 2,
        }
    }
    snapshot_time = datetime(2026, 12, 1, 12, 0)
    first = save_daily_snapshot(test_db, store.id, analytics, snapshot_at=snapshot_time)
    analytics["store_summary"]["total_revenue"] = 1400.0
    second = save_daily_snapshot(test_db, store.id, analytics, snapshot_at=snapshot_time)
    test_db.commit()

    rows = get_store_snapshots(test_db, store.id)
    assert first.id == second.id
    assert len(rows) == 1
    assert rows[0]["total_revenue"] == 1400.0
    assert rows[0]["total_profit"] is None
    assert rows[0]["total_cost"] is None


def test_conversation_memory_is_scoped_to_business_and_user(test_db):
    business = BusinessDB(name="Memory business", created_by="memory-user")
    test_db.add(business)
    test_db.flush()
    test_db.add(BusinessMembershipDB(
        business_id=business.id,
        user_id="memory-user",
        role="owner",
    ))
    conversation = create_conversation(
        test_db,
        business_id=business.id,
        user_id="memory-user",
        title="Product performance",
    )
    add_message(
        test_db,
        conversation=conversation,
        role="user",
        content="Which product has the highest revenue?",
    )
    add_message(
        test_db,
        conversation=conversation,
        role="assistant",
        content="Product A has the highest recorded revenue.",
        evidence={"analyses": [{"values": {"product_name": "Product A"}}]},
        confidence=0.9,
    )
    test_db.commit()

    assert get_owned_conversation(
        test_db,
        conversation_id=conversation.id,
        business_id=business.id,
        user_id="memory-user",
    ) is not None
    assert get_owned_conversation(
        test_db,
        conversation_id=conversation.id,
        business_id=business.id,
        user_id="other-user",
    ) is None
    history = get_recent_messages(test_db, conversation.id)
    assert len(history) == 2
    assert history[-1]["evidence"]["analyses"][0]["values"]["product_name"] == "Product A"


def test_insight_engine_preserves_unknown_metrics():
    from ai_engine import generate_insights

    result = generate_insights(
        store_data={
            "store_summary": {
                "total_revenue": 1000,
                "total_cost": None,
                "total_profit": None,
                "total_orders": 10,
                "total_customers": 5,
                "average_order_value": 100,
                "profit_margin_percentage": None,
            }
        },
        product_data={"products": [
            {"product_name": "Unknown Stock Product", "current_stock": None, "total_profit": None},
            {"product_name": "Known Stock Product", "current_stock": 4, "units_sold": 6, "total_profit": None},
        ]},
        customer_data={"customers": []},
        historical_snapshots=[],
    )

    assert result["summary"]["total_profit"] is None if "total_profit" in result["summary"] else result["summary"]["profit"] is None
    assert any("cost data is incomplete" in item.lower() for item in result["store_health"]["attention_items"])
    assert any("Known Stock Product" in item for item in result["inventory_analysis"] + result["store_health"]["attention_items"])


def test_forecast_service_accepts_new_analytics_snapshot_records():
    from app.services.forecasting import forecast_store_snapshots

    result = forecast_store_snapshots(
        [
            {"snapshot_date": "2026-10-01T00:00:00", "total_revenue": 100.0, "total_cost": 40.0, "total_profit": 60.0},
            {"snapshot_date": "2026-11-01T00:00:00", "total_revenue": 150.0, "total_cost": 60.0, "total_profit": 90.0},
            {"snapshot_date": "2026-12-01T00:00:00", "total_revenue": 200.0, "total_cost": 80.0, "total_profit": 120.0},
        ],
        periods=2,
    )

    assert result["status"] == "success"
    assert result["forecasts"]["revenue"] == [250.0, 300.0]
    assert result["forecasts"]["profit"] == [150.0, 180.0]
