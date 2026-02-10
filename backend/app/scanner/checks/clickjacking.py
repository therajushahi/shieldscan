import httpx

from app.scanner.base import BaseCheck, CheckOutput, CheckResult


class ClickjackingCheck(BaseCheck):
    name = "Clickjacking"
    description = "Checks for clickjacking protection via X-Frame-Options and CSP frame-ancestors."

    async def run(self, target_url: str, response: httpx.Response | None = None) -> CheckOutput:
        findings = []
        if response is None:
            return CheckOutput(check_name=self.name, error="No response to analyze")

        xfo = response.headers.get("X-Frame-Options", "")
        csp = response.headers.get("Content-Security-Policy", "")

        has_xfo = xfo.upper() in ("DENY", "SAMEORIGIN")
        has_frame_ancestors = "frame-ancestors" in csp.lower()

        if not has_xfo and not has_frame_ancestors:
            findings.append(CheckResult(
                title="No clickjacking protection",
                severity="MEDIUM",
                category="Clickjacking",
                description="Neither X-Frame-Options nor CSP frame-ancestors is set. Page can be embedded in iframes.",
                location=target_url,
                cwe="CWE-1021",
                owasp="A05:2021",
                fix="Add 'X-Frame-Options: DENY' or CSP 'frame-ancestors' directive.",
                raw_evidence=f"X-Frame-Options: {xfo or 'missing'}, CSP: {csp[:200] or 'missing'}",
                risk_explanation="Your site can be loaded inside an invisible frame on a malicious page. Users think they're clicking on something innocent, but they're actually performing actions on your site — like deleting their account, changing settings, or making purchases.",
            ))
        else:
            findings.append(CheckResult(
                title="Clickjacking protection configured",
                severity="INFO",
                category="Clickjacking",
                description="Page is protected against clickjacking via "
                + ("X-Frame-Options" if has_xfo else "CSP frame-ancestors") + ".",
                location=target_url,
                passed=True,
            ))

        return CheckOutput(check_name=self.name, findings=findings)
