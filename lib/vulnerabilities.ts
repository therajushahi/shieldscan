import { Vulnerability } from "./types";

export const vulnerabilities: Vulnerability[] = [
  // Injection (5)
  {
    id: "VULN-001",
    name: "SQL Injection",
    severity: "CRITICAL",
    category: "Injection",
    description:
      "User-supplied input is concatenated directly into SQL queries without parameterization, allowing attackers to manipulate database queries, extract sensitive data, or modify records.",
    location: "/api/users?id=1' OR '1'='1",
    cwe: "CWE-89",
    fix: "Use parameterized queries or prepared statements. Never concatenate user input into SQL strings. Apply input validation and use an ORM with built-in escaping.",
    owasp: "A03:2021 - Injection",
  },
  {
    id: "VULN-002",
    name: "OS Command Injection",
    severity: "CRITICAL",
    category: "Injection",
    description:
      "User input is passed to system shell commands without sanitization. An attacker can inject arbitrary OS commands to gain full server access.",
    location: "/api/tools/ping?host=;cat /etc/passwd",
    cwe: "CWE-78",
    fix: "Avoid calling OS commands with user input. If necessary, use allowlists for permitted values and never pass raw input to shell functions.",
    owasp: "A03:2021 - Injection",
  },
  {
    id: "VULN-003",
    name: "Server-Side Request Forgery (SSRF)",
    severity: "HIGH",
    category: "Injection",
    description:
      "The application fetches resources from user-supplied URLs without validation, allowing attackers to access internal services, cloud metadata endpoints, or port-scan internal networks.",
    location: "/api/preview?url=http://169.254.169.254/latest/meta-data",
    cwe: "CWE-918",
    fix: "Validate and sanitize all user-supplied URLs. Block requests to private IP ranges and cloud metadata endpoints. Use an allowlist of permitted domains.",
    owasp: "A10:2021 - Server-Side Request Forgery",
  },
  {
    id: "VULN-004",
    name: "XML External Entity (XXE)",
    severity: "HIGH",
    category: "Injection",
    description:
      "The XML parser processes external entity references, which can be exploited to read local files, perform SSRF, or cause denial of service.",
    location: "/api/import (XML upload endpoint)",
    cwe: "CWE-611",
    fix: "Disable external entity processing in the XML parser. Use less complex data formats like JSON when possible. Apply input validation on uploaded files.",
    owasp: "A05:2021 - Security Misconfiguration",
  },
  {
    id: "VULN-005",
    name: "LDAP Injection",
    severity: "HIGH",
    category: "Injection",
    description:
      "User input is inserted into LDAP queries without proper escaping, allowing attackers to modify query logic to bypass authentication or access unauthorized directory entries.",
    location: "/api/auth/ldap?username=*)(uid=*))(|(uid=*",
    cwe: "CWE-90",
    fix: "Escape all special LDAP characters in user input. Use parameterized LDAP queries and validate input against a strict allowlist pattern.",
    owasp: "A03:2021 - Injection",
  },

  // Cross-Site Scripting (3)
  {
    id: "VULN-006",
    name: "Reflected XSS",
    severity: "HIGH",
    category: "Cross-Site Scripting",
    description:
      "User input is reflected in the HTTP response without encoding, allowing attackers to inject malicious scripts that execute in victims' browsers via crafted URLs.",
    location: "/search?q=<script>alert(document.cookie)</script>",
    cwe: "CWE-79",
    fix: "HTML-encode all user input before rendering in pages. Use Content Security Policy headers. Apply context-aware output encoding.",
    owasp: "A03:2021 - Injection",
  },
  {
    id: "VULN-007",
    name: "Stored XSS",
    severity: "CRITICAL",
    category: "Cross-Site Scripting",
    description:
      "Malicious scripts stored in the database are rendered to all users viewing the affected page, enabling session hijacking, credential theft, and defacement.",
    location: "/api/comments (rendered in /posts/:id)",
    cwe: "CWE-79",
    fix: "Sanitize and encode all user-generated content before storage and rendering. Implement CSP headers with strict script-src directives.",
    owasp: "A03:2021 - Injection",
  },
  {
    id: "VULN-008",
    name: "DOM-based XSS",
    severity: "MEDIUM",
    category: "Cross-Site Scripting",
    description:
      "Client-side JavaScript reads from attacker-controllable sources (URL hash, query params) and writes to dangerous sinks (innerHTML, document.write) without sanitization.",
    location: "assets/js/main.js:142 (document.location.hash)",
    cwe: "CWE-79",
    fix: "Avoid using innerHTML and document.write. Use textContent or safe DOM APIs. Sanitize all data from URL parameters before use in the DOM.",
    owasp: "A03:2021 - Injection",
  },

  // Authentication (4)
  {
    id: "VULN-009",
    name: "Broken Authentication",
    severity: "CRITICAL",
    category: "Authentication",
    description:
      "The authentication mechanism has flaws that allow attackers to compromise passwords, session tokens, or exploit implementation flaws to assume other users' identities.",
    location: "/api/auth/login (no account lockout after failed attempts)",
    cwe: "CWE-287",
    fix: "Implement account lockout or progressive delays after failed attempts. Use strong password policies. Store passwords with bcrypt/argon2.",
    owasp: "A07:2021 - Identification and Authentication Failures",
  },
  {
    id: "VULN-010",
    name: "JWT Misconfiguration",
    severity: "HIGH",
    category: "Authentication",
    description:
      "JWT tokens accept the 'none' algorithm or use weak signing keys, allowing attackers to forge valid tokens and bypass authentication entirely.",
    location: "/api/auth/token (alg: none accepted)",
    cwe: "CWE-345",
    fix: "Explicitly specify allowed algorithms in JWT verification. Use strong, unique secret keys (256+ bits). Reject tokens with 'none' algorithm.",
    owasp: "A07:2021 - Identification and Authentication Failures",
  },
  {
    id: "VULN-011",
    name: "No Rate Limiting on Login",
    severity: "MEDIUM",
    category: "Authentication",
    description:
      "The login endpoint has no rate limiting, enabling brute-force attacks to guess user credentials through automated rapid-fire login attempts.",
    location: "/api/auth/login (no rate limit headers observed)",
    cwe: "CWE-307",
    fix: "Implement rate limiting (e.g., 5 attempts per minute per IP). Add CAPTCHA after multiple failures. Use progressive delays between attempts.",
    owasp: "A07:2021 - Identification and Authentication Failures",
  },
  {
    id: "VULN-012",
    name: "Missing Multi-Factor Authentication",
    severity: "MEDIUM",
    category: "Authentication",
    description:
      "Sensitive operations and user accounts lack multi-factor authentication, making them vulnerable to credential stuffing and phishing attacks.",
    location: "/api/auth (no MFA endpoint detected)",
    cwe: "CWE-308",
    fix: "Implement TOTP-based MFA for all user accounts. Require MFA for sensitive operations like password changes and financial transactions.",
    owasp: "A07:2021 - Identification and Authentication Failures",
  },

  // Access Control (3)
  {
    id: "VULN-013",
    name: "Insecure Direct Object Reference (IDOR)",
    severity: "HIGH",
    category: "Access Control",
    description:
      "API endpoints use predictable object IDs without authorization checks, allowing authenticated users to access other users' data by modifying ID parameters.",
    location: "/api/users/123/profile (accessible by user 456)",
    cwe: "CWE-639",
    fix: "Implement server-side authorization checks for every object access. Use indirect references or UUIDs. Verify the requesting user owns the resource.",
    owasp: "A01:2021 - Broken Access Control",
  },
  {
    id: "VULN-014",
    name: "Privilege Escalation",
    severity: "CRITICAL",
    category: "Access Control",
    description:
      "Regular users can access administrative functions by manipulating request parameters or directly accessing admin API endpoints.",
    location: "/api/admin/users (accessible without admin role)",
    cwe: "CWE-269",
    fix: "Implement role-based access control (RBAC) with server-side enforcement. Check user roles on every request to privileged endpoints.",
    owasp: "A01:2021 - Broken Access Control",
  },
  {
    id: "VULN-015",
    name: "Missing Function-Level Access Control",
    severity: "HIGH",
    category: "Access Control",
    description:
      "The application exposes admin or privileged functionality without verifying the user's authorization level, relying only on UI hiding.",
    location: "/api/settings/global (no role check middleware)",
    cwe: "CWE-285",
    fix: "Implement authorization middleware that checks user roles before executing any privileged function. Never rely on client-side role checks alone.",
    owasp: "A01:2021 - Broken Access Control",
  },

  // Session (1)
  {
    id: "VULN-016",
    name: "Cross-Site Request Forgery (CSRF)",
    severity: "MEDIUM",
    category: "Session",
    description:
      "State-changing requests lack CSRF tokens, enabling attackers to trick authenticated users into performing unintended actions via malicious websites.",
    location: "/api/account/update (no CSRF token in POST request)",
    cwe: "CWE-352",
    fix: "Implement anti-CSRF tokens for all state-changing requests. Use SameSite cookie attribute. Validate the Origin/Referer header.",
    owasp: "A01:2021 - Broken Access Control",
  },

  // Misconfiguration (5)
  {
    id: "VULN-017",
    name: "CORS Misconfiguration",
    severity: "MEDIUM",
    category: "Misconfiguration",
    description:
      "The Access-Control-Allow-Origin header is set to wildcard (*) or reflects the requesting origin, allowing any website to make authenticated cross-origin requests.",
    location: "Response header: Access-Control-Allow-Origin: *",
    cwe: "CWE-942",
    fix: "Configure CORS to only allow specific trusted origins. Never use wildcard with credentials. Validate origins against an allowlist.",
    owasp: "A05:2021 - Security Misconfiguration",
  },
  {
    id: "VULN-018",
    name: "Missing Security Headers",
    severity: "LOW",
    category: "Misconfiguration",
    description:
      "Critical security headers are missing: Content-Security-Policy, X-Content-Type-Options, X-Frame-Options, Strict-Transport-Security, reducing browser-level protections.",
    location: "HTTP response headers (multiple missing)",
    cwe: "CWE-693",
    fix: "Add security headers: Content-Security-Policy, X-Content-Type-Options: nosniff, X-Frame-Options: DENY, Strict-Transport-Security with max-age.",
    owasp: "A05:2021 - Security Misconfiguration",
  },
  {
    id: "VULN-019",
    name: "Directory Listing Enabled",
    severity: "LOW",
    category: "Misconfiguration",
    description:
      "The web server has directory listing enabled, exposing file structure and potentially sensitive files to anyone browsing the application.",
    location: "/assets/ (directory index visible)",
    cwe: "CWE-548",
    fix: "Disable directory listing in the web server configuration. Add index files to all directories. Configure the server to return 403 for directory requests.",
    owasp: "A05:2021 - Security Misconfiguration",
  },
  {
    id: "VULN-020",
    name: "Default Credentials Active",
    severity: "CRITICAL",
    category: "Misconfiguration",
    description:
      "The application or its components (admin panel, database, monitoring) use default credentials that are publicly known and easily exploited.",
    location: "/admin (admin:admin accepted)",
    cwe: "CWE-1392",
    fix: "Change all default credentials immediately. Implement first-login password change requirements. Audit all services for default accounts.",
    owasp: "A05:2021 - Security Misconfiguration",
  },
  {
    id: "VULN-021",
    name: "Debug Mode Enabled in Production",
    severity: "MEDIUM",
    category: "Misconfiguration",
    description:
      "The application is running in debug mode, exposing detailed stack traces, configuration details, and internal paths that aid attackers in crafting exploits.",
    location: "/error (full stack trace with source paths visible)",
    cwe: "CWE-489",
    fix: "Disable debug mode in production. Configure custom error pages that don't expose internal details. Log detailed errors server-side only.",
    owasp: "A05:2021 - Security Misconfiguration",
  },

  // Cryptographic Failures (3)
  {
    id: "VULN-022",
    name: "Weak Password Hashing",
    severity: "HIGH",
    category: "Cryptographic Failures",
    description:
      "Passwords are hashed using MD5 or SHA-1 without salt, making them trivially crackable with rainbow tables or modern GPU-based attacks.",
    location: "/api/auth/register (MD5 hash detected in response timing)",
    cwe: "CWE-916",
    fix: "Use bcrypt, scrypt, or Argon2id for password hashing with unique salts per password. Set appropriate cost factors for your hardware.",
    owasp: "A02:2021 - Cryptographic Failures",
  },
  {
    id: "VULN-023",
    name: "Insecure TLS Configuration",
    severity: "MEDIUM",
    category: "Cryptographic Failures",
    description:
      "The server supports deprecated TLS versions (1.0/1.1) or weak cipher suites, allowing potential man-in-the-middle attacks to intercept encrypted traffic.",
    location: "TLS handshake (TLS 1.0 accepted, RC4 cipher available)",
    cwe: "CWE-326",
    fix: "Disable TLS 1.0 and 1.1. Only allow TLS 1.2+ with strong cipher suites. Enable HSTS. Use tools like SSL Labs to verify configuration.",
    owasp: "A02:2021 - Cryptographic Failures",
  },
  {
    id: "VULN-024",
    name: "Hardcoded Secrets in Source",
    severity: "HIGH",
    category: "Cryptographic Failures",
    description:
      "API keys, database credentials, or encryption keys are hardcoded in client-side JavaScript or exposed configuration files accessible via the web.",
    location: "/assets/js/config.js (API_KEY variable exposed)",
    cwe: "CWE-798",
    fix: "Remove all hardcoded secrets from source code. Use environment variables or a secrets manager. Rotate any exposed credentials immediately.",
    owasp: "A02:2021 - Cryptographic Failures",
  },

  // Data Exposure (3)
  {
    id: "VULN-025",
    name: "Sensitive Data in API Responses",
    severity: "HIGH",
    category: "Data Exposure",
    description:
      "API responses include sensitive fields (password hashes, internal IDs, email addresses) that should be filtered before sending to the client.",
    location: "/api/users/me (password_hash field in response)",
    cwe: "CWE-200",
    fix: "Implement response serialization that excludes sensitive fields. Use DTOs/view models to explicitly define what data is returned to clients.",
    owasp: "A01:2021 - Broken Access Control",
  },
  {
    id: "VULN-026",
    name: "Information Disclosure via Error Messages",
    severity: "LOW",
    category: "Data Exposure",
    description:
      "Verbose error messages reveal internal implementation details including database types, framework versions, file paths, and query structures.",
    location: "/api/search (SQL error exposes table schema)",
    cwe: "CWE-209",
    fix: "Return generic error messages to clients. Log detailed errors server-side. Implement a global error handler that strips sensitive information.",
    owasp: "A05:2021 - Security Misconfiguration",
  },
  {
    id: "VULN-027",
    name: "Exposed .git and .env Files",
    severity: "CRITICAL",
    category: "Data Exposure",
    description:
      "The .git directory and/or .env files are publicly accessible, exposing full source code history, configuration secrets, and database credentials.",
    location: "/.git/config and /.env (both accessible via HTTP)",
    cwe: "CWE-538",
    fix: "Block access to .git, .env, and other sensitive files in web server configuration. Add rules to deny access to dotfiles and backup files.",
    owasp: "A05:2021 - Security Misconfiguration",
  },

  // File Security (2)
  {
    id: "VULN-028",
    name: "Path Traversal",
    severity: "HIGH",
    category: "File Security",
    description:
      "File path parameters are not sanitized, allowing attackers to read arbitrary files on the server using directory traversal sequences (../).",
    location: "/api/files?path=../../../etc/passwd",
    cwe: "CWE-22",
    fix: "Validate and sanitize file paths. Use a chroot or jail directory. Reject paths containing .. sequences. Map user inputs to safe file references.",
    owasp: "A01:2021 - Broken Access Control",
  },
  {
    id: "VULN-029",
    name: "Unrestricted File Upload",
    severity: "HIGH",
    category: "File Security",
    description:
      "The file upload endpoint accepts any file type without validation, allowing attackers to upload web shells, malware, or oversized files for denial of service.",
    location: "/api/upload (no file type or size validation)",
    cwe: "CWE-434",
    fix: "Validate file types against an allowlist (check magic bytes, not just extension). Limit file size. Store uploads outside the web root. Scan for malware.",
    owasp: "A04:2021 - Insecure Design",
  },

  // Redirect (1)
  {
    id: "VULN-030",
    name: "Open Redirect",
    severity: "LOW",
    category: "Redirect",
    description:
      "The application redirects users to a URL specified in a parameter without validation, enabling phishing attacks that appear to originate from the trusted domain.",
    location: "/redirect?url=https://evil.com",
    cwe: "CWE-601",
    fix: "Validate redirect URLs against an allowlist of permitted domains. Use indirect references (redirect IDs) instead of raw URLs. Block external redirects.",
    owasp: "A01:2021 - Broken Access Control",
  },

  // Deserialization (1)
  {
    id: "VULN-031",
    name: "Insecure Deserialization",
    severity: "CRITICAL",
    category: "Deserialization",
    description:
      "The application deserializes untrusted data without validation, allowing attackers to achieve remote code execution, replay attacks, or privilege escalation.",
    location: "/api/session (serialized session object in cookie)",
    cwe: "CWE-502",
    fix: "Never deserialize untrusted data. Use signed/encrypted serialization formats. Implement integrity checks. Prefer simple data formats like JSON over native serialization.",
    owasp: "A08:2021 - Software and Data Integrity Failures",
  },

  // Supply Chain (1)
  {
    id: "VULN-032",
    name: "Vulnerable Dependencies",
    severity: "MEDIUM",
    category: "Supply Chain",
    description:
      "The application uses third-party libraries with known CVEs, including outdated versions of jQuery, Lodash, and Express with published remote code execution vulnerabilities.",
    location: "package.json (lodash@4.17.15, express@4.17.1)",
    cwe: "CWE-1104",
    fix: "Update all dependencies to latest patched versions. Implement automated dependency scanning in CI/CD. Use tools like npm audit, Snyk, or Trivy.",
    owasp: "A06:2021 - Vulnerable and Outdated Components",
  },

  // Monitoring (1)
  {
    id: "VULN-033",
    name: "Insufficient Logging and Monitoring",
    severity: "LOW",
    category: "Monitoring",
    description:
      "The application lacks logging for security-relevant events (failed logins, access control failures, input validation failures), hindering incident detection and response.",
    location: "Application-wide (no security event logging detected)",
    cwe: "CWE-778",
    fix: "Implement structured logging for all security events. Set up alerts for suspicious patterns. Ensure logs are tamper-proof and retained for at least 90 days.",
    owasp: "A09:2021 - Security Logging and Monitoring Failures",
  },

  // UI Security (1)
  {
    id: "VULN-034",
    name: "Clickjacking",
    severity: "MEDIUM",
    category: "UI Security",
    description:
      "The application can be embedded in iframes on malicious sites, allowing attackers to trick users into clicking hidden elements and performing unintended actions.",
    location: "HTTP response (missing X-Frame-Options and CSP frame-ancestors)",
    cwe: "CWE-1021",
    fix: "Set X-Frame-Options: DENY header. Add Content-Security-Policy frame-ancestors 'none' directive. Implement frame-busting JavaScript as a defense-in-depth measure.",
    owasp: "A04:2021 - Insecure Design",
  },

  // DNS Security (1)
  {
    id: "VULN-035",
    name: "Subdomain Takeover",
    severity: "HIGH",
    category: "DNS Security",
    description:
      "DNS records point to deprovisioned cloud services (S3, Heroku, GitHub Pages), allowing attackers to claim the subdomain and serve malicious content under the trusted domain.",
    location: "staging.example.com (CNAME → unclaimed S3 bucket)",
    cwe: "CWE-668",
    fix: "Audit all DNS records regularly. Remove CNAME entries pointing to deprovisioned services. Implement monitoring for dangling DNS records.",
    owasp: "A05:2021 - Security Misconfiguration",
  },
];
