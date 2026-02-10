import os

from slowapi import Limiter
from slowapi.util import get_remote_address

from app.core.config import settings

_enabled = os.getenv("TESTING", "").lower() not in ("1", "true")

limiter = Limiter(
    key_func=get_remote_address,
    storage_uri=settings.redis_url if _enabled else None,
    default_limits=["200/minute"],
    enabled=_enabled,
)
