import httpx

from app.scanner.base import BaseCheck, CheckOutput, CheckResult


class CORSCheck(BaseCheck):
    name = "CORS"
    description = "Checks for overly permissive Cross-Origin Resource Sharing configuration."

    async def run(self, target_url: str, response: httpx.Response | None = None) -> CheckOutput:
        findings = []

        # Make a request with an Origin header to test CORS
        try:
            async with httpx.AsyncClient(
                timeout=10,
                verify=False,
                headers={"User-Agent": "ShieldScan/1.0 (Security Scanner)"},
            ) as client:
                cors_resp = await client.get(
                    target_url,
                    headers={"Origin": "https://evil-attacker.com"},
                )

                acao = cors_resp.headers.get("Access-Control-Allow-Origin", "")
                acac = cors_resp.headers.get("Access-Control-Allow-Credentials", "")

                if acao == "*":
                    if acac.lower() == "true":
                        findings.append(CheckResult(
                            title="CORS wildcard with credentials",
                            severity="CRITICAL",
                            category="CORS",
                            description="Access-Control-Allow-Origin is '*' with credentials allowed. This is a severe misconfiguration.",
                            location=target_url,
                            cwe="CWE-942",
                            owasp="A05:2021",
                            fix="Never use '*' with Access-Control-Allow-Credentials: true. Whitelist specific origins.",
                            raw_evidence=f"ACAO: {acao}, ACAC: {acac}",
                            risk_explanation="Any website on the internet can make requests to your API and read the responses, including authenticated data. An attacker could create a malicious page that silently steals your users' private data, session tokens, or performs actions on their behalf.",
                        ))
                    else:
                        findings.append(CheckResult(
                            title="CORS wildcard origin",
                            severity="MEDIUM",
                            category="CORS",
                            description="Access-Control-Allow-Origin is set to '*', allowing any origin.",
                            location=target_url,
                            cwe="CWE-942",
                            owasp="A05:2021",
                            fix="Restrict CORS to specific trusted origins instead of using '*'.",
                            raw_evidence=f"ACAO: {acao}",
                            risk_explanation="Any website can read responses from your API. While credentials aren't included, any public data or internal information served by your API is accessible to any site on the internet.",
                        ))
                elif acao == "https://evil-attacker.com":
                    findings.append(CheckResult(
                        title="CORS origin reflection",
                        severity="HIGH",
                        category="CORS",
                        description="Server reflects the Origin header in ACAO, allowing any origin to access resources.",
                        location=target_url,
                        cwe="CWE-942",
                        owasp="A05:2021",
                        fix="Do not reflect arbitrary origins. Use an explicit allowlist of trusted origins.",
                        raw_evidence=f"ACAO: {acao}",
                        risk_explanation="Your server trusts any website that asks. An attacker can create a page that makes requests to your site as if it were a trusted origin, potentially reading private user data and performing unauthorized actions.",
                    ))
                elif not acao:
                    findings.append(CheckResult(
                        title="CORS properly restricted",
                        severity="INFO",
                        category="CORS",
                        description="No Access-Control-Allow-Origin header for untrusted origins.",
                        location=target_url,
                        passed=True,
                    ))
                else:
                    findings.append(CheckResult(
                        title="CORS configured with specific origin",
                        severity="INFO",
                        category="CORS",
                        description=f"CORS is restricted to: {acao}",
                        location=target_url,
                        passed=True,
                    ))

        except Exception as e:
            return CheckOutput(check_name=self.name, error=str(e))

        return CheckOutput(check_name=self.name, findings=findings)
