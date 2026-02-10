import asyncio
import json
import logging

from arq import create_pool
from arq.connections import RedisSettings
from fastapi import APIRouter, HTTPException, Request, status
from sse_starlette.sse import EventSourceResponse

from app.api.v1.deps import CurrentUser, DbSession
from app.core.audit import log_scan_event
from app.core.config import settings
from app.core.limiter import limiter
from app.core.redis import get_redis
from starlette.responses import Response as StarletteResponse

from app.schemas.scan import (
    FindingResponse,
    ScanCreate,
    ScanDetailResponse,
    ScanResponse,
)
from app.services.billing import BillingService
from app.services.report import generate_report
from app.services.scan import ScanService

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("", response_model=ScanResponse, status_code=status.HTTP_202_ACCEPTED)
@limiter.limit("10/hour")
async def create_scan(
    request: Request,
    scan_in: ScanCreate,
    current_user: CurrentUser,
    db: DbSession,
):
    # Quota check for free-tier users
    billing = BillingService(db)
    if not await billing.can_user_scan(current_user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Monthly scan limit reached. Upgrade to Pro for unlimited scans.",
        )

    scan_service = ScanService(db)
    scan = await scan_service.create(current_user.id, scan_in.target_url)

    await log_scan_event(
        "scan_created",
        scan_id=str(scan.id),
        user_id=str(current_user.id),
        target_url=scan_in.target_url,
    )

    # Enqueue scan job via arq
    try:
        pool = await create_pool(
            RedisSettings.from_dsn(settings.redis_url),
            default_queue_name="shieldscan:scan_queue",
        )
        await pool.enqueue_job(
            "process_scan",
            json.dumps({"scan_id": str(scan.id), "target_url": scan_in.target_url}),
        )
        await pool.aclose()
    except Exception:
        logger.warning("Failed to enqueue scan %s", scan.id, exc_info=True)

    return ScanResponse(
        id=scan.id,
        target_url=scan.target_url,
        status=scan.status.value,
        score=scan.score,
        checks_total=scan.checks_total,
        checks_completed=scan.checks_completed,
        error_message=scan.error_message,
        created_at=scan.created_at,
        started_at=scan.started_at,
        completed_at=scan.completed_at,
        findings_count=0,
    )


@router.get("", response_model=list[ScanResponse])
async def list_scans(
    current_user: CurrentUser,
    db: DbSession,
    skip: int = 0,
    limit: int = 20,
):
    scan_service = ScanService(db)
    scans = await scan_service.list_by_user(current_user.id, skip=skip, limit=limit)
    return [
        ScanResponse(
            id=s.id,
            target_url=s.target_url,
            status=s.status.value,
            score=s.score,
            checks_total=s.checks_total,
            checks_completed=s.checks_completed,
            error_message=s.error_message,
            created_at=s.created_at,
            started_at=s.started_at,
            completed_at=s.completed_at,
            findings_count=0,
        )
        for s in scans
    ]


@router.get("/{scan_id}", response_model=ScanDetailResponse)
async def get_scan(
    scan_id: str,
    current_user: CurrentUser,
    db: DbSession,
):
    import uuid

    try:
        sid = uuid.UUID(scan_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid scan ID")

    scan_service = ScanService(db)
    scan = await scan_service.get_by_id(sid)

    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")
    if scan.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Scan not found")

    is_pro = current_user.is_pro

    return ScanDetailResponse(
        id=scan.id,
        target_url=scan.target_url,
        status=scan.status.value,
        score=scan.score,
        checks_total=scan.checks_total,
        checks_completed=scan.checks_completed,
        error_message=scan.error_message,
        created_at=scan.created_at,
        started_at=scan.started_at,
        completed_at=scan.completed_at,
        findings_count=len(scan.findings),
        findings=[
            FindingResponse(
                id=f.id,
                severity=f.severity,
                category=f.category,
                title=f.title,
                description=f.description,
                location=f.location,
                cwe=f.cwe,
                owasp=f.owasp,
                fix=f.fix if is_pro else None,
                raw_evidence=f.raw_evidence if is_pro else None,
                risk_explanation=getattr(f, "risk_explanation", None),
                framework_fix=getattr(f, "framework_fix", None) if is_pro else None,
                detected_framework=getattr(f, "detected_framework", None),
                created_at=f.created_at,
            )
            for f in scan.findings
        ],
    )


@router.get("/{scan_id}/stream")
async def stream_scan_progress(
    scan_id: str,
    current_user: CurrentUser,
    db: DbSession,
):
    import uuid

    try:
        sid = uuid.UUID(scan_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid scan ID")

    scan_service = ScanService(db)
    scan = await scan_service.get_by_id(sid)

    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")
    if scan.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Scan not found")

    async def event_generator():
        r = await get_redis()
        channel = f"shieldscan:scan:{scan_id}:progress"
        pubsub = r.pubsub()
        await pubsub.subscribe(channel)

        try:
            # Send initial status
            yield {
                "event": "status",
                "data": json.dumps({
                    "status": scan.status.value,
                    "checks_completed": scan.checks_completed,
                    "checks_total": scan.checks_total,
                }),
            }

            # If scan is already done, close immediately
            if scan.status.value in ("completed", "failed"):
                yield {
                    "event": "done",
                    "data": json.dumps({"status": scan.status.value}),
                }
                return

            timeout = 130  # slightly longer than scan_timeout
            elapsed = 0
            while elapsed < timeout:
                message = await pubsub.get_message(
                    ignore_subscribe_messages=True, timeout=1.0
                )
                if message and message["type"] == "message":
                    data = json.loads(message["data"])
                    yield {"event": data.get("event", "progress"), "data": json.dumps(data)}
                    if data.get("event") in ("completed", "failed"):
                        return
                else:
                    elapsed += 1
                    # Send keepalive
                    yield {"event": "ping", "data": ""}
        finally:
            await pubsub.unsubscribe(channel)
            await pubsub.close()

    return EventSourceResponse(event_generator())


@router.get("/{scan_id}/report")
async def download_report(
    scan_id: str,
    current_user: CurrentUser,
    db: DbSession,
):
    import uuid as _uuid

    if not current_user.is_pro:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="PDF reports are a Pro feature. Upgrade to download reports.",
        )

    try:
        sid = _uuid.UUID(scan_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid scan ID")

    scan_service = ScanService(db)
    scan = await scan_service.get_by_id(sid)

    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")
    if scan.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Scan not found")

    if scan.status.value != "completed":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Report is only available for completed scans",
        )

    pdf_bytes = generate_report(scan, scan.findings)
    filename = f"shieldscan-report-{scan_id[:8]}.pdf"

    return StarletteResponse(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.delete("/{scan_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_scan(
    scan_id: str,
    current_user: CurrentUser,
    db: DbSession,
):
    import uuid

    try:
        sid = uuid.UUID(scan_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid scan ID")

    scan_service = ScanService(db)
    scan = await scan_service.get_by_id(sid)

    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")
    if scan.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Scan not found")

    await scan_service.delete(scan)
