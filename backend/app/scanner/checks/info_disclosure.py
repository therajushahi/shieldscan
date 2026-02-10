import httpx

from app.scanner.base import BaseCheck, CheckOutput, CheckResult

LEAKY_HEADERS = {
    "Server": {
        "severity": "LOW",
        "description": "Server header reveals web server software and version.",
        "fix": "Remove or obfuscate the Server header to prevent fingerprinting.",
        "risk_explanation": "Your server is advertising exactly what software and version it runs. Attackers use this to look up known vulnerabilities for that specific version and attack your site with ready-made exploits.",
    },
    "X-Powered-By": {
        "severity": "MEDIUM",
        "description": "X-Powered-By header reveals the backend framework/technology.",
        "fix": "Remove the X-Powered-By header from responses.",
        "risk_explanation": "Your site reveals which programming framework it uses. Attackers use this to narrow down their attacks — each framework has its own set of known vulnerabilities, and this information makes their job much easier.",
    },
    "X-AspNet-Version": {
        "severity": "MEDIUM",
        "description": "X-AspNet-Version reveals the ASP.NET version in use.",
        "fix": "Remove the X-AspNet-Version header from responses.",
        "risk_explanation": "Your site reveals the exact ASP.NET version it uses. Attackers can look up security vulnerabilities specific to this version and launch targeted attacks against your application.",
    },
    "X-AspNetMvc-Version": {
        "severity": "MEDIUM",
        "description": "X-AspNetMvc-Version reveals the MVC framework version.",
        "fix": "Remove the X-AspNetMvc-Version header from responses.",
        "risk_explanation": "Your site reveals the exact ASP.NET MVC version in use. This gives attackers a blueprint for which specific vulnerabilities to try, making it much faster to find a way in.",
    },
}


class InfoDisclosureCheck(BaseCheck):
    name = "Information Disclosure"
    description = "Checks for server software version leaks and technology fingerprinting."

    async def run(self, target_url: str, response: httpx.Response | None = None) -> CheckOutput:
        findings = []
        if response is None:
            return CheckOutput(check_name=self.name, error="No response to analyze")

        for header_name, meta in LEAKY_HEADERS.items():
            value = response.headers.get(header_name)
            if value:
                findings.append(CheckResult(
                    title=f"{header_name} header discloses information",
                    severity=meta["severity"],
                    category="Information Disclosure",
                    description=f"{meta['description']} Value: {value}",
                    location=target_url,
                    cwe="CWE-200",
                    owasp="A05:2021",
                    fix=meta["fix"],
                    raw_evidence=f"{header_name}: {value}",
                    risk_explanation=meta["risk_explanation"],
                ))

        if not findings:
            findings.append(CheckResult(
                title="No information disclosure via headers",
                severity="INFO",
                category="Information Disclosure",
                description="No sensitive information leaked through response headers.",
                location=target_url,
                passed=True,
            ))

        return CheckOutput(check_name=self.name, findings=findings)
