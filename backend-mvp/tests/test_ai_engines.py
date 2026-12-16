
import pytest

from question_engine import understand_question
from data_selector import select_relevant_data
from query_engine import answer_business_question


# ---------------------------------------------------------
# QUESTION UNDERSTANDING
# ---------------------------------------------------------

@pytest.mark.parametrize(
    "question, expected_intent",
    [
        ("How much revenue did we make?", "store_revenue"),
        ("Which product is most profitable?", "product_profitability"),
        ("Which product generated the most sales?", "product_revenue"),
        ("Which products have the lowest stock?", "inventory"),
        ("How many customers do we have?", "customer_count"),
        ("Who is our best customer?", "customer_value"),
        ("What is our average order value?", "average_order_value"),
        ("How profitable is our store?", "store_profitability"),
        ("How is the business performing?", "store_performance"),
        ("How has revenue changed over time?", "revenue_trend"),
        ("How has profit changed over time?", "profit_trend"),
        ("Tell me something unrelated", "unknown"),
    ],
)
def test_question_intent_detection(question, expected_intent):
    result = understand_question(question)

    assert result["intent"] == expected_intent


def test_empty_question_returns_unknown():
    result = understand_question("   ")

    assert result["intent"] == "unknown"
    assert result["confidence"] == 0.0


def test_inventory_question_detects_highest_stock():
    result = understand_question(
        "Which product has the highest stock?"
    )

    assert result["intent"] == "inventory"
    assert result["direction"] == "highest"


# ---------------------------------------------------------
# DATA SELECTION
# ---------------------------------------------------------

@pytest.fixture
def sample_data():
    return {
        "store": {
            "total_revenue": 1000,
            "total_profit": 400,
            "total_orders": 10,
            "total_customers": 5,
        },
        "products": [
            {"title": "Product A", "total_profit": 300},
            {"title": "Product B", "total_profit": 100},
        ],
        "customers": [
            {"name": "Customer A", "total_revenue": 700},
        ],
        "snapshots": [
            {"total_revenue": 800},
            {"total_revenue": 700},
        ],
    }


def test_store_revenue_selects_store_data(sample_data):
    result = select_relevant_data(
        intent="store_revenue",
        store_data=sample_data["store"],
    )

    assert result["store"]["total_revenue"] == 1000
    assert "products" not in result
    assert "customers" not in result


def test_product_profitability_selects_products(sample_data):
    result = select_relevant_data(
        intent="product_profitability",
        store_data=sample_data["store"],
        product_data=sample_data["products"],
    )

    assert len(result["products"]) == 2
    assert "customers" not in result


def test_customer_count_uses_customer_total(sample_data):
    result = select_relevant_data(
        intent="customer_count",
        store_data=sample_data["store"],
        customer_data={
            "customers": sample_data["customers"],
            "total_customers": 12,
        },
    )

    assert result["customer_count"] == 12


def test_inventory_defaults_to_lowest_direction(sample_data):
    result = select_relevant_data(
        intent="inventory",
        store_data=sample_data["store"],
        product_data=sample_data["products"],
    )

    assert result["direction"] == "lowest"


def test_unknown_intent_returns_available_data(sample_data):
    result = select_relevant_data(
        intent="unknown",
        store_data=sample_data["store"],
        product_data=sample_data["products"],
        customer_data=sample_data["customers"],
        historical_snapshots=sample_data["snapshots"],
    )

    assert "store" in result
    assert "products" in result
    assert "customers" in result
    assert "historical_snapshots" in result


# ---------------------------------------------------------
# ANSWER GENERATION
# ---------------------------------------------------------

def test_store_revenue_answer():
    result = answer_business_question(
        "store_revenue",
        {
            "store": {
                "total_revenue": 1000,
                "total_orders": 10,
                "total_profit": 400,
            }
        },
    )

    assert result["evidence"]["total_revenue"] == 1000
    assert result["evidence"]["total_orders"] == 10
    assert result["evidence"]["total_profit"] == 400
    assert "1000.00" in result["answer"]


def test_missing_profit_is_reported_as_unavailable():
    result = answer_business_question(
        "store_revenue",
        {
            "store": {
                "total_revenue": 1000,
                "total_orders": 10,
                "total_profit": None,
            }
        },
    )

    assert result["evidence"]["total_profit"] is None
    assert "unavailable" in result["answer"]


def test_average_order_value_is_calculated():
    result = answer_business_question(
        "average_order_value",
        {
            "store": {
                "total_revenue": 1000,
                "total_orders": 10,
            }
        },
    )

    assert result["evidence"]["average_order_value"] == 100


def test_product_profitability_selects_most_profitable():
    result = answer_business_question(
        "product_profitability",
        {
            "products": [
                {
                    "product_name": "Product A",
                    "total_profit": 100,
                    "total_revenue": 300,
                    "total_cost": 200,
                    "profit_margin_percentage": 33.33,
                    "units_sold": 10,
                    "current_stock": 5,
                },
                {
                    "product_name": "Product B",
                    "total_profit": 300,
                    "total_revenue": 600,
                    "total_cost": 300,
                    "profit_margin_percentage": 50,
                    "units_sold": 20,
                    "current_stock": 8,
                },
            ]
        },
    )

    assert result["evidence"]["product_name"] == "Product B"
    assert result["evidence"]["total_profit"] == 300


def test_incomplete_product_costs_do_not_report_profit():
    result = answer_business_question(
        "product_profitability",
        {
            "products": [
                {
                    "product_name": "Product A",
                    "total_profit": None,
                }
            ]
        },
    )

    assert result["evidence"] == {}
    assert "incomplete" in result["answer"]


def test_customer_count_returns_correct_total():
    result = answer_business_question(
        "customer_count",
        {"customer_count": 25},
    )

    assert result["evidence"]["total_customers"] == 25


def test_inventory_returns_lowest_stock_product():
    result = answer_business_question(
        "inventory",
        {
            "direction": "lowest",
            "products": [
                {
                    "product_name": "Product A",
                    "current_stock": 20,
                    "units_sold": 5,
                    "total_profit": 100,
                },
                {
                    "product_name": "Product B",
                    "current_stock": 3,
                    "units_sold": 10,
                    "total_profit": 200,
                },
            ],
        },
    )

    assert result["evidence"]["product_name"] == "Product B"
    assert result["evidence"]["current_stock"] == 3


def test_unknown_intent_returns_fallback_answer():
    result = answer_business_question(
        "unknown",
        {},
    )

    assert result["intent"] == "unknown"
    assert "could not determine" in result["answer"]
