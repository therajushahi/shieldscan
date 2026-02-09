import { HiddenFinding } from "./types";

export const hiddenFindings: HiddenFinding[] = [
  {
    id: "ADV-001",
    name: "Cloud Metadata Exposure",
    severity: "CRITICAL",
    category: "Cloud Security",
    description:
      "The application can access cloud instance metadata endpoints (169.254.169.254), potentially exposing IAM credentials and service account tokens.",
  },
  {
    id: "ADV-002",
    name: "GraphQL Introspection Enabled",
    severity: "MEDIUM",
    category: "API Security",
    description:
      "GraphQL introspection is enabled in production, exposing the entire API schema including hidden fields and mutations to attackers.",
  },
  {
    id: "ADV-003",
    name: "WebSocket Origin Bypass",
    severity: "HIGH",
    category: "API Security",
    description:
      "WebSocket connections do not validate the Origin header, allowing cross-site WebSocket hijacking attacks from malicious pages.",
  },
  {
    id: "ADV-004",
    name: "Race Condition in Transaction Processing",
    severity: "HIGH",
    category: "Business Logic",
    description:
      "Time-of-check to time-of-use (TOCTOU) race condition in payment processing allows double-spending through concurrent requests.",
  },
  {
    id: "ADV-005",
    name: "Mass Assignment Vulnerability",
    severity: "HIGH",
    category: "API Security",
    description:
      "API endpoints bind request parameters directly to internal objects, allowing attackers to modify protected fields like role, balance, or admin status.",
  },
  {
    id: "ADV-006",
    name: "Kubernetes Dashboard Exposed",
    severity: "CRITICAL",
    category: "Infrastructure",
    description:
      "The Kubernetes dashboard is publicly accessible without authentication, providing full cluster control to anyone who discovers the endpoint.",
  },
  {
    id: "ADV-007",
    name: "S3 Bucket with Public Read Access",
    severity: "CRITICAL",
    category: "Cloud Security",
    description:
      "An S3 bucket containing user data and application backups is configured with public read access, exposing sensitive data to the internet.",
  },
  {
    id: "ADV-008",
    name: "Container Escape Vector",
    severity: "CRITICAL",
    category: "Infrastructure",
    description:
      "Containers run with elevated privileges (--privileged flag) and host network access, enabling breakout to the underlying host system.",
  },
  {
    id: "ADV-009",
    name: "DNS Zone Transfer Allowed",
    severity: "MEDIUM",
    category: "DNS Security",
    description:
      "The DNS server allows zone transfers (AXFR) from any source, exposing all DNS records and internal network topology.",
  },
  {
    id: "ADV-010",
    name: "HTTP Request Smuggling",
    severity: "HIGH",
    category: "Network Security",
    description:
      "Discrepancies between frontend proxy and backend server HTTP parsing enable request smuggling, bypassing security controls and poisoning caches.",
  },
  {
    id: "ADV-011",
    name: "Prototype Pollution",
    severity: "HIGH",
    category: "Application Security",
    description:
      "JavaScript object merging functions allow attackers to inject properties into Object.prototype, potentially leading to remote code execution or authentication bypass.",
  },
  {
    id: "ADV-012",
    name: "CRLF Injection",
    severity: "MEDIUM",
    category: "Injection",
    description:
      "User input is reflected in HTTP response headers without sanitization, allowing header injection, response splitting, and cache poisoning attacks.",
  },
  {
    id: "ADV-013",
    name: "OAuth Token Leak via Redirect",
    severity: "HIGH",
    category: "Authentication",
    description:
      "OAuth callback accepts open redirect URIs, allowing attackers to steal authorization codes and access tokens through malicious redirect endpoints.",
  },
  {
    id: "ADV-014",
    name: "Insecure WebRTC Configuration",
    severity: "MEDIUM",
    category: "Network Security",
    description:
      "WebRTC STUN/TURN servers expose internal IP addresses and the configuration allows unauthorized media relay through misconfigured TURN credentials.",
  },
  {
    id: "ADV-015",
    name: "Server-Side Template Injection (SSTI)",
    severity: "CRITICAL",
    category: "Injection",
    description:
      "User input is embedded in server-side templates without sandboxing, allowing attackers to execute arbitrary code on the server through template expressions.",
  },
];
