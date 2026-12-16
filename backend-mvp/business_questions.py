from __future__ import annotations

from typing import Any


def generate_business_questions(
    store_data: dict[str, Any],
    product_data: dict[str, Any] | None = None,
    customer_data: dict[str, Any] | None = None,
    historical_snapshots: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """Return relevant follow-up questions based on available data."""
    products = (product_data or {}).get("products", [])
    customers = (customer_data or {}).get("customers", [])
    summary = (store_data or {}).get("store_summary", store_data or {})
    snapshots = historical_snapshots or []
    questions: list[dict[str, Any]] = []

    if summary.get("total_revenue") is not None:
        questions.append({
            "category": "revenue",
            "question": "Which products and customers contribute most to revenue?",
            "reason": "Identify the main sources of recorded sales.",
        })
    if summary.get("total_profit") is not None:
        questions.append({
            "category": "profitability",
            "question": "Which products generate the most profit rather than just revenue?",
            "reason": "Revenue and profitability are different measures.",
        })
    if summary.get("total_orders") is not None:
        questions.append({
            "category": "average_order_value",
            "question": "What is happening to average order value over time?",
            "reason": "Average order value helps explain revenue per order.",
        })
    if products:
        questions.append({
            "category": "products",
            "question": "Which products combine strong sales, profit and available stock?",
            "reason": "Combining sales, cost and inventory gives a more complete product view.",
        })
        questions.append({
            "category": "inventory",
            "question": "Which products have low recorded stock relative to sales?",
            "reason": "Known stock and sales can help flag products to review.",
        })
    if customers:
        questions.append({
            "category": "customers",
            "question": "Which customers have the highest recorded lifetime spend?",
            "reason": "Customer spend helps identify high-value customer relationships.",
        })
    if len(snapshots) >= 2:
        questions.append({
            "category": "trends",
            "question": "What changed in revenue, orders and profit across recent snapshots?",
            "reason": "Historical snapshots make it possible to compare recorded periods.",
        })

    questions.append({
        "category": "strategy",
        "question": "What is the most important business issue to investigate next?",
        "reason": "Use the available evidence to prioritise the next analysis.",
    })
    return questions
