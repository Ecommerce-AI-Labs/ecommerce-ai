import json

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.security import get_current_user
from app.saas_models import IntegrationConnectionDB
from app.services.encryption import encrypt_secret
from app.tenant_access import (
    ensure_business_permission,
    require_store_access,
)


router = APIRouter(
    prefix="/integrations",
    tags=["Integrations"],
)


SUPPORTED_PROVIDERS = {
    "shopify",
    "stripe",
    "google_analytics",
    "meta_ads",
    "google_ads",
    "slack",
    "whatsapp",
}


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


class ConnectionRequest(BaseModel):
    store_id: int = Field(gt=0)

    provider: str = Field(
        min_length=1,
        max_length=40,
    )

    credentials: dict

    scopes: list[str] = Field(
        default_factory=list,
    )


def _require_integration_management(
    store_id: int,
    user: dict,
    db: Session,
) -> dict:
    access = require_store_access(
        store_id,
        user,
        db,
    )

    ensure_business_permission(
        access,
        "manage_integrations",
    )

    return access


@router.post("/connections", status_code=201)
def save_connection(
    payload: ConnectionRequest,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    access = _require_integration_management(
        payload.store_id,
        user,
        db,
    )

    provider = payload.provider.strip().lower()

    if provider not in SUPPORTED_PROVIDERS:
        raise HTTPException(
            status_code=422,
            detail="Unsupported integration provider",
        )

    if not payload.credentials:
        raise HTTPException(
            status_code=422,
            detail="Integration credentials cannot be empty",
        )

    encrypted_credentials = encrypt_secret(
        json.dumps(payload.credentials)
    )

    row = (
        db.query(IntegrationConnectionDB)
        .filter_by(
            store_id=payload.store_id,
            provider=provider,
        )
        .first()
    )

    if row:
        row.credentials_encrypted = encrypted_credentials
        row.scopes = payload.scopes
        row.status = "configured"
        row.last_error = None

    else:
        row = IntegrationConnectionDB(
            store_id=payload.store_id,
            provider=provider,
            credentials_encrypted=encrypted_credentials,
            scopes=payload.scopes,
            status="configured",
        )

        db.add(row)

    try:
        db.commit()
        db.refresh(row)

    except Exception:
        db.rollback()
        raise

    return {
        "id": row.id,
        "store_id": row.store_id,
        "business_id": access["business_id"],
        "provider": row.provider,
        "status": row.status,
    }


@router.get("/connections/{store_id}")
def list_connections(
    store_id: int,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    access = require_store_access(
        store_id,
        user,
        db,
    )

    ensure_business_permission(
        access,
        "view_business",
    )

    rows = (
        db.query(IntegrationConnectionDB)
        .filter(
            IntegrationConnectionDB.store_id == store_id
        )
        .order_by(IntegrationConnectionDB.id.asc())
        .all()
    )

    return {
        "connections": [
            {
                "id": row.id,
                "provider": row.provider,
                "status": row.status,
                "scopes": row.scopes,
                "last_synced_at": row.last_synced_at,
                "last_error": row.last_error,
            }
            for row in rows
        ]
    }