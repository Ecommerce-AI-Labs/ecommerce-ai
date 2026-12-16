from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy.orm import Session

from app.saas_models import AIConversationDB, AIMessageDB


def get_owned_conversation(
    db: Session,
    *,
    conversation_id: int,
    business_id: int,
    user_id: str,
) -> AIConversationDB | None:
    return (
        db.query(AIConversationDB)
        .filter(
            AIConversationDB.id == conversation_id,
            AIConversationDB.business_id == business_id,
            AIConversationDB.user_id == user_id,
            AIConversationDB.is_archived.is_(False),
        )
        .first()
    )


def create_conversation(
    db: Session,
    *,
    business_id: int,
    user_id: str,
    title: str,
) -> AIConversationDB:
    clean_title = " ".join((title or "New conversation").split())[:200]
    row = AIConversationDB(
        business_id=business_id,
        user_id=user_id,
        title=clean_title or "New conversation",
    )
    db.add(row)
    db.flush()
    return row


def add_message(
    db: Session,
    *,
    conversation: AIConversationDB,
    role: str,
    content: str,
    evidence: dict[str, Any] | None = None,
    confidence: float | None = None,
) -> AIMessageDB:
    if role not in {"user", "assistant", "system"}:
        raise ValueError("Unsupported conversation message role")
    message = AIMessageDB(
        conversation_id=conversation.id,
        business_id=conversation.business_id,
        user_id=conversation.user_id,
        role=role,
        content=content,
        evidence=evidence or {},
        confidence=confidence,
    )
    db.add(message)
    conversation.updated_at = datetime.utcnow()
    db.flush()
    return message


def get_recent_messages(
    db: Session,
    conversation_id: int,
    *,
    limit: int = 12,
) -> list[dict[str, Any]]:
    rows = (
        db.query(AIMessageDB)
        .filter(AIMessageDB.conversation_id == conversation_id)
        .order_by(AIMessageDB.created_at.desc(), AIMessageDB.id.desc())
        .limit(max(1, min(limit, 30)))
        .all()
    )
    rows.reverse()
    return [
        {
            "role": row.role,
            "content": row.content,
            "evidence": row.evidence or {},
            "confidence": row.confidence,
            "created_at": row.created_at.isoformat() if row.created_at else None,
        }
        for row in rows
    ]


def list_conversations(
    db: Session,
    *,
    business_id: int,
    user_id: str,
    limit: int = 30,
) -> list[AIConversationDB]:
    return (
        db.query(AIConversationDB)
        .filter(
            AIConversationDB.business_id == business_id,
            AIConversationDB.user_id == user_id,
            AIConversationDB.is_archived.is_(False),
        )
        .order_by(AIConversationDB.updated_at.desc())
        .limit(max(1, min(limit, 100)))
        .all()
    )


def contextualize_follow_up(question: str, history: list[dict[str, Any]]) -> str:
    """Attach the previous user question to short follow-ups without exposing other threads."""
    clean = " ".join((question or "").split())
    if not history:
        return clean
    normalized = clean.lower()
    follow_up_starts = (
        "what about", "how about", "and ", "why is that", "why did that",
        "tell me more", "which one", "what does that", "how does that",
    )
    if not normalized.startswith(follow_up_starts):
        return clean
    previous_user = next(
        (item.get("content", "") for item in reversed(history) if item.get("role") == "user"),
        "",
    )
    if not previous_user:
        return clean
    return f"Regarding this previous business question: {previous_user}. Follow-up: {clean}"
