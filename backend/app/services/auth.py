import uuid
from datetime import timedelta

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.audit import log_auth_event
from app.core.config import settings
from app.core.redis import get_redis
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
)
from app.core.token_blacklist import blacklist_token, is_token_blacklisted
from app.models.user import User
from app.schemas.auth import Token
from app.services.user import UserService

LOCKOUT_THRESHOLD = 5
LOCKOUT_DURATION = 900  # 15 minutes


class AuthService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.user_service = UserService(db)

    async def _check_lockout(self, email: str) -> None:
        r = await get_redis()
        key = f"auth:lockout:{email}"
        attempts = await r.get(key)
        if attempts and int(attempts) >= LOCKOUT_THRESHOLD:
            raise ValueError("Account temporarily locked due to too many failed attempts")

    async def _record_failed_attempt(self, email: str) -> None:
        r = await get_redis()
        key = f"auth:lockout:{email}"
        pipe = r.pipeline()
        pipe.incr(key)
        pipe.expire(key, LOCKOUT_DURATION)
        await pipe.execute()

    async def _clear_failed_attempts(self, email: str) -> None:
        r = await get_redis()
        await r.delete(f"auth:lockout:{email}")

    async def login(
        self,
        email: str,
        password: str,
        ip_address: str | None = None,
    ) -> Token | None:
        await self._check_lockout(email)

        user = await self.user_service.authenticate(email, password)
        if not user:
            await self._record_failed_attempt(email)
            await log_auth_event(
                "login_failed", email, success=False,
                ip_address=ip_address, details={"reason": "invalid_credentials"},
            )
            return None

        if not user.is_active:
            await log_auth_event(
                "login_failed", email, success=False,
                ip_address=ip_address, details={"reason": "inactive_account"},
            )
            return None

        await self._clear_failed_attempts(email)
        await log_auth_event("login_success", email, success=True, ip_address=ip_address)
        return self._create_tokens(user)

    def _create_tokens(self, user: User) -> Token:
        access_token = create_access_token(
            data={"sub": str(user.id)},
            expires_delta=timedelta(minutes=settings.access_token_expire_minutes),
        )
        refresh_token = create_refresh_token(data={"sub": str(user.id)})
        return Token(access_token=access_token, refresh_token=refresh_token)

    async def refresh_tokens(self, refresh_token: str) -> Token | None:
        try:
            payload = decode_token(refresh_token)
            if payload.get("type") != "refresh":
                return None

            old_jti = payload.get("jti")
            if old_jti and await is_token_blacklisted(old_jti):
                return None

            user_id = uuid.UUID(payload.get("sub"))
            user = await self.user_service.get_by_id(user_id)

            if not user or not user.is_active:
                return None

            # Token rotation: blacklist the old refresh token
            if old_jti:
                await blacklist_token(old_jti)

            return self._create_tokens(user)
        except Exception:
            return None
