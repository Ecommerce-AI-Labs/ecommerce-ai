from __future__ import annotations
import os
import secrets
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.security import get_current_user
from app.saas_models import StoreDB, IntegrationConnectionDB, BusinessMembershipDB
from app.integrations.oauth import build_authorization_url, exchange_code
from app.services.encryption import encrypt_secret

router = APIRouter(prefix="/oauth", tags=["OAuth Integrations"])
PENDING: dict[str, dict] = {}


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/{provider}/authorize")
def authorize(provider: str, store_id: int, user: dict = Depends(get_current_user),
              db: Session = Depends(get_db)):
    provider = provider.lower()
    if provider not in {"google_analytics", "google_ads", "meta_ads", "slack"}:
        raise HTTPException(status_code=404, detail="OAuth provider not supported")
    store = db.query(StoreDB).filter_by(id=store_id, is_active=True).first()
    if not store:
        raise HTTPException(status_code=404, detail="Store not found")
    member = db.query(BusinessMembershipDB).filter_by(
        business_id=store.business_id, user_id=str(user["sub"])
    ).first()
    if not member or member.role not in {"owner", "admin", "manager"}:
        raise HTTPException(status_code=403, detail="Integration management permission required")
    prefix = provider.upper()
    client_id = os.getenv(f"{prefix}_CLIENT_ID")
    client_secret = os.getenv(f"{prefix}_CLIENT_SECRET")
    redirect_uri = os.getenv(f"{prefix}_REDIRECT_URI")
    if not client_id or not client_secret or not redirect_uri:
        raise HTTPException(status_code=503, detail=f"{provider} OAuth credentials are not configured")
    state = secrets.token_urlsafe(32)
    PENDING[state] = {
        "provider": provider, "store_id": store_id,
        "user_id": str(user["sub"]),
        "client_id": client_id, "client_secret": client_secret,
        "redirect_uri": redirect_uri,
        "expires_at": datetime.utcnow() + timedelta(minutes=10),
    }
    url = build_authorization_url(provider, client_id, redirect_uri, state)
    return {"authorization_url": url, "expires_in_seconds": 600}


@router.get("/{provider}/callback")
async def oauth_callback(provider: str, code: str = Query(min_length=1),
                         state: str = Query(min_length=16),
                         db: Session = Depends(get_db)):
    pending = PENDING.pop(state, None)
    if not pending or pending["provider"] != provider.lower():
        raise HTTPException(status_code=400, detail="Invalid or expired OAuth state")
    if pending["expires_at"] < datetime.utcnow():
        raise HTTPException(status_code=400, detail="OAuth state expired")
    try:
        tokens = await exchange_code(
            pending["provider"], code, pending["client_id"],
            pending["client_secret"], pending["redirect_uri"],
        )
        connection = db.query(IntegrationConnectionDB).filter_by(
            store_id=pending["store_id"], provider=pending["provider"]
        ).first()
        encrypted = encrypt_secret(__import__("json").dumps(tokens))
        if connection:
            connection.credentials_encrypted = encrypted
            connection.status = "connected"
            connection.last_error = None
            connection.scopes = str(tokens.get("scope", "")).split()
        else:
            connection = IntegrationConnectionDB(
                store_id=pending["store_id"], provider=pending["provider"],
                credentials_encrypted=encrypted, status="connected",
                scopes=str(tokens.get("scope", "")).split(),
            )
            db.add(connection)
        db.commit()
        return {"status": "connected", "provider": pending["provider"],
                "store_id": pending["store_id"]}
    except Exception as exc:
        raise HTTPException(status_code=502, detail="OAuth token exchange failed") from exc
