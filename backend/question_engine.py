from typing import Any


# ==========================================
# QUESTION UNDERSTANDING ENGINE
# ==========================================

def understand_question(
    question: str
) -> dict[str, Any]:

    question = question.lower().strip()

    # ==========================================
    # MULTI-FACTOR PROFIT GROWTH
    # ==========================================

    profit_growth_words = [
        "profit growth",
        "profit growing",
        "profits growing",
        "profit increased",
        "profits increased",
        "profit increasing",
        "profits increasing",
        "profit change",
        "profits change",
        "profit changed",
        "profits changed",
        "what is driving my profit",
        "what is driving my profits",
        "what is causing my profit",
        "what is causing my profits",
        "why is my profit growing",
        "why are my profits growing",
        "why did my profit change",
        "why did my profits change",
    ]

    product_words = [
        "product",
        "products",
        "item",
        "items",
        "sku",
    ]

    if (
        any(word in question for word in profit_growth_words)
        and any(word in question for word in product_words)
    ):
        return {
            "intent": "profit_growth_product_analysis",
            "category": "profitability",
            "confidence": 1.0,
        }

    # ==========================================
    # PRODUCT PROFITABILITY
    # ==========================================

    profit_words = [
        "profit",
        "profitable",
        "profitability",
        "money",
        "earning",
        "earnings",
        "makes the most",
        "making the most",
    ]

    if (
        any(word in question for word in product_words)
        and any(word in question for word in profit_words)
    ):
        return {
            "intent": "product_profitability",
            "category": "products",
            "confidence": 1.0,
        }

    # ==========================================
    # PRODUCT REVENUE
    # ==========================================

    revenue_words = [
        "revenue",
        "sales",
        "selling",
        "sold",
        "turnover",
    ]

    if (
        any(word in question for word in product_words)
        and any(word in question for word in revenue_words)
    ):
        return {
            "intent": "product_revenue",
            "category": "products",
            "confidence": 1.0,
        }

    # ==========================================
    # INVENTORY
    # ==========================================

    inventory_words = [
        "inventory",
        "stock",
        "restock",
        "restocking",
        "reorder",
        "reordering",
        "running out",
        "low stock",
        "sold out",
    ]

    if any(word in question for word in inventory_words):

        # Highest inventory
        if any(word in question for word in [
            "most",
            "highest",
            "largest",
            "maximum",
            "max",
            "most inventory",
            "most stock",
        ]):
            return {
                "intent": "inventory",
                "category": "inventory",
                "direction": "highest",
                "confidence": 1.0,
            }

        # Lowest inventory
        if any(word in question for word in [
            "least",
            "lowest",
            "smallest",
            "minimum",
            "min",
            "least inventory",
            "least stock",
            "low stock",
            "running out",
            "sold out",
        ]):
            return {
                "intent": "inventory",
                "category": "inventory",
                "direction": "lowest",
                "confidence": 1.0,
            }

        return {
            "intent": "inventory",
            "category": "inventory",
            "direction": "default",
            "confidence": 1.0,
        }

    # ==========================================
    # STORE REVENUE
    # ==========================================

    store_revenue_words = [
        "how much revenue",
        "total revenue",
        "our revenue",
        "we generate",
        "we generated",
        "revenue did we",
        "sales did we",
        "how much did we make",
        "how much money did we make",
        "total sales",
        "store revenue",
    ]

    if (
        any(word in question for word in store_revenue_words)
        or (
            "revenue" in question
            and not any(word in question for word in product_words)
        )
    ):
        return {
            "intent": "store_revenue",
            "category": "store",
            "confidence": 1.0,
        }

    # ==========================================
    # CUSTOMER COUNT
    # ==========================================

    customer_words = [
        "customer",
        "customers",
        "client",
        "clients",
        "buyer",
        "buyers",
    ]

    customer_count_words = [
        "how many",
        "number of",
        "count",
        "total",
        "do we have",
        "have",
    ]

    if (
        any(word in question for word in customer_words)
        and any(word in question for word in customer_count_words)
    ):
        return {
            "intent": "customer_count",
            "category": "customers",
            "confidence": 1.0,
        }

    # ==========================================
    # AVERAGE ORDER VALUE
    # ==========================================

    aov_words = [
        "average order value",
        "average order",
        "aov",
        "average purchase value",
        "average basket value",
        "average transaction value",
    ]

    if any(word in question for word in aov_words):
        return {
            "intent": "average_order_value",
            "category": "store",
            "confidence": 1.0,
        }

    # ==========================================
    # CUSTOMER VALUE
    # ==========================================

    customer_value_words = [
        "valuable",
        "value",
        "spend",
        "spent",
        "revenue",
        "profit",
        "profitable",
        "worth",
        "best customer",
        "top customer",
    ]

    if (
        any(word in question for word in customer_words)
        and any(word in question for word in customer_value_words)
    ):
        return {
            "intent": "customer_value",
            "category": "customers",
            "confidence": 1.0,
        }

    # ==========================================
    # PROFIT TREND
    # ==========================================

    if any(word in question for word in profit_growth_words):
        return {
            "intent": "profit_trend",
            "category": "trends",
            "confidence": 1.0,
        }

    # ==========================================
    # REVENUE TREND
    # ==========================================

    trend_words = [
        "change",
        "changed",
        "trend",
        "growth",
        "grew",
        "growing",
        "increased",
        "increasing",
        "decreased",
        "decreasing",
        "over time",
        "recently",
        "recent",
        "historically",
    ]

    if (
        "revenue" in question
        and any(word in question for word in trend_words)
    ):
        return {
            "intent": "revenue_trend",
            "category": "trends",
            "confidence": 1.0,
        }

    # ==========================================
    # STORE PROFITABILITY
    # ==========================================

    store_words = [
        "store",
        "business",
        "company",
        "shop",
    ]

    if (
        any(word in question for word in store_words)
        and any(word in question for word in [
            "profit",
            "profitable",
            "profitability",
            "margin",
        ])
    ):
        return {
            "intent": "store_profitability",
            "category": "profitability",
            "confidence": 1.0,
        }

    # ==========================================
    # GENERAL PROFITABILITY
    # ==========================================

    if any(word in question for word in [
        "profit margin",
        "profitability",
        "how profitable",
    ]):
        return {
            "intent": "store_profitability",
            "category": "profitability",
            "confidence": 0.9,
        }

    # ==========================================
    # STORE PERFORMANCE
    # ==========================================

    performance_words = [
        "performing",
        "performance",
        "doing",
        "health",
        "healthy",
        "overall",
        "summary",
    ]

    if (
        any(word in question for word in store_words)
        or any(word in question for word in performance_words)
    ):
        return {
            "intent": "store_performance",
            "category": "store",
            "confidence": 0.8,
        }

    # ==========================================
    # UNKNOWN
    # ==========================================

    return {
        "intent": "unknown",
        "category": "unknown",
        "confidence": 0.0,
    }