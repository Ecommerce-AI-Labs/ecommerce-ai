
from __future__ import annotations

import re
from typing import Any


def _normalize(question: str) -> str:
    question = (question or "").lower().strip()
    question = re.sub(r"[^a-z0-9\s'-]", " ", question)
    return re.sub(r"\s+", " ", question)


def _result(
    intent: str,
    category: str,
    confidence: float = 1.0,
    **extra: Any,
) -> dict[str, Any]:
    return {
        "intent": intent,
        "category": category,
        "confidence": confidence,
        **extra,
    }


def understand_question(question: str) -> dict[str, Any]:
    """
    Identify the business analytics intent behind a user's question.

    The result is used by data_selector.py and query_engine.py.
    """

    text = _normalize(question)

    if not text:
        return _result("unknown", "unknown", 0.0)

    words = set(text.split())

    has_product = bool(
        words.intersection({
            "product", "products", "item", "items",
            "sku", "skus",
        })
    )

    has_customer = bool(
        words.intersection({
            "customer", "customers", "client", "clients",
            "buyer", "buyers",
        })
    )

    has_profit = bool(
        words.intersection({
            "profit", "profits", "profitable",
            "profitability", "margin", "margins",
            "earnings",
        })
    )

    has_revenue = bool(
        words.intersection({
            "revenue", "sales", "selling", "sold",
            "turnover",
        })
    )

    # Product profitability and profit-growth questions.
    if has_product and has_profit:
        if any(term in text for term in (
            "profit growth",
            "profit growing",
            "profits growing",
            "profit increased",
            "profits increased",
            "profit increasing",
            "profits increasing",
            "what is driving",
            "what drives",
            "why did",
            "why is",
            "over time",
            "changed",
            "change",
        )):
            return _result(
                "profit_growth_product_analysis",
                "profitability",
            )

        return _result(
            "product_profitability",
            "products",
        )

    # Product revenue and sales.
    if has_product and has_revenue:
        return _result(
            "product_revenue",
            "products",
        )

    # Inventory and stock questions.
    inventory_terms = {
        "inventory", "stock", "restock", "restocking",
        "reorder", "reordering", "soldout",
    }

    if words.intersection(inventory_terms) or (
        "running out" in text
        or "sold out" in text
        or "low stock" in text
    ):
        highest_terms = {
            "most", "highest", "largest", "maximum",
            "max", "fullest",
        }

        lowest_terms = {
            "least", "lowest", "smallest", "minimum",
            "min", "low", "fewest",
        }

        direction = "default"

        if words.intersection(highest_terms):
            direction = "highest"
        elif words.intersection(lowest_terms) or any(
            phrase in text
            for phrase in (
                "running out",
                "sold out",
                "low stock",
                "need to restock",
                "needs restocking",
            )
        ):
            direction = "lowest"

        return _result(
            "inventory",
            "inventory",
            direction=direction,
        )

    # Revenue trends.
    trend_terms = {
        "change", "changed", "trend", "growth", "grew",
        "growing", "increased", "increasing",
        "decreased", "decreasing", "recently",
        "historically",
    }

    if has_revenue and (
        words.intersection(trend_terms)
        or "over time" in text
    ):
        return _result("revenue_trend", "trends")

    # Profit trends.
    profit_trend_terms = {
        "change", "changed", "trend", "growth", "grew",
        "growing", "increased", "increasing",
        "decreased", "decreasing", "recently",
        "historically",
    }

    if has_profit and (
        words.intersection(profit_trend_terms)
        or "over time" in text
    ):
        return _result("profit_trend", "trends")

    # Store revenue.
    store_revenue_phrases = (
        "how much revenue",
        "total revenue",
        "store revenue",
        "total sales",
        "how much did we make",
        "how much money did we make",
        "revenue did we",
        "sales did we",
        "revenue generated",
    )

    if has_revenue and not has_product and not has_customer:
        return _result("store_revenue", "store")

    if any(phrase in text for phrase in store_revenue_phrases):
        return _result("store_revenue", "store")

    # Customer count.
    count_terms = {
        "many", "number", "count", "total",
    }

    if has_customer and (
        words.intersection(count_terms)
        or "do we have" in text
        or "how many" in text
    ):
        return _result("customer_count", "customers")

    # Average order value.
    aov_phrases = (
        "average order value",
        "average order",
        "average purchase value",
        "average basket value",
        "average transaction value",
    )

    if "aov" in words or any(
        phrase in text for phrase in aov_phrases
    ):
        return _result("average_order_value", "store")

    # Customer value.
    customer_value_terms = {
        "valuable", "value", "spend", "spent",
        "revenue", "profit", "profitable",
        "worth", "top", "best",
    }

    if has_customer and (
        words.intersection(customer_value_terms)
        or "best customer" in text
        or "top customer" in text
    ):
        return _result("customer_value", "customers")

    # Store profitability.
    store_terms = {
        "store", "business", "company", "shop",
    }

    if has_profit and (
        words.intersection(store_terms)
        or "how profitable" in text
        or "profit margin" in text
    ):
        return _result("store_profitability", "profitability")

    if "profit margin" in text or "how profitable" in text:
        return _result(
            "store_profitability",
            "profitability",
            confidence=0.9,
        )

    # General store performance.
    performance_terms = {
        "performing", "performance", "doing",
        "health", "healthy", "overall", "summary",
    }

    if words.intersection(store_terms) or words.intersection(
        performance_terms
    ):
        return _result(
            "store_performance",
            "store",
            confidence=0.8,
        )

    return _result("unknown", "unknown", 0.0)
