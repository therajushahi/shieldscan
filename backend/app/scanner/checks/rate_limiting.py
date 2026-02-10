import asyncio

import httpx

from app.scanner.base import BaseCheck, CheckOutput, CheckResult


class RateLimitingCheck(BaseCheck):
    name = "Rate Limiting"
    description = "Checks if the server implements rate limiting."

    async def run(self, target_url: str, response=None) -> CheckOutput:
        findings = []

        try:
            async with httpx.AsyncClient(
                timeout=10,
                verify=False,
                headers={"User-Agent": "ShieldScan/1.0 (Security Scanner)"},
            ) as client:
                # Check for rate limit headers in initial response
                resp = response
                if resp is None:
                    resp = await client.get(target_url)

                rate_limit_headers = {
                    "X-RateLimit-Limit",
                    "X-RateLimit-Remaining",
                    "X-RateLimit-Reset",
                    "RateLimit-Limit",
                    "RateLimit-Remaining",
                    "RateLimit-Reset",
                    "Retry-After",
                    "X-Rate-Limit-Limit",
                }

                found_headers = {
                    h: resp.headers.get(h)
                    for h in rate_limit_headers
                    if resp.headers.get(h) is not None
                }

                if found_headers:
                    findings.append(CheckResult(
                        title="Rate limiting headers present",
                        severity="INFO",
                        category="Rate Limiting",
                        description=f"Rate limiting appears to be configured. Headers: {found_headers}",
                        location=target_url,
                        passed=True,
                    ))
                else:
                    # Send a small burst to detect rate limiting (5 rapid requests)
                    statuses = []
                    tasks = [client.get(target_url) for _ in range(5)]
                    responses = await asyncio.gather(*tasks, return_exceptions=True)

                    for r in responses:
                        if isinstance(r, httpx.Response):
                            statuses.append(r.status_code)

                    if 429 in statuses:
                        findings.append(CheckResult(
                            title="Rate limiting detected (429 response)",
                            severity="INFO",
                            category="Rate Limiting",
                            description="Server returns HTTP 429 under burst traffic.",
                            location=target_url,
                            passed=True,
                        ))
                    else:
                        findings.append(CheckResult(
                            title="No rate limiting detected",
                            severity="LOW",
                            category="Rate Limiting",
                            description="No rate limiting headers or 429 responses detected. The server may be vulnerable to brute-force or DoS attacks.",
                            location=target_url,
                            cwe="CWE-770",
                            owasp="A04:2021",
                            fix="Implement rate limiting (e.g., via API gateway, WAF, or application-level middleware).",
                            risk_explanation="Without rate limiting, an attacker can send thousands of requests per second to your site. They could try to guess passwords by brute force, overwhelm your server to take it offline, or abuse expensive API endpoints to run up your infrastructure costs.",
                        ))

        except Exception as e:
            return CheckOutput(check_name=self.name, error=str(e))

        return CheckOutput(check_name=self.name, findings=findings)
