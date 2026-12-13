
import json

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.config import settings
from app.database import SessionLocal
from app.models import StoreSnapshotDB
from app.saas_models import StoreDB
from app.security import get_current_user
from app.services.forecasting import forecast_store_snapshots
from app.tenant_access import (
    ensure_business_permission,
    require_business_access,
)


router = APIRouter(
    prefix="/ai",
    tags=["AI Assistant"],
)


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


class AskRequest(BaseModel):
    business_id: int = Field(gt=0)

    question: str = Field(
        min_length=2,
        max_length=4000,
    )


def _get_business_stores(
    db: Session,
    business_id: int,
):
    return (
        db.query(StoreDB)
        .filter(
            StoreDB.business_id == business_id,
            StoreDB.is_active.is_(True),
        )
        .order_by(StoreDB.id.asc())
        .all()
    )


@router.post("/ask")
def ask_business(
    payload: AskRequest,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    access = require_business_access(
        payload.business_id,
        user,
        db,
    )

    ensure_business_permission(
        access,
        "view_business",
    )

    stores = _get_business_stores(
        db,
        payload.business_id,
    )

    if not stores:
        return {
            "answer": "This business has no connected stores yet.",
            "source": "business_data",
        }

    if len(stores) != 1:
        raise HTTPException(
            status_code=409,
            detail=(
                "AI analytics currently requires exactly one "
                "active store per business."
            ),
        )

    store = stores[0]

    if store.platform.lower() != "shopify":
        raise HTTPException(
            status_code=409,
            detail="AI analytics currently supports Shopify stores.",
        )

    try:
        from integrations.shopify.analytics import (
            get_shopify_analytics,
        )

        data = get_shopify_analytics(
            db,
            store.id,
        )

        if not settings.openai_api_key:
            from question_engine import understand_question
            from data_selector import select_relevant_data
            from query_engine import answer_business_question

            understanding = understand_question(
                payload.question
            )

            selected = select_relevant_data(
                intent=understanding.get(
                    "intent",
                    "unknown",
                ),
                store_data={
                    "store_summary": data["store_summary"],
                },
                product_data=data["products"],
                customer_data=data["customers"],
                historical_snapshots=[],
            )

            answer = answer_business_question(
                intent=understanding.get(
                    "intent",
                    "unknown",
                ),
                selected_data=selected,
            )

            return {
                "understanding": understanding,
                "answer": answer,
                "source": "local_analytics",
            }

        from openai import OpenAI

        client = OpenAI(
            api_key=settings.openai_api_key,
        )

        response = client.chat.completions.create(
            model=settings.openai_model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are an e-commerce business analyst. "
                        "Answer only from the supplied business data. "
                        "State when data is missing. "
                        "Do not invent metrics."
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        "Business data:\n"
                        + json.dumps(data, default=str)
                        + "\n\nQuestion: "
                        + payload.question
                    ),
                },
            ],
            temperature=0.2,
        )

        answer = response.choices[0].message.content

        return {
            "answer": answer,
            "source": "openai",
        }

    except HTTPException:
        raise

    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail="AI assistant could not process this request",
        ) from exc


@router.get("/forecast/{business_id}")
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

    ensure_business_permission(
        access,
        "view_reports",
    )

    stores = _get_business_stores(
        db,
        business_id,
    )

    if len(stores) != 1:
        return {
            "business_id": business_id,
            "available": False,
            "reason": (
                "A reliable forecast currently requires exactly "
                "one active store with store-scoped historical data."
            ),
        }

    store = stores[0]

    snapshots = (
        db.query(StoreSnapshotDB)
        .filter(
            StoreSnapshotDB.store_id == store.id
        )
        .order_by(
            StoreSnapshotDB.snapshot_date.asc()
        )
        .all()
    )

    return {
        "business_id": business_id,
        "store_id": store.id,
        **forecast_store_snapshots(
            snapshots,
            periods,
        ),
    }
