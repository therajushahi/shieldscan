import httpx

from app.scanner.base import BaseCheck, CheckOutput, CheckResult

REQUIRED_HEADERS = {
    "Content-Security-Policy": {
        "severity": "HIGH",
        "cwe": "CWE-1021",
        "owasp": "A05:2021",
        "fix": "Add a Content-Security-Policy header to restrict resource loading sources.",
        "risk_explanation": "Without this header, attackers can inject malicious scripts into your site. They could steal user sessions, redirect to phishing pages, or mine cryptocurrency in your visitors' browsers.",
    },
    "Strict-Transport-Security": {
        "severity": "HIGH",
        "cwe": "CWE-319",
        "owasp": "A02:2021",
        "fix": "Add 'Strict-Transport-Security: max-age=63072000; includeSubDomains; preload'.",
        "risk_explanation": "Your site can be tricked into serving content over an unencrypted connection. An attacker on the same WiFi network could intercept and modify everything your users see, including login forms and personal data.",
    },
    "X-Content-Type-Options": {
        "severity": "MEDIUM",
        "cwe": "CWE-16",
        "owasp": "A05:2021",
        "fix": "Add 'X-Content-Type-Options: nosniff' to prevent MIME-type sniffing.",
        "risk_explanation": "Browsers might try to guess the type of a file and execute it as code. An attacker could upload a file that looks like an image but actually contains a script, and the browser would run it.",
    },
    "X-Frame-Options": {
        "severity": "MEDIUM",
        "cwe": "CWE-1021",
        "owasp": "A05:2021",
        "fix": "Add 'X-Frame-Options: DENY' or 'SAMEORIGIN' to prevent clickjacking.",
        "risk_explanation": "Your site can be loaded inside an invisible frame on a malicious page. Users think they're clicking on something innocent, but they're actually clicking buttons on your site — like deleting their account or transferring money.",
    },
    "Referrer-Policy": {
        "severity": "LOW",
        "cwe": "CWE-200",
        "owasp": "A05:2021",
        "fix": "Add 'Referrer-Policy: strict-origin-when-cross-origin' or stricter.",
        "risk_explanation": "When users click links on your site, the full URL (including sensitive query parameters like tokens or search terms) gets sent to the other site. This could leak private information to third parties.",
    },
    "Permissions-Policy": {
        "severity": "LOW",
        "cwe": "CWE-16",
        "owasp": "A05:2021",
        "fix": "Add a Permissions-Policy header to restrict browser feature access.",
        "risk_explanation": "Without this header, any script on your page can access the user's camera, microphone, or location. If an attacker injects code into your site, they could spy on your users through their own devices.",
    },
}


class SecurityHeadersCheck(BaseCheck):
    name = "Security Headers"
    description = "Checks for presence and configuration of security-related HTTP headers."

    async def run(self, target_url: str, response: httpx.Response | None = None) -> CheckOutput:
        findings = []
        if response is None:
            return CheckOutput(check_name=self.name, error="No response to analyze")

        headers = response.headers

        for header_name, meta in REQUIRED_HEADERS.items():
            present = header_name.lower() in {k.lower() for k in headers.keys()}
            if not present:
                findings.append(CheckResult(
                    title=f"Missing {header_name} header",
                    severity=meta["severity"],
                    category="Security Headers",
                    description=f"The {header_name} header is missing from the response.",
                    location=target_url,
                    cwe=meta["cwe"],
                    owasp=meta["owasp"],
                    fix=meta["fix"],
                    raw_evidence=f"Response headers: {dict(headers)}",
                    risk_explanation=meta["risk_explanation"],
                ))
            else:
                findings.append(CheckResult(
                    title=f"{header_name} header present",
                    severity="INFO",
                    category="Security Headers",
                    description=f"{header_name} header is properly configured.",
                    location=target_url,
                    passed=True,
                ))

        return CheckOutput(check_name=self.name, findings=findings)
