import ssl
import socket
from datetime import datetime, timezone
from urllib.parse import urlparse

from app.scanner.base import BaseCheck, CheckOutput, CheckResult


class TLSCheck(BaseCheck):
    name = "TLS/SSL"
    description = "Checks TLS version, certificate validity, and cipher strength."

    async def run(self, target_url: str, response=None) -> CheckOutput:
        findings = []
        parsed = urlparse(target_url)

        if parsed.scheme != "https":
            findings.append(CheckResult(
                title="Site not using HTTPS",
                severity="CRITICAL",
                category="TLS/SSL",
                description="The target URL is not using HTTPS encryption.",
                location=target_url,
                cwe="CWE-319",
                owasp="A02:2021",
                fix="Enable HTTPS with a valid TLS certificate.",
                risk_explanation="All traffic between your users and your site is sent in plain text. Anyone on the same network (coffee shop WiFi, hotel, airport) can read passwords, credit cards, and personal data as it travels. Search engines also penalize non-HTTPS sites.",
            ))
            return CheckOutput(check_name=self.name, findings=findings)

        hostname = parsed.hostname
        port = parsed.port or 443

        try:
            ctx = ssl.create_default_context()
            with socket.create_connection((hostname, port), timeout=10) as sock:
                with ctx.wrap_socket(sock, server_hostname=hostname) as ssock:
                    cert = ssock.getpeercert()
                    protocol_version = ssock.version()
                    cipher = ssock.cipher()

                    # Check TLS version
                    if protocol_version in ("TLSv1", "TLSv1.1"):
                        findings.append(CheckResult(
                            title=f"Outdated TLS version: {protocol_version}",
                            severity="HIGH",
                            category="TLS/SSL",
                            description=f"Server uses {protocol_version}, which has known vulnerabilities.",
                            location=f"{hostname}:{port}",
                            cwe="CWE-326",
                            owasp="A02:2021",
                            fix="Upgrade to TLS 1.2 or 1.3. Disable TLS 1.0 and 1.1.",
                            raw_evidence=f"Protocol: {protocol_version}",
                            risk_explanation=f"Your site uses {protocol_version}, which has known security flaws that attackers can exploit to decrypt your traffic. Major browsers have already dropped support for this version. Your users' data could be intercepted.",
                        ))
                    else:
                        findings.append(CheckResult(
                            title=f"TLS version: {protocol_version}",
                            severity="INFO",
                            category="TLS/SSL",
                            description=f"Server uses {protocol_version}.",
                            location=f"{hostname}:{port}",
                            passed=True,
                        ))

                    # Check certificate expiry
                    if cert:
                        not_after_str = cert.get("notAfter", "")
                        if not_after_str:
                            not_after = datetime.strptime(
                                not_after_str, "%b %d %H:%M:%S %Y %Z"
                            ).replace(tzinfo=timezone.utc)
                            days_left = (not_after - datetime.now(timezone.utc)).days

                            if days_left < 0:
                                findings.append(CheckResult(
                                    title="SSL certificate expired",
                                    severity="CRITICAL",
                                    category="TLS/SSL",
                                    description=f"Certificate expired {abs(days_left)} days ago.",
                                    location=f"{hostname}:{port}",
                                    cwe="CWE-295",
                                    owasp="A02:2021",
                                    fix="Renew the SSL certificate immediately.",
                                    raw_evidence=f"Expires: {not_after_str}",
                                    risk_explanation="Your SSL certificate has expired. Browsers are showing scary warning pages to every visitor, and most people will leave immediately. Your site is also vulnerable to man-in-the-middle attacks.",
                                ))
                            elif days_left < 30:
                                findings.append(CheckResult(
                                    title="SSL certificate expiring soon",
                                    severity="MEDIUM",
                                    category="TLS/SSL",
                                    description=f"Certificate expires in {days_left} days.",
                                    location=f"{hostname}:{port}",
                                    cwe="CWE-295",
                                    owasp="A02:2021",
                                    fix="Renew the SSL certificate before it expires.",
                                    raw_evidence=f"Expires: {not_after_str}",
                                    risk_explanation=f"Your SSL certificate expires in {days_left} days. If it expires, browsers will show a full-page warning to every visitor, and your site will appear broken and untrustworthy. Set up auto-renewal with Let's Encrypt to prevent this.",
                                ))
                            else:
                                findings.append(CheckResult(
                                    title=f"SSL certificate valid ({days_left} days)",
                                    severity="INFO",
                                    category="TLS/SSL",
                                    description=f"Certificate valid for {days_left} more days.",
                                    location=f"{hostname}:{port}",
                                    passed=True,
                                ))

                    # Check cipher strength
                    if cipher:
                        cipher_name, _, key_bits = cipher
                        if key_bits and key_bits < 128:
                            findings.append(CheckResult(
                                title=f"Weak cipher: {cipher_name} ({key_bits} bits)",
                                severity="HIGH",
                                category="TLS/SSL",
                                description="Cipher suite uses less than 128-bit encryption.",
                                location=f"{hostname}:{port}",
                                cwe="CWE-326",
                                owasp="A02:2021",
                                fix="Configure the server to use strong cipher suites (AES-256, ChaCha20).",
                                raw_evidence=f"Cipher: {cipher_name}, bits: {key_bits}",
                                risk_explanation="Your site uses weak encryption that can be broken by modern computers. An attacker could decrypt the traffic between your users and your site, exposing passwords, personal data, and session tokens.",
                            ))
                        else:
                            findings.append(CheckResult(
                                title=f"Strong cipher: {cipher_name}",
                                severity="INFO",
                                category="TLS/SSL",
                                description=f"Using {cipher_name} with {key_bits}-bit encryption.",
                                location=f"{hostname}:{port}",
                                passed=True,
                            ))

        except ssl.SSLCertVerificationError as e:
            findings.append(CheckResult(
                title="SSL certificate verification failed",
                severity="CRITICAL",
                category="TLS/SSL",
                description=f"Certificate verification error: {e}",
                location=f"{hostname}:{port}",
                cwe="CWE-295",
                owasp="A02:2021",
                fix="Install a valid SSL certificate from a trusted CA.",
                raw_evidence=str(e),
                risk_explanation="Your SSL certificate is invalid or not trusted by browsers. Visitors will see a scary warning page and most will leave immediately. This also means an attacker could impersonate your site without users knowing.",
            ))
        except Exception as e:
            return CheckOutput(check_name=self.name, error=str(e))

        return CheckOutput(check_name=self.name, findings=findings)
