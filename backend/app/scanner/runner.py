import asyncio
import json
import logging

import httpx

from app.scanner.base import BaseCheck, CheckOutput, CheckResult
from app.scanner.checks import ALL_CHECKS
from app.scanner.fix_guides import get_fix_guide
from app.scanner.scoring import calculate_score
from app.scanner.ssrf_guard import is_safe_target
from app.scanner.tech_detect import DetectedFramework, detect_framework

logger = logging.getLogger(__name__)


async def _run_single_check(
    check: BaseCheck,
    target_url: str,
    response: httpx.Response | None,
    timeout: int = 10,
) -> CheckOutput:
    try:
        return await asyncio.wait_for(
            check.run(target_url, response=response),
            timeout=timeout,
        )
    except asyncio.TimeoutError:
        return CheckOutput(check_name=check.name, error=f"Check timed out after {timeout}s")
    except Exception as e:
        return CheckOutput(check_name=check.name, error=str(e))


async def run_scan(
    target_url: str,
    checks: list[BaseCheck] | None = None,
    check_timeout: int = 10,
    total_timeout: int = 120,
    on_progress=None,
    redis_client=None,
    scan_id: str | None = None,
) -> tuple[float, list[CheckResult], str]:
    """Run all checks against a target URL.

    Args:
        target_url: URL to scan.
        checks: Optional list of checks (defaults to ALL_CHECKS).
        check_timeout: Per-check timeout in seconds.
        total_timeout: Total scan timeout in seconds.
        on_progress: Optional async callback(check_name, completed, total).
        redis_client: Optional Redis client for publishing progress.
        scan_id: Optional scan ID for Redis progress channel.

    Returns:
        Tuple of (score, list of findings, detected framework name).
    """
    if checks is None:
        checks = ALL_CHECKS

    # SSRF guard: resolve target and block private IPs
    safe, reason = is_safe_target(target_url)
    if not safe:
        raise ValueError(f"Target blocked by SSRF protection: {reason}")

    # Make initial request to share across checks
    initial_response = None
    try:
        async with httpx.AsyncClient(
            timeout=15,
            verify=False,
            follow_redirects=True,
            headers={"User-Agent": "ShieldScan/1.0 (Security Scanner)"},
        ) as client:
            initial_response = await client.get(target_url)
    except Exception as e:
        logger.warning("Initial request to %s failed: %s", target_url, e)

    # Detect framework from initial response
    detected = detect_framework(initial_response) if initial_response else None
    detected_framework = detected.framework.value if detected else DetectedFramework.UNKNOWN.value

    all_findings: list[CheckResult] = []
    total = len(checks)
    completed = 0

    # Run checks with concurrency limit
    semaphore = asyncio.Semaphore(5)

    async def run_with_semaphore(check: BaseCheck) -> CheckOutput:
        async with semaphore:
            return await _run_single_check(
                check, target_url, initial_response, timeout=check_timeout
            )

    try:
        results = await asyncio.wait_for(
            asyncio.gather(*[run_with_semaphore(c) for c in checks]),
            timeout=total_timeout,
        )

        for output in results:
            completed += 1
            if output.findings:
                all_findings.extend(output.findings)
            elif output.error:
                logger.warning("Check %s error: %s", output.check_name, output.error)

            # Publish progress
            if redis_client and scan_id:
                try:
                    channel = f"shieldscan:scan:{scan_id}:progress"
                    await redis_client.publish(
                        channel,
                        json.dumps({
                            "event": "progress",
                            "check_name": output.check_name,
                            "completed": completed,
                            "total": total,
                        }),
                    )
                except Exception:
                    pass

            if on_progress:
                await on_progress(output.check_name, completed, total)

    except asyncio.TimeoutError:
        logger.warning("Scan timed out after %ds", total_timeout)

    # Attach framework-specific fix guides to findings
    for finding in all_findings:
        if not finding.passed and finding.category:
            guide = get_fix_guide(finding.category, detected_framework)
            if guide:
                finding.framework_fix = f"// {guide['file']}\n{guide['code']}"

    score = calculate_score(all_findings)

    # Publish completion
    if redis_client and scan_id:
        try:
            channel = f"shieldscan:scan:{scan_id}:progress"
            await redis_client.publish(
                channel,
                json.dumps({
                    "event": "completed",
                    "score": score,
                    "findings_count": len([f for f in all_findings if not f.passed]),
                    "completed": total,
                    "total": total,
                }),
            )
        except Exception:
            pass

    return score, all_findings, detected_framework
