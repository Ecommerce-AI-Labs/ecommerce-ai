from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy.orm import Session

from app.saas_models import ReportDB, StoreDB


SUPPORTED_REPORT_TYPES = {
    "business_summary",
    "sales_summary",
    "product_performance",
    "customer_summary",
    "inventory_summary",
}


def create_report(
    db: Session,
    *,
    business_id: int,
    user_id: str,
    report_type: str,
    title: str,
    parameters: dict[str, Any] | None = None,
) -> ReportDB:
    report = ReportDB(
        business_id=business_id,
        created_by=user_id,
        report_type=report_type,
        title=title,
        parameters=parameters or {},
        result=None,
        status="pending",
    )
    db.add(report)
    db.flush()
    return report


def complete_report(db: Session, report: ReportDB, result: dict[str, Any]) -> ReportDB:
    report.result = result
    report.status = "completed"
    report.completed_at = datetime.utcnow()
    db.add(report)
    db.flush()
    return report


def fail_report(db: Session, report: ReportDB, error_message: str) -> ReportDB:
    report.result = {"error": error_message}
    report.status = "failed"
    report.completed_at = datetime.utcnow()
    db.add(report)
    db.flush()
    return report


def generate_business_report(
    db: Session,
    *,
    business_id: int,
    report_type: str,
    parameters: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Build a synchronous, data-backed report for the MVP."""
    if report_type not in SUPPORTED_REPORT_TYPES:
        raise ValueError(
            f"Unsupported report_type. Choose one of: {', '.join(sorted(SUPPORTED_REPORT_TYPES))}"
        )

    from integrations.shopify.ai_adapter import get_shopify_ai_data

    stores = (
        db.query(StoreDB)
        .filter(StoreDB.business_id == business_id, StoreDB.is_active.is_(True))
        .order_by(StoreDB.id.asc())
        .all()
    )
    if not stores:
        return {
            "status": "insufficient_data",
            "message": "No active stores are connected to this business.",
            "store_count": 0,
            "report_type": report_type,
        }

    store_results = []
    for store in stores:
        if (store.platform or "").lower() != "shopify":
            continue
        ai_data = get_shopify_ai_data(db, store.id)
        store_results.append({
            "store_id": store.id,
            "store_name": store.name,
            "store_summary": ai_data["store_data"]["store_summary"],
            "products": {"products": ai_data["product_data"]["products"]},
            "customers": {"customers": ai_data["customer_data"]["customers"]},
            "data_quality": ai_data["data_quality"],
        })

    if not store_results:
        return {
            "status": "insufficient_data",
            "message": "No supported Shopify stores are connected to this business.",
            "store_count": 0,
            "report_type": report_type,
        }

    summaries = [item.get("store_summary", {}) for item in store_results]
    revenue = sum(float(item.get("total_revenue") or 0) for item in summaries)
    orders = sum(int(item.get("total_orders") or 0) for item in summaries)
    all_costs_known = all(item.get("total_cost") is not None for item in summaries)
    cost = sum(float(item.get("total_cost") or 0) for item in summaries) if all_costs_known else None
    profit = revenue - cost if cost is not None else None
    products = [
        {**product, "store_id": item["store_id"], "store_name": item["store_name"]}
        for item in store_results
        for product in (item.get("products", {}).get("products", []))
    ]
    customers = [
        {**customer, "store_id": item["store_id"]}
        for item in store_results
        for customer in (item.get("customers", {}).get("customers", []))
    ]
    data_quality = {
        "cost_data_complete": all(item.get("cost_data_complete", False) for item in summaries),
        "stores_included": len(store_results),
        "stores_skipped": len(stores) - len(store_results),
    }

    if report_type == "sales_summary":
        result = {
            "status": "completed",
            "report_type": report_type,
            "total_revenue": round(revenue, 2),
            "total_orders": orders,
            "average_order_value": round(revenue / orders, 2) if orders else None,
            "stores": [{"store_id": item["store_id"], "store_name": item["store_name"], "summary": item["store_summary"]} for item in store_results],
            "data_quality": data_quality,
        }
    elif report_type == "product_performance":
        result = {
            "status": "completed",
            "report_type": report_type,
            "products": sorted(products, key=lambda row: float(row.get("total_revenue") or 0), reverse=True),
            "data_quality": data_quality,
        }
    elif report_type == "inventory_summary":
        result = {
            "status": "completed",
            "report_type": report_type,
            "products": [
                row for row in products
                if row.get("current_stock") is not None
            ],
            "unknown_inventory_product_count": sum(1 for row in products if row.get("current_stock") is None),
            "data_quality": data_quality,
        }
    elif report_type == "customer_summary":
        result = {
            "status": "completed",
            "report_type": report_type,
            "customer_count": len(customers),
            "customers": sorted(customers, key=lambda row: float(row.get("total_spend") or 0), reverse=True),
            "data_quality": data_quality,
        }
    else:
        result = {
            "status": "completed",
            "report_type": report_type,
            "store_count": len(store_results),
            "total_revenue": round(revenue, 2),
            "total_cost": round(cost, 2) if cost is not None else None,
            "total_profit": round(profit, 2) if profit is not None else None,
            "total_orders": orders,
            "average_order_value": round(revenue / orders, 2) if orders else None,
            "profit_margin_percentage": round((profit / revenue) * 100, 2) if profit is not None and revenue > 0 else None,
            "products": sorted(products, key=lambda row: float(row.get("total_revenue") or 0), reverse=True)[:10],
            "customer_count": len(customers),
            "data_quality": data_quality,
        }
    return result


def get_business_reports(db: Session, business_id: int, limit: int = 50) -> list[ReportDB]:
    return (
        db.query(ReportDB)
        .filter(ReportDB.business_id == business_id)
        .order_by(ReportDB.created_at.desc())
        .limit(limit)
        .all()
    )


def get_report(db: Session, business_id: int, report_id: int) -> ReportDB | None:
    return (
        db.query(ReportDB)
        .filter(ReportDB.business_id == business_id, ReportDB.id == report_id)
        .first()
    )
