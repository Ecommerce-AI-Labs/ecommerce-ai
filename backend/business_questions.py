from typing import Any


# ==========================================
# BUSINESS QUESTION ENGINE
# ==========================================

def generate_business_questions(
    store_data: dict[str, Any],
    product_data: dict[str, Any] | None = None,
    customer_data: dict[str, Any] | None = None,
    historical_snapshots: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:

    product_data = product_data or {}
    customer_data = customer_data or {}
    historical_snapshots = historical_snapshots or []

    products = product_data.get("products", [])
    customers = customer_data.get("customers", [])

    store_summary = store_data.get(
        "store_summary",
        {}
    )

    revenue = store_summary.get(
        "total_revenue",
        0
    )

    profit = store_summary.get(
        "total_profit",
        0
    )

    orders = store_summary.get(
        "total_orders",
        0
    )

    average_order_value = store_summary.get(
        "average_order_value",
        0
    )

    questions = []

    # ==========================================
    # REVENUE QUESTIONS
    # ==========================================

    if revenue > 0:

        questions.append({
            "category": "revenue",
            "question": (
                "Which products and customers are "
                "contributing most to revenue?"
            ),
            "reason": (
                "Understanding the main revenue drivers "
                "helps identify where sales are coming from."
            ),
        })

    # ==========================================
    # PROFIT QUESTIONS
    # ==========================================

    if profit > 0:

        questions.append({
            "category": "profitability",
            "question": (
                "Which products are generating the most "
                "profit rather than just the most revenue?"
            ),
            "reason": (
                "High revenue does not always mean high "
                "profitability."
            ),
        })

    # ==========================================
    # AOV QUESTIONS
    # ==========================================

    if orders > 0:

        questions.append({
            "category": "average_order_value",
            "question": (
                "What factors are influencing the store's "
                "average order value?"
            ),
            "reason": (
                "AOV helps measure how much customers "
                "spend per order."
            ),
        })

    # ==========================================
    # PRODUCT QUESTIONS
    # ==========================================

    if products:

        questions.append({
            "category": "products",
            "question": (
                "Which products should receive more "
                "attention based on sales, profit, "
                "margin, and inventory?"
            ),
            "reason": (
                "Combining product performance with "
                "inventory levels can reveal opportunities "
                "and risks."
            ),
        })

    # ==========================================
    # INVENTORY QUESTIONS
    # ==========================================

    if products:

        questions.append({
            "category": "inventory",
            "question": (
                "Which products are most likely to require "
                "restocking or inventory management?"
            ),
            "reason": (
                "Inventory availability can affect future "
                "sales and customer demand."
            ),
        })

    # ==========================================
    # CUSTOMER QUESTIONS
    # ==========================================

    if customers:

        questions.append({
            "category": "customers",
            "question": (
                "Which customers generate the most revenue "
                "and profit?"
            ),
            "reason": (
                "Customer-level analysis can reveal "
                "valuable purchasing patterns."
            ),
        })

        questions.append({
            "category": "retention",
            "question": (
                "Which customers are returning and which "
                "customers have only purchased once?"
            ),
            "reason": (
                "Repeat purchasing behavior can help "
                "identify retention opportunities."
            ),
        })

    # ==========================================
    # HISTORICAL QUESTIONS
    # ==========================================

    if len(historical_snapshots) >= 2:

        questions.append({
            "category": "trends",
            "question": (
                "What has changed in the store's performance "
                "over time?"
            ),
            "reason": (
                "Historical data can reveal trends that "
                "are not visible from one snapshot."
            ),
        })

    # ==========================================
    # AOV VS ORDER VOLUME
    # ==========================================

    if len(historical_snapshots) >= 2:

        questions.append({
            "category": "growth",
            "question": (
                "Is revenue growth coming from more orders, "
                "higher order values, or both?"
            ),
            "reason": (
                "Understanding the source of growth helps "
                "explain how the business is expanding."
            ),
        })

    # ==========================================
    # GENERAL STRATEGIC QUESTION
    # ==========================================

    questions.append({
        "category": "strategy",
        "question": (
            "What is the most important business issue "
            "the store should investigate next?"
        ),
        "reason": (
            "A good analytics system should help identify "
            "which issue deserves attention first."
        ),
    })

    return questions