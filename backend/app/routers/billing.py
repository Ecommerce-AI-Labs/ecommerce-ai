from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.config import settings
from app.security import get_current_user
from app.saas_models import BusinessMembershipDB, SubscriptionDB
import json

router = APIRouter(prefix="/billing", tags=["Billing"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class CheckoutRequest(BaseModel):
    business_id: int
    price_id: str = Field(min_length=3, max_length=128)
    success_url: str
    cancel_url: str


def _owner(db: Session, business_id: int, uid: str):
    row = db.query(BusinessMembershipDB).filter_by(
        business_id=business_id, user_id=uid
    ).first()
    if not row or row.role not in {"owner", "admin"}:
        raise HTTPException(status_code=403, detail="Business owner permission required")


@router.post("/checkout")
def create_checkout(payload: CheckoutRequest, user: dict = Depends(get_current_user),
                    db: Session = Depends(get_db)):
    if not settings.stripe_secret_key:
        raise HTTPException(status_code=503, detail="Stripe is not configured")
    _owner(db, payload.business_id, str(user["sub"]))
    try:
        import stripe
        stripe.api_key = settings.stripe_secret_key
        session = stripe.checkout.Session.create(
            mode="subscription",
            line_items=[{"price": payload.price_id, "quantity": 1}],
            success_url=payload.success_url,
            cancel_url=payload.cancel_url,
            client_reference_id=str(payload.business_id),
            metadata={"business_id": str(payload.business_id), "user_id": str(user["sub"])},
        )
        return {"checkout_url": session.url, "session_id": session.id}
    except ImportError as exc:
        raise HTTPException(status_code=503, detail="Install the Stripe package to enable billing") from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail="Unable to create Stripe checkout session") from exc


@router.get("/subscription/{business_id}")
def get_subscription(business_id: int, user: dict = Depends(get_current_user),
                     db: Session = Depends(get_db)):
    uid = str(user["sub"])
    member = db.query(BusinessMembershipDB).filter_by(business_id=business_id, user_id=uid).first()
    if not member:
        raise HTTPException(status_code=403, detail="Business access denied")
    row = db.query(SubscriptionDB).filter_by(business_id=business_id).first()
    if not row:
        return {"business_id": business_id, "plan_key": "free", "status": "inactive"}
    return {"business_id": business_id, "plan_key": row.plan_key, "status": row.status,
            "current_period_end": row.current_period_end,
            "cancel_at_period_end": row.cancel_at_period_end}


@router.post("/webhook")
async def stripe_webhook(request: Request, db: Session = Depends(get_db)):
    if not settings.stripe_secret_key or not settings.stripe_webhook_secret:
        raise HTTPException(status_code=503, detail="Stripe webhook is not configured")
    try:
        import stripe
        body = await request.body()
        signature = request.headers.get("stripe-signature", "")
        event = stripe.Webhook.construct_event(body, signature, settings.stripe_webhook_secret)
    except ImportError as exc:
        raise HTTPException(status_code=503, detail="Stripe package is not installed") from exc
    except Exception as exc:
        raise HTTPException(status_code=400, detail="Invalid Stripe webhook signature") from exc

    obj = event["data"]["object"]
    metadata = obj.get("metadata") or {}
    business_id = metadata.get("business_id") or obj.get("client_reference_id")
    if business_id and event["type"] in {
        "checkout.session.completed", "customer.subscription.updated",
        "customer.subscription.deleted",
    }:
        row = db.query(SubscriptionDB).filter_by(business_id=int(business_id)).first()
        if not row:
            row = SubscriptionDB(business_id=int(business_id))
            db.add(row)
        row.provider_customer_id = obj.get("customer") or row.provider_customer_id
        row.provider_subscription_id = obj.get("subscription") or obj.get("id") or row.provider_subscription_id
        row.status = obj.get("status") or ("canceled" if event["type"].endswith("deleted") else "active")
        row.cancel_at_period_end = bool(obj.get("cancel_at_period_end", False))
        db.commit()
    return {"received": True}
