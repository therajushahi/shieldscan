import httpx

from app.scanner.base import BaseCheck, CheckOutput, CheckResult

DANGEROUS_METHODS = {"TRACE", "PUT", "DELETE", "PATCH"}


class HTTPMethodsCheck(BaseCheck):
    name = "HTTP Methods"
    description = "Checks for dangerous HTTP methods (TRACE, PUT, DELETE) being enabled."

    async def run(self, target_url: str, response=None) -> CheckOutput:
        findings = []

        try:
            async with httpx.AsyncClient(
                timeout=10,
                verify=False,
                headers={"User-Agent": "ShieldScan/1.0 (Security Scanner)"},
            ) as client:
                # OPTIONS request to discover allowed methods
                try:
                    opts = await client.options(target_url)
                    allow_header = opts.headers.get("Allow", "")
                    allowed_methods = {m.strip().upper() for m in allow_header.split(",") if m.strip()}
                except httpx.RequestError:
                    allowed_methods = set()

                # Test TRACE directly
                try:
                    trace_resp = await client.request("TRACE", target_url)
                    if trace_resp.status_code == 200:
                        allowed_methods.add("TRACE")
                except httpx.RequestError:
                    pass

                dangerous_enabled = allowed_methods & DANGEROUS_METHODS

                if "TRACE" in dangerous_enabled:
                    findings.append(CheckResult(
                        title="TRACE method enabled",
                        severity="MEDIUM",
                        category="HTTP Methods",
                        description="TRACE method is enabled, which can be exploited for Cross-Site Tracing (XST) attacks.",
                        location=target_url,
                        cwe="CWE-693",
                        owasp="A05:2021",
                        fix="Disable the TRACE HTTP method in your web server configuration.",
                        raw_evidence=f"Allowed methods: {allow_header or 'TRACE confirmed via direct test'}",
                        risk_explanation="The TRACE method echoes back whatever is sent to the server, including cookies and authentication headers. An attacker can use this to steal HttpOnly cookies that are normally protected from JavaScript, bypassing your cookie security.",
                    ))

                other_dangerous = dangerous_enabled - {"TRACE"}
                if other_dangerous:
                    findings.append(CheckResult(
                        title=f"Dangerous HTTP methods enabled: {', '.join(other_dangerous)}",
                        severity="LOW",
                        category="HTTP Methods",
                        description=f"Methods {', '.join(other_dangerous)} are enabled. Review if they are intentional.",
                        location=target_url,
                        cwe="CWE-16",
                        owasp="A05:2021",
                        fix="Disable unnecessary HTTP methods. Only allow GET, POST, HEAD, and OPTIONS.",
                        raw_evidence=f"Allowed methods: {allow_header}",
                        risk_explanation=f"Your server accepts {', '.join(other_dangerous)} requests that could allow attackers to modify or delete data on your server. Unless your application specifically needs these methods, they should be disabled to reduce your attack surface.",
                    ))

                if not dangerous_enabled:
                    findings.append(CheckResult(
                        title="No dangerous HTTP methods enabled",
                        severity="INFO",
                        category="HTTP Methods",
                        description="Only safe HTTP methods appear to be enabled.",
                        location=target_url,
                        passed=True,
                    ))

        except Exception as e:
            return CheckOutput(check_name=self.name, error=str(e))

        return CheckOutput(check_name=self.name, findings=findings)
