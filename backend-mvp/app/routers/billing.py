
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Request,
)
from pydantic import BaseModel, Field, HttpUrl
from sqlalchemy.orm import Session

from app.config import settings
from app.database import SessionLocal
from app.saas_models import (
    BusinessDB,
    SubscriptionDB,
)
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
        business_id=business_id,
        user=user,
        db=db,
    )

    ensure_business_permission(
        access,
        "manage_billing",
    )

    return access


def _unix_to_datetime(value: Any) -> datetime | None:
    if value is None:
        return None

    try:
        return datetime.fromtimestamp(
            int(value),
            tz=timezone.utc,
        ).replace(tzinfo=None)
    except (TypeError, ValueError, OverflowError):
        return None


def _get_subscription_plan(obj: dict) -> str | None:
    items = (
        obj.get("items") or {}
    ).get("data") or []

    if not items:
        return None

    price = items[0].get("price") or {}

    price_metadata = price.get("metadata") or {}

    product = price.get("product") or {}

    product_metadata = (
        product.get("metadata")
        if isinstance(product, dict)
        else {}
    ) or {}

    return (
        price_metadata.get("plan_key")
        or product_metadata.get("plan_key")
        or price.get("lookup_key")
    )


def _find_subscription(
    db: Session,
    business_id: int | None,
    customer_id: str | None,
    subscription_id: str | None,
) -> SubscriptionDB | None:

    row = None

    if subscription_id:
        row = (
            db.query(SubscriptionDB)
            .filter_by(
                provider_subscription_id=subscription_id,
            )
            .first()
        )

    if row is None and customer_id:
        row = (
            db.query(SubscriptionDB)
            .filter_by(
                provider_customer_id=customer_id,
            )
            .first()
        )

    if row is None and business_id:
        row = (
            db.query(SubscriptionDB)
            .filter_by(
                business_id=business_id,
            )
            .first()
        )

    return row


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

    business = (
        db.query(BusinessDB)
        .filter(
            BusinessDB.id == payload.business_id,
            BusinessDB.is_active.is_(True),
        )
        .first()
    )

    if business is None:
        raise HTTPException(
            status_code=404,
            detail="Business not found",
        )

    try:
        import stripe

        stripe.api_key = settings.stripe_secret_key

        metadata = {
            "business_id": str(payload.business_id),
            "user_id": str(user["sub"]),
        }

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
            metadata=metadata,

            # Important: copy the business reference onto
            # the actual Stripe subscription as well.
            subscription_data={
                "metadata": metadata,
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
        business_id=business_id,
        user=user,
        db=db,
    )

    row = (
        db.query(SubscriptionDB)
        .filter_by(
            business_id=business_id,
        )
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
        "current_period_start": row.current_period_start,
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

        stripe.api_key = settings.stripe_secret_key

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

    supported_events = {
        "checkout.session.completed",
        "customer.subscription.created",
        "customer.subscription.updated",
        "customer.subscription.deleted",
    }

    if event_type not in supported_events:
        return {"received": True}

    metadata = obj.get("metadata") or {}

    business_reference = (
        metadata.get("business_id")
        or obj.get("client_reference_id")
    )

    try:
        business_id = (
            int(business_reference)
            if business_reference
            else None
        )
    except (TypeError, ValueError):
        business_id = None

    customer_id = obj.get("customer")

    subscription_id = (
        obj.get("subscription")
        if event_type == "checkout.session.completed"
        else obj.get("id")
    )

    # Find the business using the event metadata first,
    # then existing Stripe customer/subscription mappings.
    row = _find_subscription(
        db=db,
        business_id=business_id,
        customer_id=customer_id,
        subscription_id=subscription_id,
    )

    if row is None and business_id:
        business = (
            db.query(BusinessDB)
            .filter_by(id=business_id)
            .first()
        )

        if business is not None:
            row = SubscriptionDB(
                business_id=business_id,
                provider="stripe",
                plan_key="free",
                status="incomplete",
            )

            db.add(row)

    if row is None:
        # An event without a valid business association
        # must not create or modify an arbitrary subscription.
        return {"received": True}

    # Prevent one Stripe customer or subscription from
    # being assigned to a different business.
    if business_id and row.business_id != business_id:
        raise HTTPException(
            status_code=409,
            detail="Stripe business reference mismatch",
        )

    if customer_id:
        existing_customer = (
            db.query(SubscriptionDB)
            .filter(
                SubscriptionDB.provider_customer_id == customer_id,
                SubscriptionDB.business_id != row.business_id,
            )
            .first()
        )

        if existing_customer:
            raise HTTPException(
                status_code=409,
                detail="Stripe customer is already linked to another business",
            )

    if subscription_id:
        existing_subscription = (
            db.query(SubscriptionDB)
            .filter(
                SubscriptionDB.provider_subscription_id == subscription_id,
                SubscriptionDB.business_id != row.business_id,
            )
            .first()
        )

        if existing_subscription:
            raise HTTPException(
                status_code=409,
                detail="Stripe subscription is already linked to another business",
            )

    row.provider = "stripe"

    if customer_id:
        row.provider_customer_id = customer_id

    if subscription_id:
        row.provider_subscription_id = subscription_id

    if event_type.startswith("customer.subscription."):

        status_value = obj.get("status")

        if status_value:
            row.status = status_value

        row.cancel_at_period_end = bool(
            obj.get("cancel_at_period_end", False)
        )

        period_start = _unix_to_datetime(
            obj.get("current_period_start")
        )

        period_end = _unix_to_datetime(
            obj.get("current_period_end")
        )

        if period_start is not None:
            row.current_period_start = period_start

        if period_end is not None:
            row.current_period_end = period_end

        plan_key = _get_subscription_plan(obj)

        if plan_key:
            row.plan_key = plan_key

        if event_type == "customer.subscription.deleted":
            row.status = "canceled"

    elif event_type == "checkout.session.completed":

        # Checkout completion does not by itself guarantee
        # that the subscription is active. Subscription
        # lifecycle events determine its actual status.
        if row.status == "free":
            row.status = "incomplete"

    try:
        db.commit()

    except Exception as exc:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Unable to save subscription update",
        ) from exc

    return {
        "received": True,
    }
