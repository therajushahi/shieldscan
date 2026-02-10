import httpx

from app.scanner.base import BaseCheck, CheckOutput, CheckResult

SENSITIVE_PATHS = [
    {
        "path": "/.git/HEAD",
        "title": "Git repository exposed",
        "severity": "CRITICAL",
        "description": "Git repository metadata is publicly accessible, potentially leaking source code and secrets.",
        "cwe": "CWE-538",
        "owasp": "A05:2021",
        "fix": "Block access to .git/ directory in your web server configuration.",
        "detect": lambda r: r.status_code == 200 and "ref:" in r.text,
        "risk_explanation": "Your entire source code, commit history, and potentially secrets like API keys are publicly accessible. An attacker can download your full codebase, find hardcoded passwords, and understand your internal logic to find more vulnerabilities.",
    },
    {
        "path": "/.env",
        "title": "Environment file exposed",
        "severity": "CRITICAL",
        "description": ".env file is accessible, which may contain secrets, API keys, and credentials.",
        "cwe": "CWE-538",
        "owasp": "A05:2021",
        "fix": "Block access to .env files and ensure they are in .gitignore.",
        "detect": lambda r: r.status_code == 200 and len(r.text) > 10 and "=" in r.text,
        "risk_explanation": "Your environment file is publicly readable. This file typically contains database passwords, API keys, secret tokens, and other credentials. An attacker can use these to take over your database, cloud accounts, and third-party services.",
    },
    {
        "path": "/robots.txt",
        "title": "robots.txt found",
        "severity": "INFO",
        "description": "robots.txt may reveal hidden paths or admin areas.",
        "cwe": "CWE-200",
        "owasp": "A01:2021",
        "fix": "Review robots.txt to ensure no sensitive paths are disclosed.",
        "detect": lambda r: r.status_code == 200 and ("disallow" in r.text.lower() or "sitemap" in r.text.lower()),
        "risk_explanation": "Your robots.txt file may be listing paths you want to hide from search engines — but attackers read this file too. It can reveal admin panels, internal tools, and other sensitive areas you didn't mean to expose.",
    },
    {
        "path": "/wp-admin/",
        "title": "WordPress admin panel exposed",
        "severity": "MEDIUM",
        "description": "WordPress admin login page is publicly accessible.",
        "cwe": "CWE-200",
        "owasp": "A05:2021",
        "fix": "Restrict access to wp-admin via IP allowlisting or a VPN.",
        "detect": lambda r: r.status_code == 200 and "wordpress" in r.text.lower(),
        "risk_explanation": "Your WordPress admin login is accessible to everyone on the internet. Attackers will use automated tools to try thousands of password combinations against it. Even if your password is strong, the constant brute-force attempts waste server resources.",
    },
    {
        "path": "/phpinfo.php",
        "title": "phpinfo() exposed",
        "severity": "HIGH",
        "description": "phpinfo() page reveals PHP configuration, server paths, and environment variables.",
        "cwe": "CWE-200",
        "owasp": "A05:2021",
        "fix": "Remove phpinfo.php from production servers.",
        "detect": lambda r: r.status_code == 200 and "phpinfo" in r.text.lower(),
        "risk_explanation": "This page exposes your complete PHP configuration including file paths, database connection details, loaded modules, and environment variables. It's a goldmine for attackers planning a targeted attack on your server.",
    },
    {
        "path": "/.DS_Store",
        "title": ".DS_Store file exposed",
        "severity": "LOW",
        "description": "macOS .DS_Store file is accessible, which may reveal directory structure.",
        "cwe": "CWE-538",
        "owasp": "A05:2021",
        "fix": "Block access to .DS_Store files in web server configuration.",
        "detect": lambda r: r.status_code == 200 and len(r.content) > 0 and r.content[:4] == b"\x00\x00\x00\x01",
        "risk_explanation": "This macOS metadata file reveals the directory structure of your server. Attackers can parse it to discover hidden files and folders that you may not have intended to expose, giving them leads for further attacks.",
    },
    {
        "path": "/server-status",
        "title": "Apache server-status exposed",
        "severity": "MEDIUM",
        "description": "Apache server-status page reveals request information and server load.",
        "cwe": "CWE-200",
        "owasp": "A05:2021",
        "fix": "Restrict access to /server-status to internal IPs only.",
        "detect": lambda r: r.status_code == 200 and "apache" in r.text.lower() and "server" in r.text.lower(),
        "risk_explanation": "This page shows live information about every request hitting your server, including URLs, client IPs, and request details. Attackers can see what other users are doing and potentially steal session tokens from URLs.",
    },
]


class SensitivePathsCheck(BaseCheck):
    name = "Sensitive Paths"
    description = "Checks for exposed sensitive files and directories."

    async def run(self, target_url: str, response=None) -> CheckOutput:
        findings = []
        base_url = target_url.rstrip("/")

        try:
            async with httpx.AsyncClient(
                timeout=10,
                verify=False,
                follow_redirects=False,
                headers={"User-Agent": "ShieldScan/1.0 (Security Scanner)"},
            ) as client:
                for path_info in SENSITIVE_PATHS:
                    try:
                        resp = await client.get(f"{base_url}{path_info['path']}")
                        if path_info["detect"](resp):
                            findings.append(CheckResult(
                                title=path_info["title"],
                                severity=path_info["severity"],
                                category="Sensitive Paths",
                                description=path_info["description"],
                                location=f"{base_url}{path_info['path']}",
                                cwe=path_info["cwe"],
                                owasp=path_info["owasp"],
                                fix=path_info["fix"],
                                raw_evidence=f"HTTP {resp.status_code}, size: {len(resp.content)} bytes",
                                risk_explanation=path_info["risk_explanation"],
                            ))
                    except httpx.RequestError:
                        continue

        except Exception as e:
            return CheckOutput(check_name=self.name, error=str(e))

        if not findings:
            findings.append(CheckResult(
                title="No sensitive paths exposed",
                severity="INFO",
                category="Sensitive Paths",
                description="No common sensitive files or directories were found accessible.",
                location=target_url,
                passed=True,
            ))

        return CheckOutput(check_name=self.name, findings=findings)
