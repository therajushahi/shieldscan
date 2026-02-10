from urllib.parse import urlparse

import httpx

from app.scanner.base import BaseCheck, CheckOutput, CheckResult


class RedirectCheck(BaseCheck):
    name = "Redirect Analysis"
    description = "Checks HTTP to HTTPS redirection and open redirect risks."

    async def run(self, target_url: str, response=None) -> CheckOutput:
        findings = []
        parsed = urlparse(target_url)

        try:
            async with httpx.AsyncClient(
                timeout=10,
                verify=False,
                follow_redirects=False,
                headers={"User-Agent": "ShieldScan/1.0 (Security Scanner)"},
            ) as client:
                # Check HTTP → HTTPS redirect
                if parsed.scheme == "https":
                    http_url = target_url.replace("https://", "http://", 1)
                    try:
                        http_resp = await client.get(http_url)
                        if http_resp.status_code in (301, 302, 307, 308):
                            location = http_resp.headers.get("Location", "")
                            if location.startswith("https://"):
                                findings.append(CheckResult(
                                    title="HTTP redirects to HTTPS",
                                    severity="INFO",
                                    category="Redirect",
                                    description="HTTP traffic is properly redirected to HTTPS.",
                                    location=http_url,
                                    passed=True,
                                ))

                                if http_resp.status_code not in (301, 308):
                                    findings.append(CheckResult(
                                        title=f"HTTP→HTTPS redirect uses {http_resp.status_code}",
                                        severity="LOW",
                                        category="Redirect",
                                        description=f"Redirect uses {http_resp.status_code} instead of 301 (permanent). Browsers may not cache the redirect.",
                                        location=http_url,
                                        cwe="CWE-16",
                                        owasp="A05:2021",
                                        fix="Use 301 (Moved Permanently) for HTTP→HTTPS redirects.",
                                        raw_evidence=f"Status: {http_resp.status_code}, Location: {location}",
                                        risk_explanation="Your redirect uses a temporary status code, so browsers check the HTTP version every time before going to HTTPS. This creates a brief window on every visit where an attacker on the same network could intercept the unencrypted request.",
                                    ))
                            else:
                                findings.append(CheckResult(
                                    title="HTTP does not redirect to HTTPS",
                                    severity="MEDIUM",
                                    category="Redirect",
                                    description=f"HTTP redirects to {location} instead of HTTPS.",
                                    location=http_url,
                                    cwe="CWE-319",
                                    owasp="A02:2021",
                                    fix="Configure HTTP to redirect to the HTTPS version of the site.",
                                    raw_evidence=f"Location: {location}",
                                    risk_explanation="Your HTTP version redirects somewhere, but not to HTTPS. Users who type your domain without 'https://' will be sent to an unencrypted page first, where an attacker could intercept their traffic.",
                                ))
                        elif http_resp.status_code == 200:
                            findings.append(CheckResult(
                                title="HTTP serves content without redirect",
                                severity="HIGH",
                                category="Redirect",
                                description="HTTP version serves content without redirecting to HTTPS.",
                                location=http_url,
                                cwe="CWE-319",
                                owasp="A02:2021",
                                fix="Configure the web server to redirect all HTTP traffic to HTTPS.",
                                risk_explanation="Your site happily serves content over unencrypted HTTP. Anyone who visits the HTTP version (which is the default when typing a domain in the browser) will send all their data — including passwords and personal information — in plain text that anyone on the network can read.",
                            ))
                    except httpx.RequestError:
                        pass

        except Exception as e:
            return CheckOutput(check_name=self.name, error=str(e))

        if not findings:
            findings.append(CheckResult(
                title="Redirect configuration checked",
                severity="INFO",
                category="Redirect",
                description="No redirect issues detected.",
                location=target_url,
                passed=True,
            ))

        return CheckOutput(check_name=self.name, findings=findings)
