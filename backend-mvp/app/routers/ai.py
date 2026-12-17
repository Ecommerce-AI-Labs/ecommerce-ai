from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.config import settings  # retained for runtime provider configuration and compatibility
from app.models import StoreSnapshotDB
from app.saas_models import StoreDB
from app.security import get_current_user
from app.services.ai_orchestrator import process_business_question
from app.services.analytics_snapshots import get_store_snapshots
from app.services.conversation_memory import (
    add_message,
    contextualize_follow_up,
    create_conversation,
    get_owned_conversation,
    get_recent_messages,
    list_conversations,
)
from app.services.forecasting import forecast_store_snapshots
from app.tenant_access import ensure_business_permission, require_business_access

router = APIRouter(prefix="/ai", tags=["AI Assistant"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class AskRequest(BaseModel):
    business_id: int = Field(gt=0)
    question: str = Field(min_length=2, max_length=4000)
    conversation_id: int | None = Field(default=None, gt=0)


def _get_business_stores(db: Session, business_id: int):
    return (
        db.query(StoreDB)
        .filter(StoreDB.business_id == business_id, StoreDB.is_active.is_(True))
        .order_by(StoreDB.id.asc())
        .all()
    )


def _conversation_product_context(history: list[dict[str, Any]]) -> str | None:
    for message in reversed(history):
        if message.get("role") != "assistant":
            continue
        evidence = message.get("evidence") or {}
        for analysis in evidence.get("analyses", []):
            values = analysis.get("values") or {}
            if values.get("product_name"):
                return str(values["product_name"])
    return None


@router.post("/ask")
def ask_business(
    payload: AskRequest,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    access = require_business_access(payload.business_id, user, db)
    ensure_business_permission(access, "view_business")
    user_id = str(user.get("sub") or "")

    stores = _get_business_stores(db, payload.business_id)
    if not stores:
        return {
            "answer": "This business has no connected stores yet.",
            "source": "business_data",
        }
    if len(stores) != 1:
        raise HTTPException(
            status_code=409,
            detail="AI analytics currently requires exactly one active store per business.",
        )

    store = stores[0]
    if (store.platform or "").lower() != "shopify":
        raise HTTPException(status_code=409, detail="AI analytics currently supports Shopify stores.")

    conversation = None
    history: list[dict[str, Any]] = []
    try:
        from integrations.shopify.ai_adapter import get_shopify_ai_data

        if payload.conversation_id is not None:
            conversation = get_owned_conversation(
                db,
                conversation_id=payload.conversation_id,
                business_id=payload.business_id,
                user_id=user_id,
            )
            if conversation is None:
                raise HTTPException(status_code=404, detail="Conversation not found")
            history = get_recent_messages(db, conversation.id, limit=12)
        else:
            conversation = create_conversation(
                db,
                business_id=payload.business_id,
                user_id=user_id,
                title=payload.question[:180],
            )

        ai_data = get_shopify_ai_data(db, store.id)
        effective_question = contextualize_follow_up(payload.question, history)
        product_context = _conversation_product_context(history)
        if product_context and payload.question.lower().startswith(("what about", "how about", "and ")):
            effective_question = f"{payload.question} for product {product_context}"

        result = process_business_question(
            question=effective_question,
            store_data=ai_data["store_data"],
            product_data=ai_data["product_data"],
            customer_data=ai_data["customer_data"],
            historical_snapshots=ai_data["historical_snapshots"],
        )

        add_message(
            db,
            conversation=conversation,
            role="user",
            content=payload.question,
        )
        add_message(
            db,
            conversation=conversation,
            role="assistant",
            content=result["answer"],
            evidence=result.get("evidence"),
            confidence=result.get("confidence"),
        )
        db.commit()

        return {
            "answer": result["answer"],
            "source": result["source"],
            "understanding": result["understanding"],
            "analyses": result["analyses"],
            "evidence": result["evidence"],
            "confidence": result["confidence"],
            "recommendations": result["recommendations"],
            "suggested_questions": result["suggested_questions"],
            "insights": result["insights"],
            "automated_insights": result.get("automated_insights", {}),
            "product_intelligence": result.get("product_intelligence", {}),
            "customer_intelligence": result.get("customer_intelligence", {}),
            "hybrid_status": result.get("hybrid_status", "not_available"),
            "ai_task_plan": result.get("ai_task_plan"),
            "conversation_id": conversation.id,
            "data_quality": ai_data["data_quality"],
        }
    except HTTPException:
        db.rollback()
        raise
    except Exception as exc:
        db.rollback()
        raise HTTPException(
            status_code=502,
            detail="AI assistant could not process this request",
        ) from exc


@router.get("/conversations")
def get_conversations(
    business_id: int = Query(gt=0),
    limit: int = Query(default=30, ge=1, le=100),
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    access = require_business_access(business_id, user, db)
    ensure_business_permission(access, "view_business")
    rows = list_conversations(
        db,
        business_id=business_id,
        user_id=str(user["sub"]),
        limit=limit,
    )
    return {
        "conversations": [
            {
                "id": row.id,
                "business_id": row.business_id,
                "title": row.title,
                "created_at": row.created_at,
                "updated_at": row.updated_at,
            }
            for row in rows
        ]
    }


@router.get("/conversations/{conversation_id}")
def get_conversation(
    conversation_id: int,
    business_id: int = Query(gt=0),
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    access = require_business_access(business_id, user, db)
    ensure_business_permission(access, "view_business")
    conversation = get_owned_conversation(
        db,
        conversation_id=conversation_id,
        business_id=business_id,
        user_id=str(user["sub"]),
    )
    if conversation is None:
        raise HTTPException(status_code=404, detail="Conversation not found")
    messages = get_recent_messages(db, conversation.id, limit=30)
    return {
        "id": conversation.id,
        "business_id": conversation.business_id,
        "title": conversation.title,
        "messages": messages,
    }


@router.get("/forecast/{business_id}")
def forecast_business(
    business_id: int,
    periods: int = Query(default=6, ge=1, le=36),
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    access = require_business_access(business_id, user, db)
    ensure_business_permission(access, "view_reports")
    stores = _get_business_stores(db, business_id)
    if len(stores) != 1:
        return {
            "business_id": business_id,
            "available": False,
            "reason": "A reliable forecast currently requires exactly one active store.",
        }
    store = stores[0]
    snapshots = get_store_snapshots(db, store.id, limit=90)
    legacy_snapshots = (
        db.query(StoreSnapshotDB)
        .filter(StoreSnapshotDB.store_id == store.id)
        .order_by(StoreSnapshotDB.snapshot_date.asc())
        .all()
    )
    return {
        "business_id": business_id,
        "store_id": store.id,
        **forecast_store_snapshots(snapshots or legacy_snapshots, periods),
    }

