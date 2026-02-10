import json
import logging
import uuid
from datetime import datetime, timezone

from arq import create_pool
from arq.connections import RedisSettings

from app.core.config import settings
from app.core.database import async_session_maker
from app.models.scan import ScanStatus
from app.scanner.runner import run_scan
from app.services.scan import ScanService

logger = logging.getLogger(__name__)


async def process_scan(ctx: dict, scan_data: str) -> None:
    """Background worker that processes a scan job."""
    data = json.loads(scan_data)
    scan_id = uuid.UUID(data["scan_id"])
    target_url = data["target_url"]

    redis = ctx.get("redis")

    async with async_session_maker() as db:
        scan_service = ScanService(db)

        # Mark scan as running
        await scan_service.update_status(
            scan_id,
            ScanStatus.RUNNING,
            started_at=datetime.now(timezone.utc),
        )

        try:
            score, findings, detected_framework = await run_scan(
                target_url=target_url,
                check_timeout=settings.check_timeout_seconds,
                total_timeout=settings.scan_timeout_seconds,
                redis_client=redis,
                scan_id=str(scan_id),
            )

            # Save findings
            for f in findings:
                if not f.passed:
                    await scan_service.add_finding(
                        scan_id=scan_id,
                        severity=f.severity,
                        category=f.category,
                        title=f.title,
                        description=f.description,
                        location=f.location,
                        cwe=f.cwe,
                        owasp=f.owasp,
                        fix=f.fix,
                        raw_evidence=f.raw_evidence,
                        risk_explanation=f.risk_explanation or None,
                        framework_fix=f.framework_fix,
                        detected_framework=detected_framework,
                    )

            # Mark scan as completed
            await scan_service.update_status(
                scan_id,
                ScanStatus.COMPLETED,
                score=score,
                checks_completed=12,
                completed_at=datetime.now(timezone.utc),
            )

            logger.info(
                "Scan %s completed: score=%.1f, findings=%d",
                scan_id, score, len([f for f in findings if not f.passed]),
            )

        except ValueError as e:
            # SSRF protection or validation error
            await scan_service.update_status(
                scan_id,
                ScanStatus.FAILED,
                error_message=str(e),
                completed_at=datetime.now(timezone.utc),
            )

            if redis:
                try:
                    channel = f"shieldscan:scan:{scan_id}:progress"
                    await redis.publish(
                        channel,
                        json.dumps({"event": "failed", "error": str(e)}),
                    )
                except Exception:
                    pass

        except Exception as e:
            logger.exception("Scan %s failed: %s", scan_id, e)
            await scan_service.update_status(
                scan_id,
                ScanStatus.FAILED,
                error_message="Internal scanner error",
                completed_at=datetime.now(timezone.utc),
            )

            if redis:
                try:
                    channel = f"shieldscan:scan:{scan_id}:progress"
                    await redis.publish(
                        channel,
                        json.dumps({"event": "failed", "error": "Internal scanner error"}),
                    )
                except Exception:
                    pass


async def startup(ctx: dict) -> None:
    """Worker startup — initialize Redis connection."""
    from redis.asyncio import from_url

    ctx["redis"] = from_url(
        settings.redis_url, encoding="utf-8", decode_responses=True
    )
    logger.info("ShieldScan worker started")


async def shutdown(ctx: dict) -> None:
    """Worker shutdown — close Redis connection."""
    redis = ctx.get("redis")
    if redis:
        await redis.close()
    logger.info("ShieldScan worker stopped")


class WorkerSettings:
    """arq worker configuration."""

    redis_settings = RedisSettings.from_dsn(settings.redis_url)
    functions = [process_scan]
    on_startup = startup
    on_shutdown = shutdown
    queue_name = "shieldscan:scan_queue"
    max_jobs = settings.max_concurrent_scans
    job_timeout = settings.scan_timeout_seconds + 30
