from typing import Any


# ==========================================
# DATA SELECTION ENGINE
# ==========================================

def select_relevant_data(
    intent: str,
    store_data: dict[str, Any],
    product_data: dict[str, Any] | None = None,
    customer_data: dict[str, Any] | None = None,
    historical_snapshots: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:

    product_data = product_data or {}
    customer_data = customer_data or {}
    historical_snapshots = historical_snapshots or []

    selected_data = {}

    # ==========================================
    # STORE DATA
    # ==========================================

    if intent in {
        "store_performance",
        "store_profitability",
        "profit_trend",
        "profit_growth_product_analysis",
    }:

        selected_data["store"] = store_data.get(
            "store_summary",
            {}
        )

    # ==========================================
    # PRODUCT DATA
    # ==========================================

    if intent in {
        "product_profitability",
        "product_revenue",
        "inventory",
        "profit_trend",
        "profit_growth_product_analysis",
    }:

        selected_data["products"] = product_data.get(
            "products",
            []
        )

    # ==========================================
    # CUSTOMER DATA
    # ==========================================

    if intent == "customer_value":

        selected_data["customers"] = customer_data.get(
            "customers",
            []
        )

    # ==========================================
    # HISTORICAL DATA
    # ==========================================

    if intent in {
        "revenue_trend",
        "profit_trend",
        "profit_growth_product_analysis",
    }:

        selected_data["historical_snapshots"] = (
            historical_snapshots
        )

    # ==========================================
    # UNKNOWN INTENT
    # ==========================================

    if intent == "unknown":

        selected_data = {
            "store": store_data.get(
                "store_summary",
                {}
            ),
            "products": product_data.get(
                "products",
                []
            ),
            "customers": customer_data.get(
                "customers",
                []
            ),
            "historical_snapshots":
                historical_snapshots,
        }

    return selected_data