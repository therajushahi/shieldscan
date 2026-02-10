import httpx

from app.scanner.base import BaseCheck, CheckOutput, CheckResult


class CookieSecurityCheck(BaseCheck):
    name = "Cookie Security"
    description = "Checks cookie security attributes: Secure, HttpOnly, SameSite."

    async def run(self, target_url: str, response: httpx.Response | None = None) -> CheckOutput:
        findings = []
        if response is None:
            return CheckOutput(check_name=self.name, error="No response to analyze")

        cookies = response.headers.get_list("set-cookie")

        if not cookies:
            findings.append(CheckResult(
                title="No cookies set",
                severity="INFO",
                category="Cookie Security",
                description="The server did not set any cookies.",
                location=target_url,
                passed=True,
            ))
            return CheckOutput(check_name=self.name, findings=findings)

        for cookie_str in cookies:
            parts = cookie_str.split(";")
            cookie_name = parts[0].split("=")[0].strip() if parts else "unknown"
            flags = {p.strip().lower() for p in parts[1:]}
            flag_names = {f.split("=")[0] for f in flags}

            is_https = target_url.startswith("https")

            if is_https and "secure" not in flag_names:
                findings.append(CheckResult(
                    title=f"Cookie '{cookie_name}' missing Secure flag",
                    severity="MEDIUM",
                    category="Cookie Security",
                    description=f"Cookie '{cookie_name}' does not have the Secure flag, allowing transmission over HTTP.",
                    location=target_url,
                    cwe="CWE-614",
                    owasp="A02:2021",
                    fix=f"Add the Secure flag to the '{cookie_name}' cookie.",
                    raw_evidence=cookie_str[:200],
                    risk_explanation=f"The '{cookie_name}' cookie can be sent over unencrypted HTTP connections. If a user visits the HTTP version of your site (even accidentally), their cookie is sent in plain text and can be stolen by anyone on the same network.",
                ))

            if "httponly" not in flag_names:
                findings.append(CheckResult(
                    title=f"Cookie '{cookie_name}' missing HttpOnly flag",
                    severity="MEDIUM",
                    category="Cookie Security",
                    description=f"Cookie '{cookie_name}' is accessible via JavaScript, increasing XSS impact.",
                    location=target_url,
                    cwe="CWE-1004",
                    owasp="A05:2021",
                    fix=f"Add the HttpOnly flag to the '{cookie_name}' cookie.",
                    raw_evidence=cookie_str[:200],
                    risk_explanation=f"The '{cookie_name}' cookie can be read by JavaScript. If an attacker finds any XSS vulnerability on your site, they can steal this cookie instantly and take over user sessions. HttpOnly prevents JavaScript from accessing it.",
                ))

            has_samesite = any("samesite" in f for f in flags)
            if not has_samesite:
                findings.append(CheckResult(
                    title=f"Cookie '{cookie_name}' missing SameSite attribute",
                    severity="LOW",
                    category="Cookie Security",
                    description=f"Cookie '{cookie_name}' does not set SameSite, allowing cross-site requests.",
                    location=target_url,
                    cwe="CWE-1275",
                    owasp="A01:2021",
                    fix=f"Add SameSite=Strict or SameSite=Lax to the '{cookie_name}' cookie.",
                    raw_evidence=cookie_str[:200],
                    risk_explanation=f"The '{cookie_name}' cookie is sent with every request to your site, even from other websites. An attacker could create a page that makes your users unknowingly submit forms or trigger actions on your site (CSRF attacks).",
                ))

        return CheckOutput(check_name=self.name, findings=findings)
