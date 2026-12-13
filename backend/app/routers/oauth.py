import json
import os
import secrets
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.integrations.oauth import (
    build_authorization_url,
    exchange_code,
)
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


# Temporary state storage for the current application process.
# For a multi-worker or multi-instance production deployment,
# this needs to move to shared persistent storage.
PENDING: dict[str, dict] = {}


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


def _remove_expired_states() -> None:
    now = datetime.utcnow()

    expired_states = [
        state
        for state, data in PENDING.items()
        if data["expires_at"] <= now
    ]

    for state in expired_states:
        PENDING.pop(state, None)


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
        store_id,
        user,
        db,
    )

    ensure_business_permission(
        access,
        "manage_integrations",
    )

    prefix = provider.upper()

    client_id = os.getenv(
        f"{prefix}_CLIENT_ID"
    )

    client_secret = os.getenv(
        f"{prefix}_CLIENT_SECRET"
    )

    redirect_uri = os.getenv(
        f"{prefix}_REDIRECT_URI"
    )

    if not all([
        client_id,
        client_secret,
        redirect_uri,
    ]):
        raise HTTPException(
            status_code=503,
            detail=(
                f"{provider} OAuth credentials "
                "are not configured"
            ),
        )

    _remove_expired_states()

    state = secrets.token_urlsafe(32)

    PENDING[state] = {
        "provider": provider,
        "store_id": store_id,
        "business_id": access["business_id"],
        "user_id": str(user["sub"]),
        "client_id": client_id,
        "client_secret": client_secret,
        "redirect_uri": redirect_uri,
        "expires_at": (
            datetime.utcnow()
            + timedelta(minutes=10)
        ),
    }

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

    pending = PENDING.pop(
        state,
        None,
    )

    if (
        pending is None
        or pending["provider"] != provider
    ):
        raise HTTPException(
            status_code=400,
            detail="Invalid or expired OAuth state",
        )

    if pending["expires_at"] <= datetime.utcnow():
        raise HTTPException(
            status_code=400,
            detail="OAuth state expired",
        )

    store = (
        db.query(StoreDB)
        .filter(
            StoreDB.id == pending["store_id"],
            StoreDB.business_id == pending["business_id"],
            StoreDB.is_active.is_(True),
        )
        .first()
    )

    if store is None:
        raise HTTPException(
            status_code=404,
            detail="The connected store is no longer available",
        )

    try:
        tokens = await exchange_code(
            provider=provider,
            code=code,
            client_id=pending["client_id"],
            client_secret=pending["client_secret"],
            redirect_uri=pending["redirect_uri"],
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

    except HTTPException:
        db.rollback()
        raise

    except Exception as exc:
        db.rollback()

        raise HTTPException(
            status_code=502,
            detail="OAuth token exchange failed",
        ) from exc