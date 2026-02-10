import logging
from typing import Any

logger = logging.getLogger("audit")


async def log_auth_event(
    event: str,
    email: str,
    success: bool,
    ip_address: str | None = None,
    details: dict[str, Any] | None = None,
) -> None:
    extra = {
        "event": event,
        "email": email,
        "success": success,
        "ip_address": ip_address,
        **(details or {}),
    }
    if success:
        logger.info("Auth event: %s for %s", event, email, extra=extra)
    else:
        logger.warning("Auth event: %s for %s", event, email, extra=extra)


async def log_security_event(
    event: str,
    user_id: str | None = None,
    ip_address: str | None = None,
    details: dict[str, Any] | None = None,
) -> None:
    extra = {
        "event": event,
        "user_id": user_id,
        "ip_address": ip_address,
        **(details or {}),
    }
    logger.info("Security event: %s", event, extra=extra)


async def log_scan_event(
    event: str,
    scan_id: str | None = None,
    user_id: str | None = None,
    target_url: str | None = None,
    details: dict[str, Any] | None = None,
) -> None:
    extra = {
        "event": event,
        "scan_id": scan_id,
        "user_id": user_id,
        "target_url": target_url,
        **(details or {}),
    }
    logger.info("Scan event: %s", event, extra=extra)
