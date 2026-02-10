import httpx

from app.scanner.base import BaseCheck, CheckOutput, CheckResult


class ContentTypeCheck(BaseCheck):
    name = "Content-Type Validation"
    description = "Checks Content-Type header configuration."

    async def run(self, target_url: str, response: httpx.Response | None = None) -> CheckOutput:
        findings = []
        if response is None:
            return CheckOutput(check_name=self.name, error="No response to analyze")

        content_type = response.headers.get("Content-Type", "")
        xcto = response.headers.get("X-Content-Type-Options", "")

        if not content_type:
            findings.append(CheckResult(
                title="Missing Content-Type header",
                severity="MEDIUM",
                category="Content-Type",
                description="No Content-Type header set. Browsers may MIME-sniff the response.",
                location=target_url,
                cwe="CWE-16",
                owasp="A05:2021",
                fix="Set an explicit Content-Type header for all responses.",
                risk_explanation="Without a Content-Type header, browsers will try to guess what type of content is being served. An attacker could exploit this by crafting a file that gets interpreted as executable code instead of harmless data.",
            ))
        else:
            if "text/html" in content_type and "charset" not in content_type.lower():
                findings.append(CheckResult(
                    title="Content-Type missing charset",
                    severity="LOW",
                    category="Content-Type",
                    description="HTML response does not specify charset, which may enable encoding-based attacks.",
                    location=target_url,
                    cwe="CWE-16",
                    owasp="A05:2021",
                    fix="Add charset=utf-8 to the Content-Type header.",
                    raw_evidence=f"Content-Type: {content_type}",
                    risk_explanation="Without a specified character encoding, browsers may interpret text using the wrong encoding. An attacker could exploit this to inject special characters that get executed as code, bypassing other security protections.",
                ))

        if xcto.lower() != "nosniff":
            findings.append(CheckResult(
                title="X-Content-Type-Options not set to nosniff",
                severity="MEDIUM",
                category="Content-Type",
                description="Without 'nosniff', browsers may MIME-sniff responses, leading to security issues.",
                location=target_url,
                cwe="CWE-16",
                owasp="A05:2021",
                fix="Add 'X-Content-Type-Options: nosniff' header.",
                raw_evidence=f"X-Content-Type-Options: {xcto or 'missing'}",
                risk_explanation="Browsers might try to guess the type of a file and execute it as code. An attacker could upload a file that looks like an image but actually contains a script, and the browser would run it.",
            ))
        else:
            findings.append(CheckResult(
                title="X-Content-Type-Options correctly set",
                severity="INFO",
                category="Content-Type",
                description="X-Content-Type-Options is set to 'nosniff'.",
                location=target_url,
                passed=True,
            ))

        return CheckOutput(check_name=self.name, findings=findings)
