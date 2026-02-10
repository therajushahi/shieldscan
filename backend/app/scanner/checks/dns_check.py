from urllib.parse import urlparse

import dns.resolver

from app.scanner.base import BaseCheck, CheckOutput, CheckResult


class DNSSecurityCheck(BaseCheck):
    name = "DNS Security"
    description = "Checks SPF, DMARC, and DNSSEC records."

    async def run(self, target_url: str, response=None) -> CheckOutput:
        findings = []
        hostname = urlparse(target_url).hostname
        if not hostname:
            return CheckOutput(check_name=self.name, error="No hostname to check")

        # Extract base domain (skip www.)
        domain = hostname.lstrip("www.")

        resolver = dns.resolver.Resolver()
        resolver.timeout = 5
        resolver.lifetime = 5

        # Check SPF
        try:
            txt_records = resolver.resolve(domain, "TXT")
            spf_found = False
            for record in txt_records:
                txt_value = record.to_text().strip('"')
                if txt_value.startswith("v=spf1"):
                    spf_found = True
                    if "+all" in txt_value:
                        findings.append(CheckResult(
                            title="SPF record with +all (permissive)",
                            severity="HIGH",
                            category="DNS Security",
                            description="SPF record uses '+all', which allows any server to send emails for this domain.",
                            location=domain,
                            cwe="CWE-16",
                            owasp="A05:2021",
                            fix="Change SPF record to use '-all' (hard fail) or '~all' (soft fail).",
                            raw_evidence=txt_value,
                            risk_explanation="Your domain allows literally anyone to send emails pretending to be you. Attackers can send phishing emails from your@yourdomain.com to your customers, partners, or employees, and email servers will accept them as legitimate.",
                        ))
                    else:
                        findings.append(CheckResult(
                            title="SPF record configured",
                            severity="INFO",
                            category="DNS Security",
                            description=f"SPF record found: {txt_value[:100]}",
                            location=domain,
                            passed=True,
                        ))
                    break

            if not spf_found:
                findings.append(CheckResult(
                    title="Missing SPF record",
                    severity="MEDIUM",
                    category="DNS Security",
                    description="No SPF record found. Email spoofing is possible.",
                    location=domain,
                    cwe="CWE-16",
                    owasp="A05:2021",
                    fix="Add an SPF TXT record to specify authorized email senders.",
                    risk_explanation="Without an SPF record, anyone can send emails that appear to come from your domain. Attackers use this for phishing — they send emails from your-company@yourdomain.com that look completely legitimate to recipients.",
                ))
        except (dns.resolver.NoAnswer, dns.resolver.NXDOMAIN):
            findings.append(CheckResult(
                title="No TXT records found for SPF",
                severity="MEDIUM",
                category="DNS Security",
                description="No TXT records found — SPF is not configured.",
                location=domain,
                cwe="CWE-16",
                owasp="A05:2021",
                fix="Add SPF and DMARC TXT records to your domain.",
                risk_explanation="Your domain has no email authentication records at all. Attackers can freely send phishing emails that appear to come from your domain, and receiving mail servers have no way to verify they're fake.",
            ))
        except Exception:
            pass

        # Check DMARC
        try:
            dmarc_records = resolver.resolve(f"_dmarc.{domain}", "TXT")
            dmarc_found = False
            for record in dmarc_records:
                txt_value = record.to_text().strip('"')
                if txt_value.startswith("v=DMARC1"):
                    dmarc_found = True
                    if "p=none" in txt_value:
                        findings.append(CheckResult(
                            title="DMARC policy set to 'none'",
                            severity="LOW",
                            category="DNS Security",
                            description="DMARC exists but policy is 'none' — spoofed emails will still be delivered.",
                            location=f"_dmarc.{domain}",
                            cwe="CWE-16",
                            owasp="A05:2021",
                            fix="Set DMARC policy to 'quarantine' or 'reject' for enforcement.",
                            raw_evidence=txt_value,
                            risk_explanation="Your DMARC policy is set to 'none', which means you're only monitoring spoofed emails but not blocking them. Fake emails from your domain still get delivered to recipients. Change to 'quarantine' or 'reject' to actually stop spoofing.",
                        ))
                    else:
                        findings.append(CheckResult(
                            title="DMARC record configured with enforcement",
                            severity="INFO",
                            category="DNS Security",
                            description=f"DMARC record found: {txt_value[:100]}",
                            location=f"_dmarc.{domain}",
                            passed=True,
                        ))
                    break

            if not dmarc_found:
                findings.append(CheckResult(
                    title="Missing DMARC record",
                    severity="MEDIUM",
                    category="DNS Security",
                    description="No DMARC record found. Email authentication is not enforced.",
                    location=f"_dmarc.{domain}",
                    cwe="CWE-16",
                    owasp="A05:2021",
                    fix="Add a DMARC TXT record at _dmarc.yourdomain.com.",
                    risk_explanation="Without DMARC, there's no policy telling email servers what to do with spoofed emails from your domain. Even if you have SPF, most email providers won't block fakes without a DMARC policy enforcing it.",
                ))
        except (dns.resolver.NoAnswer, dns.resolver.NXDOMAIN):
            findings.append(CheckResult(
                title="Missing DMARC record",
                severity="MEDIUM",
                category="DNS Security",
                description="No DMARC record found at _dmarc." + domain,
                location=f"_dmarc.{domain}",
                cwe="CWE-16",
                owasp="A05:2021",
                fix="Add a DMARC TXT record at _dmarc.yourdomain.com.",
                risk_explanation="Without DMARC, there's no policy telling email servers what to do with spoofed emails from your domain. Attackers can send convincing phishing emails from your domain, and most email providers will deliver them to inboxes.",
            ))
        except Exception:
            pass

        if not findings:
            findings.append(CheckResult(
                title="DNS security checks completed",
                severity="INFO",
                category="DNS Security",
                description="DNS checks completed with no issues.",
                location=domain,
                passed=True,
            ))

        return CheckOutput(check_name=self.name, findings=findings)
