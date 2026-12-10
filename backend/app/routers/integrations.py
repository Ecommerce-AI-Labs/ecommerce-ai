from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.security import get_current_user
from app.saas_models import StoreDB, IntegrationConnectionDB, BusinessMembershipDB, AgencyClientDB
from app.services.encryption import encrypt_secret

router = APIRouter(prefix="/integrations", tags=["Integrations"])
SUPPORTED_PROVIDERS = {"shopify", "stripe", "google_analytics", "meta_ads", "google_ads", "slack", "whatsapp"}


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _can_manage(db: Session, business_id: int, uid: str) -> bool:
    member = db.query(BusinessMembershipDB).filter_by(business_id=business_id, user_id=uid).first()
    agency = db.query(AgencyClientDB).filter_by(
        business_id=business_id, agency_user_id=uid, access_level="manager"
    ).filter(AgencyClientDB.approved_at.isnot(None)).first()
    return bool(member and member.role in {"owner", "admin", "manager"} or agency)


class ConnectionRequest(BaseModel):
    store_id: int
    provider: str = Field(max_length=40)
    credentials: dict
    scopes: list[str] = Field(default_factory=list)


@router.post("/connections", status_code=201)
def save_connection(payload: ConnectionRequest, user: dict = Depends(get_current_user),
                    db: Session = Depends(get_db)):
    store = db.query(StoreDB).filter_by(id=payload.store_id, is_active=True).first()
    if not store:
        raise HTTPException(status_code=404, detail="Store not found")
    if not _can_manage(db, store.business_id, str(user["sub"])):
        raise HTTPException(status_code=403, detail="Integration management permission required")
    provider = payload.provider.lower()
    if provider not in SUPPORTED_PROVIDERS:
        raise HTTPException(status_code=422, detail="Unsupported integration provider")
    encrypted = encrypt_secret(__import__("json").dumps(payload.credentials))
    row = db.query(IntegrationConnectionDB).filter_by(
        store_id=store.id, provider=provider
    ).first()
    if row:
        row.credentials_encrypted = encrypted
        row.scopes = payload.scopes
        row.status = "configured"
        row.last_error = None
    else:
        row = IntegrationConnectionDB(
            store_id=store.id, provider=provider,
            credentials_encrypted=encrypted, scopes=payload.scopes,
            status="configured",
        )
        db.add(row)
    db.commit()
    db.refresh(row)
    return {"id": row.id, "store_id": row.store_id,
            "provider": row.provider, "status": row.status}


@router.get("/connections/{store_id}")
def list_connections(store_id: int, user: dict = Depends(get_current_user),
                     db: Session = Depends(get_db)):
    store = db.query(StoreDB).filter_by(id=store_id).first()
    if not store:
        raise HTTPException(status_code=404, detail="Store not found")
    member = db.query(BusinessMembershipDB).filter_by(
        business_id=store.business_id, user_id=str(user["sub"])
    ).first()
    agency = db.query(AgencyClientDB).filter_by(
        business_id=store.business_id, agency_user_id=str(user["sub"])
    ).filter(AgencyClientDB.approved_at.isnot(None)).first()
    if not member and not agency:
        raise HTTPException(status_code=403, detail="Business access denied")
    rows = db.query(IntegrationConnectionDB).filter_by(store_id=store_id).all()
    return {"connections": [{"id": r.id, "provider": r.provider, "status": r.status,
                             "scopes": r.scopes, "last_synced_at": r.last_synced_at,
                             "last_error": r.last_error} for r in rows]}
