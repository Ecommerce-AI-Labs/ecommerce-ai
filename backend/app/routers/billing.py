from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field, HttpUrl
from sqlalchemy.orm import Session

from app.config import settings
from app.database import SessionLocal
from app.saas_models import SubscriptionDB
from app.security import get_current_user
from app.tenant_access import (
    ensure_business_permission,
    require_business_access,
)


router = APIRouter(
    prefix="/billing",
    tags=["Billing"],
)


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


class CheckoutRequest(BaseModel):
    business_id: int = Field(gt=0)

    price_id: str = Field(
        min_length=3,
        max_length=128,
    )

    success_url: HttpUrl
    cancel_url: HttpUrl


def _require_billing_access(
    db: Session,
    business_id: int,
    user: dict,
):
    access = require_business_access(
        business_id,
        user,
        db,
    )

    ensure_business_permission(
        access,
        "manage_billing",
    )

    return access


@router.post("/checkout")
def create_checkout(
    payload: CheckoutRequest,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not settings.stripe_secret_key:
        raise HTTPException(
            status_code=503,
            detail="Stripe is not configured",
        )

    _require_billing_access(
        db,
        payload.business_id,
        user,
    )

    try:
        import stripe

        stripe.api_key = settings.stripe_secret_key

        checkout_session = stripe.checkout.Session.create(
            mode="subscription",
            line_items=[
                {
                    "price": payload.price_id,
                    "quantity": 1,
                }
            ],
            success_url=str(payload.success_url),
            cancel_url=str(payload.cancel_url),
            client_reference_id=str(payload.business_id),
            metadata={
                "business_id": str(payload.business_id),
                "user_id": str(user["sub"]),
            },
        )

        return {
            "checkout_url": checkout_session.url,
            "session_id": checkout_session.id,
        }

    except ImportError as exc:
        raise HTTPException(
            status_code=503,
            detail="Install the Stripe package to enable billing",
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail="Unable to create Stripe checkout session",
        ) from exc


@router.get("/subscription/{business_id}")
def get_subscription(
    business_id: int,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    require_business_access(
        business_id,
        user,
        db,
    )

    row = (
        db.query(SubscriptionDB)
        .filter_by(business_id=business_id)
        .first()
    )

    if row is None:
        return {
            "business_id": business_id,
            "plan_key": "free",
            "status": "inactive",
        }

    return {
        "business_id": business_id,
        "plan_key": row.plan_key,
        "status": row.status,
        "current_period_end": row.current_period_end,
        "cancel_at_period_end": row.cancel_at_period_end,
    }


@router.post("/webhook")
async def stripe_webhook(
    request: Request,
    db: Session = Depends(get_db),
):
    if (
        not settings.stripe_secret_key
        or not settings.stripe_webhook_secret
    ):
        raise HTTPException(
            status_code=503,
            detail="Stripe webhook is not configured",
        )

    try:
        import stripe

        body = await request.body()
        signature = request.headers.get(
            "stripe-signature",
            "",
        )

        event = stripe.Webhook.construct_event(
            body,
            signature,
            settings.stripe_webhook_secret,
        )

    except ImportError as exc:
        raise HTTPException(
            status_code=503,
            detail="Stripe package is not installed",
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail="Invalid Stripe webhook signature",
        ) from exc

    event_type = event.get("type")
    event_data = event.get("data", {})
    obj = event_data.get("object", {})

    metadata = obj.get("metadata") or {}

    business_id = (
        metadata.get("business_id")
        or obj.get("client_reference_id")
    )

    supported_events = {
        "checkout.session.completed",
        "customer.subscription.created",
        "customer.subscription.updated",
        "customer.subscription.deleted",
    }

    if not business_id or event_type not in supported_events:
        return {"received": True}

    try:
        business_id = int(business_id)

    except (TypeError, ValueError):
        raise HTTPException(
            status_code=400,
            detail="Invalid business reference in Stripe event",
        )

    row = (
        db.query(SubscriptionDB)
        .filter_by(business_id=business_id)
        .first()
    )

    if row is None:
        row = SubscriptionDB(
            business_id=business_id,
        )
        db.add(row)

    row.provider = "stripe"

    row.provider_customer_id = (
        obj.get("customer")
        or row.provider_customer_id
    )

    row.provider_subscription_id = (
        obj.get("subscription")
        or (
            obj.get("id")
            if event_type.startswith("customer.subscription.")
            else None
        )
        or row.provider_subscription_id
    )

    if event_type == "customer.subscription.deleted":
        row.status = "canceled"

    else:
        row.status = (
            obj.get("status")
            or (
                "active"
                if event_type == "checkout.session.completed"
                else row.status
            )
        )

    row.cancel_at_period_end = bool(
        obj.get("cancel_at_period_end", False)
    )

    try:
        db.commit()

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to save subscription update",
        )

    return {"received": True}