import logging
import uuid
from datetime import datetime, timezone

import stripe
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.payment import Payment
from app.models.scan import Scan
from app.models.user import User

logger = logging.getLogger(__name__)


class BillingService:
    def __init__(self, db: AsyncSession):
        self.db = db
        if settings.stripe_secret_key:
            stripe.api_key = settings.stripe_secret_key

    async def create_checkout_session(
        self, user: User, success_url: str, cancel_url: str
    ) -> str:
        if not settings.stripe_secret_key or not settings.stripe_price_id:
            raise ValueError("Stripe is not configured")

        if user.is_pro:
            raise ValueError("User is already on Pro tier")

        # Create or reuse Stripe customer
        customer_id = user.stripe_customer_id
        if not customer_id:
            customer = stripe.Customer.create(
                email=user.email,
                metadata={"user_id": str(user.id)},
            )
            customer_id = customer.id
            user.stripe_customer_id = customer_id
            await self.db.commit()

        session = stripe.checkout.Session.create(
            customer=customer_id,
            payment_method_types=["card"],
            line_items=[
                {
                    "price": settings.stripe_price_id,
                    "quantity": 1,
                }
            ],
            mode="payment",
            success_url=success_url,
            cancel_url=cancel_url,
            client_reference_id=str(user.id),
            metadata={"user_id": str(user.id)},
        )

        return session.url

    async def handle_checkout_completed(self, session: dict) -> bool:
        session_id = session.get("id", "")
        user_id_str = session.get("client_reference_id") or session.get(
            "metadata", {}
        ).get("user_id")

        if not user_id_str:
            logger.error("No user_id in checkout session %s", session_id)
            return False

        # Idempotency: check if we already processed this session
        existing = await self.db.execute(
            select(Payment).where(
                Payment.stripe_checkout_session_id == session_id
            )
        )
        if existing.scalar_one_or_none():
            logger.info("Payment for session %s already processed", session_id)
            return True

        try:
            user_id = uuid.UUID(user_id_str)
        except ValueError:
            logger.error("Invalid user_id %s in session %s", user_id_str, session_id)
            return False

        result = await self.db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        if not user:
            logger.error("User %s not found for session %s", user_id, session_id)
            return False

        # Upgrade user to pro
        user.tier = "pro"
        user.tier_updated_at = datetime.now(timezone.utc)

        # Record payment
        payment = Payment(
            user_id=user.id,
            stripe_checkout_session_id=session_id,
            stripe_payment_intent_id=session.get("payment_intent"),
            amount_cents=session.get("amount_total", 4900),
            currency=session.get("currency", "usd"),
            status="completed",
        )
        self.db.add(payment)
        await self.db.commit()

        logger.info("User %s upgraded to pro via session %s", user_id, session_id)
        return True

    async def get_monthly_scan_count(self, user_id: uuid.UUID) -> int:
        now = datetime.now(timezone.utc)
        month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

        result = await self.db.execute(
            select(func.count(Scan.id)).where(
                Scan.user_id == user_id,
                Scan.created_at >= month_start,
            )
        )
        return result.scalar() or 0

    async def can_user_scan(self, user: User) -> bool:
        if user.is_pro:
            return True
        count = await self.get_monthly_scan_count(user.id)
        return count < settings.free_tier_monthly_scan_limit

    async def get_billing_status(self, user: User) -> dict:
        scans_used = await self.get_monthly_scan_count(user.id)
        limit = (
            999999 if user.is_pro else settings.free_tier_monthly_scan_limit
        )
        return {
            "tier": user.tier,
            "is_pro": user.is_pro,
            "scans_used": scans_used,
            "scans_limit": limit,
            "can_scan": user.is_pro or scans_used < settings.free_tier_monthly_scan_limit,
        }
