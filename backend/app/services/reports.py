from datetime import datetime
from sqlalchemy.orm import Session
from app.saas_models import ReportDB, StoreDB
from app.models import StoreSnapshotDB


def create_report(db: Session, business_id: int, user_id: str,
                  report_type: str, title: str, parameters: dict | None = None) -> ReportDB:
    report = ReportDB(
        business_id=business_id, created_by=user_id,
        report_type=report_type, title=title,
        parameters=parameters or {}, status="processing",
    )
    db.add(report)
    db.flush()
    try:
        stores = db.query(StoreDB).filter_by(business_id=business_id, is_active=True).all()
        snapshots = db.query(StoreSnapshotDB).order_by(StoreSnapshotDB.snapshot_date.desc()).limit(30).all()
        report.result = {
            "business_id": business_id,
            "stores": [{"id": s.id, "name": s.name, "platform": s.platform} for s in stores],
            "latest_snapshots": [
                {"date": row.snapshot_date.isoformat(), "revenue": row.total_revenue,
                 "cost": row.total_cost, "profit": row.total_profit,
                 "orders": row.total_orders, "customers": row.total_customers,
                 "aov": row.average_order_value}
                for row in snapshots
            ],
            "generated_at": datetime.utcnow().isoformat(),
            "note": "Snapshot data is included only where it exists.",
        }
        report.status = "completed"
        report.completed_at = datetime.utcnow()
    except Exception:
        report.status = "failed"
        db.commit()
        raise
    db.commit()
    db.refresh(report)
    return report
