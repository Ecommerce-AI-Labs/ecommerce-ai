import json

import httpx
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.security import get_current_user
from app.saas_models import IntegrationConnectionDB
from app.integrations.klaviyo import KlaviyoClient
from app.integrations.registry import PROVIDERS, missing_credentials
from app.integrations.woocommerce import WooCommerceClient
from app.services.encryption import decrypt_secret, encrypt_secret
from app.services.netsafety import UnsafeURLError, validate_public_https_url
from app.tenant_access import (
    ensure_business_permission,
    require_store_access,
)


router = APIRouter(
    prefix="/integrations",
    tags=["Integrations"],
)


SUPPORTED_PROVIDERS = set(PROVIDERS)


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

    missing = missing_credentials(provider, payload.credentials)

    if missing:
        raise HTTPException(
            status_code=422,
            detail=f"Missing required credentials: {', '.join(missing)}",
        )

    if provider == "woocommerce":
        try:
            validate_public_https_url(payload.credentials["store_url"])
        except UnsafeURLError as exc:
            raise HTTPException(
                status_code=422,
                detail=f"Invalid store_url: {exc}",
            ) from exc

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

@router.get("/providers")
def list_providers(
    user: dict = Depends(get_current_user),
):
    """Catalog of supported providers and the credentials each requires."""

    return {
        "providers": [
            {"provider": key, **spec}
            for key, spec in sorted(PROVIDERS.items())
        ]
    }


def _build_client(provider: str, credentials: dict):
    if provider == "woocommerce":
        return WooCommerceClient(
            store_url=credentials["store_url"],
            consumer_key=credentials["consumer_key"],
            consumer_secret=credentials["consumer_secret"],
        )

    return KlaviyoClient(api_key=credentials["api_key"])


@router.post("/connections/{store_id}/{provider}/test")
async def test_connection(
    store_id: int,
    provider: str,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Verify stored credentials against the provider and record the result."""

    _require_integration_management(store_id, user, db)

    provider = provider.strip().lower()

    if not PROVIDERS.get(provider, {}).get("testable"):
        raise HTTPException(
            status_code=422,
            detail="Connection testing is not available for this provider",
        )

    row = (
        db.query(IntegrationConnectionDB)
        .filter_by(store_id=store_id, provider=provider)
        .first()
    )

    if row is None or not row.credentials_encrypted:
        raise HTTPException(
            status_code=404,
            detail="No credentials saved for this provider",
        )

    try:
        credentials = json.loads(decrypt_secret(row.credentials_encrypted))
        client = _build_client(provider, credentials)
        await client.ping()

        row.status = "connected"
        row.last_error = None
        ok, error = True, None

    except UnsafeURLError as exc:
        row.status, row.last_error = "error", f"Unsafe store URL: {exc}"
        ok, error = False, row.last_error

    except httpx.HTTPStatusError as exc:
        code = exc.response.status_code
        message = (
            "Authentication failed: check the credentials"
            if code in (401, 403)
            else f"Provider returned HTTP {code}"
        )
        row.status, row.last_error = "error", message
        ok, error = False, message

    except httpx.HTTPError as exc:
        message = f"Could not reach the provider ({type(exc).__name__})"
        row.status, row.last_error = "error", message
        ok, error = False, message

    except (KeyError, ValueError) as exc:
        # Stored credentials are malformed or the key changed. The message
        # is not echoed because it may contain credential fragments.
        message = "Stored credentials are invalid; save them again"
        row.status, row.last_error = "error", message
        ok, error = False, message

    db.commit()

    return {"provider": provider, "ok": ok, "status": row.status, "error": error}
