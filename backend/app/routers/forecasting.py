from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.security import get_current_user
from app.tenant_access import require_business_access


router = APIRouter(
    prefix="/forecasting",
    tags=["Forecasting"],
)


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


@router.get("/business/{business_id}")
def forecast_business(
    business_id: int,
    periods: int = Query(default=6, ge=1, le=36),
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    access = require_business_access(
        business_id,
        user,
        db,
    )

    # The existing historical snapshot structure does not yet
    # provide sufficiently reliable business-scoped history.
    # Do not mix records belonging to different businesses.
    return {
        "business_id": business_id,
        "available": False,
        "reason": (
            "Business-scoped historical snapshots are required "
            "before a reliable forecast can be returned."
        ),
        "periods_requested": periods,
    }