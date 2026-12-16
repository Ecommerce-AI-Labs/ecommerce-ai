
from __future__ import annotations

import json
import os
import secrets
from datetime import datetime, timedelta

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
)
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.integrations.oauth import (
    build_authorization_url,
    exchange_code,
)
from app.oauth_models import OAuthStateDB
from app.saas_models import (
    IntegrationConnectionDB,
    StoreDB,
)
from app.security import get_current_user
from app.services.encryption import encrypt_secret
from app.tenant_access import (
    ensure_business_permission,
    require_store_access,
)


router = APIRouter(
    prefix="/oauth",
    tags=["OAuth Integrations"],
)


SUPPORTED_OAUTH_PROVIDERS = {
    "google_analytics",
    "google_ads",
    "meta_ads",
    "slack",
}


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


def _provider_env_prefix(provider: str) -> str:
    return provider.upper()


def _remove_expired_states(db: Session) -> None:
    db.query(OAuthStateDB).filter(
        OAuthStateDB.expires_at <= datetime.utcnow()
    ).delete(synchronize_session=False)

    db.flush()


@router.get("/{provider}/authorize")
def authorize(
    provider: str,
    store_id: int,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    provider = provider.lower()

    if provider not in SUPPORTED_OAUTH_PROVIDERS:
        raise HTTPException(
            status_code=404,
            detail="OAuth provider not supported",
        )

    access = require_store_access(
        store_id=store_id,
        user=user,
        db=db,
    )

    ensure_business_permission(
        access,
        "manage_integrations",
    )

    prefix = _provider_env_prefix(provider)

    client_id = os.getenv(f"{prefix}_CLIENT_ID")
    client_secret = os.getenv(f"{prefix}_CLIENT_SECRET")
    redirect_uri = os.getenv(f"{prefix}_REDIRECT_URI")

    if not all((client_id, client_secret, redirect_uri)):
        raise HTTPException(
            status_code=503,
            detail=(
                f"{provider} OAuth credentials "
                "are not configured"
            ),
        )

    state = secrets.token_urlsafe(32)

    try:
        _remove_expired_states(db)

        pending = OAuthStateDB(
            state=state,
            provider=provider,
            store_id=store_id,
            business_id=access["business_id"],
            user_id=str(user["sub"]),
            client_id=client_id,
            redirect_uri=redirect_uri,
            expires_at=(
                datetime.utcnow()
                + timedelta(minutes=10)
            ),
        )

        db.add(pending)
        db.commit()

        authorization_url = build_authorization_url(
            provider=provider,
            client_id=client_id,
            redirect_uri=redirect_uri,
            state=state,
        )

        return {
            "authorization_url": authorization_url,
            "expires_in_seconds": 600,
        }

    except Exception as exc:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Could not start OAuth authorisation",
        ) from exc


@router.get("/{provider}/callback")
async def oauth_callback(
    provider: str,
    code: str = Query(min_length=1),
    state: str = Query(min_length=16),
    db: Session = Depends(get_db),
):
    provider = provider.lower()

    if provider not in SUPPORTED_OAUTH_PROVIDERS:
        raise HTTPException(
            status_code=404,
            detail="OAuth provider not supported",
        )

    # Find and lock the pending state.
    try:
        pending = (
            db.query(OAuthStateDB)
            .filter(
                OAuthStateDB.state == state,
                OAuthStateDB.provider == provider,
            )
            .with_for_update()
            .first()
        )

        if pending is None:
            raise HTTPException(
                status_code=400,
                detail="Invalid or expired OAuth state",
            )

        if pending.expires_at <= datetime.utcnow():
            db.delete(pending)
            db.commit()

            raise HTTPException(
                status_code=400,
                detail="OAuth state expired",
            )

        pending_data = {
            "provider": pending.provider,
            "store_id": pending.store_id,
            "business_id": pending.business_id,
            "user_id": pending.user_id,
            "client_id": pending.client_id,
            "redirect_uri": pending.redirect_uri,
        }

        # Consume the state so it cannot be reused.
        db.delete(pending)
        db.commit()

    except HTTPException:
        raise

    except Exception as exc:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Could not validate OAuth state",
        ) from exc

    # Recheck access in case the user's permissions changed
    # after authorisation was initially started.
    callback_user = {
        "sub": pending_data["user_id"],
    }

    access = require_store_access(
        store_id=pending_data["store_id"],
        user=callback_user,
        db=db,
    )

    ensure_business_permission(
        access,
        "manage_integrations",
    )

    if access["business_id"] != pending_data["business_id"]:
        raise HTTPException(
            status_code=403,
            detail="OAuth business association is invalid",
        )

    store = (
        db.query(StoreDB)
        .filter(
            StoreDB.id == pending_data["store_id"],
            StoreDB.business_id == pending_data["business_id"],
            StoreDB.is_active.is_(True),
        )
        .first()
    )

    if store is None:
        raise HTTPException(
            status_code=404,
            detail="The connected store is no longer available",
        )

    prefix = _provider_env_prefix(provider)

    client_secret = os.getenv(
        f"{prefix}_CLIENT_SECRET"
    )

    if not client_secret:
        raise HTTPException(
            status_code=503,
            detail="OAuth provider credentials are not configured",
        )

    try:
        tokens = await exchange_code(
            provider=provider,
            code=code,
            client_id=pending_data["client_id"],
            client_secret=client_secret,
            redirect_uri=pending_data["redirect_uri"],
        )

        if not isinstance(tokens, dict):
            raise RuntimeError(
                "OAuth provider returned invalid token data"
            )

        encrypted_credentials = encrypt_secret(
            json.dumps(tokens)
        )

        connection = (
            db.query(IntegrationConnectionDB)
            .filter_by(
                store_id=store.id,
                provider=provider,
            )
            .first()
        )

        scopes = str(
            tokens.get("scope", "")
        ).split()

        if connection is not None:
            connection.credentials_encrypted = encrypted_credentials
            connection.status = "connected"
            connection.last_error = None
            connection.scopes = scopes

        else:
            connection = IntegrationConnectionDB(
                store_id=store.id,
                provider=provider,
                credentials_encrypted=encrypted_credentials,
                status="connected",
                scopes=scopes,
            )

            db.add(connection)

        db.commit()

        return {
            "status": "connected",
            "provider": provider,
            "store_id": store.id,
        }

    except Exception as exc:
        db.rollback()

        raise HTTPException(
            status_code=502,
            detail="OAuth token exchange failed",
        ) from exc
