import logging

import stripe
from fastapi import APIRouter, HTTPException, Request, status

from app.api.v1.deps import CurrentUser, DbSession
from app.core.config import settings
from app.schemas.billing import BillingStatusResponse, CheckoutResponse
from app.services.billing import BillingService

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/checkout", response_model=CheckoutResponse)
async def create_checkout(
    request: Request,
    current_user: CurrentUser,
    db: DbSession,
):
    if not settings.stripe_secret_key:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Payment processing is not configured",
        )

    billing = BillingService(db)
    origin = str(request.base_url).rstrip("/")
    success_url = f"{origin}/dashboard?payment=success"
    cancel_url = f"{origin}/dashboard?payment=cancelled"

    # Allow frontend origin override via Referer header
    referer = request.headers.get("referer", "")
    if referer:
        from urllib.parse import urlparse

        parsed = urlparse(referer)
        frontend_origin = f"{parsed.scheme}://{parsed.netloc}"
        success_url = f"{frontend_origin}/dashboard?payment=success"
        cancel_url = f"{frontend_origin}/dashboard?payment=cancelled"

    try:
        checkout_url = await billing.create_checkout_session(
            current_user, success_url, cancel_url
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=str(e)
        )

    return CheckoutResponse(checkout_url=checkout_url)


@router.post("/webhook")
async def stripe_webhook(request: Request, db: DbSession):
    if not settings.stripe_webhook_secret:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Webhook not configured",
        )

    payload = await request.body()
    sig_header = request.headers.get("stripe-signature")

    if not sig_header:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing stripe-signature header",
        )

    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, settings.stripe_webhook_secret
        )
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid payload"
        )
    except stripe.error.SignatureVerificationError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid signature"
        )

    if event["type"] == "checkout.session.completed":
        billing = BillingService(db)
        await billing.handle_checkout_completed(event["data"]["object"])

    return {"status": "ok"}


@router.get("/status", response_model=BillingStatusResponse)
async def billing_status(
    current_user: CurrentUser,
    db: DbSession,
):
    billing = BillingService(db)
    status_data = await billing.get_billing_status(current_user)
    return BillingStatusResponse(**status_data)
