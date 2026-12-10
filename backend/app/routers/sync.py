from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.security import get_current_user
from app.saas_models import StoreDB, IntegrationConnectionDB, BusinessMembershipDB, AgencyClientDB
from app.services.encryption import decrypt_secret
from app.integrations.shopify_admin import ShopifyAdminClient

router = APIRouter(prefix="/sync", tags=["Data Synchronisation"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/shopify/{store_id}")
async def sync_shopify_store(store_id: int, user: dict = Depends(get_current_user),
                             db: Session = Depends(get_db)):
    store = db.query(StoreDB).filter_by(id=store_id, is_active=True, platform="shopify").first()
    if not store:
        raise HTTPException(status_code=404, detail="Shopify store not found")
    uid = str(user["sub"])
    member = db.query(BusinessMembershipDB).filter_by(
        business_id=store.business_id, user_id=uid
    ).first()
    agency = db.query(AgencyClientDB).filter_by(
        business_id=store.business_id, agency_user_id=uid
    ).filter(AgencyClientDB.approved_at.isnot(None)).first()
    if not member and not agency:
        raise HTTPException(status_code=403, detail="Business access denied")
    connection = db.query(IntegrationConnectionDB).filter_by(
        store_id=store_id, provider="shopify", status="configured"
    ).first()
    if not connection or not connection.credentials_encrypted:
        raise HTTPException(status_code=409, detail="Shopify credentials are not configured")
    try:
        import json
        credentials = json.loads(decrypt_secret(connection.credentials_encrypted))
        client = ShopifyAdminClient(
            credentials.get("shop_domain") or store.domain or "",
            credentials.get("access_token") or "",
            credentials.get("api_version", "2025-10"),
        )
        query = """
        query {
          shop { name myshopifyDomain }
          products(first: 100) {
            nodes { id title status totalInventory }
            pageInfo { hasNextPage endCursor }
          }
          orders(first: 100, sortKey: CREATED_AT, reverse: true) {
            nodes { id name createdAt totalPriceSet { shopMoney { amount currencyCode } } }
            pageInfo { hasNextPage endCursor }
          }
        }
        """
        data = await client.query(query)
        shop = data.get("data", {}).get("shop", {})
        product_nodes = data.get("data", {}).get("products", {}).get("nodes", [])
        order_nodes = data.get("data", {}).get("orders", {}).get("nodes", [])
        connection.last_synced_at = datetime.utcnow()
        connection.last_error = None
        connection.status = "connected"
        db.commit()
        return {
            "status": "partial_sync",
            "store_id": store_id,
            "shop": shop,
            "products_fetched": len(product_nodes),
            "orders_fetched": len(order_nodes),
            "message": "Provider data fetched. Persistence into store-scoped analytics tables is the next migration step.",
        }
    except Exception as exc:
        connection.status = "error"
        connection.last_error = type(exc).__name__
        db.commit()
        raise HTTPException(status_code=502, detail="Shopify synchronisation failed") from exc
