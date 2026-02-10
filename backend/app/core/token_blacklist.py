import logging

from app.core.config import settings
from app.core.redis import get_redis

logger = logging.getLogger(__name__)


async def blacklist_token(jti: str, ttl_seconds: int | None = None) -> None:
    try:
        r = await get_redis()
        if ttl_seconds is None:
            ttl_seconds = settings.refresh_token_expire_days * 86400
        await r.setex(f"token:blacklist:{jti}", ttl_seconds, "1")
    except Exception:
        logger.warning("Failed to blacklist token %s — Redis unavailable", jti)


async def is_token_blacklisted(jti: str) -> bool:
    try:
        r = await get_redis()
        return await r.exists(f"token:blacklist:{jti}") > 0
    except Exception:
        logger.warning("Failed to check token blacklist — Redis unavailable")
        return False
