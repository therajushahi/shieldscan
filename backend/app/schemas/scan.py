import ipaddress
import uuid
from datetime import datetime
from urllib.parse import urlparse

from pydantic import BaseModel, Field, field_validator

# Private/reserved IP ranges to block (SSRF protection)
_BLOCKED_NETWORKS = [
    ipaddress.ip_network("10.0.0.0/8"),
    ipaddress.ip_network("172.16.0.0/12"),
    ipaddress.ip_network("192.168.0.0/16"),
    ipaddress.ip_network("127.0.0.0/8"),
    ipaddress.ip_network("169.254.0.0/16"),
    ipaddress.ip_network("0.0.0.0/8"),
    ipaddress.ip_network("::1/128"),
    ipaddress.ip_network("fc00::/7"),
    ipaddress.ip_network("fe80::/10"),
]

_BLOCKED_HOSTNAMES = {
    "localhost",
    "metadata.google.internal",
    "169.254.169.254",
}


class ScanCreate(BaseModel):
    target_url: str = Field(..., max_length=2048)

    @field_validator("target_url")
    @classmethod
    def validate_target_url(cls, v: str) -> str:
        parsed = urlparse(v)
        if parsed.scheme not in ("http", "https"):
            raise ValueError("URL must use http or https scheme")
        if not parsed.hostname:
            raise ValueError("URL must have a valid hostname")

        hostname = parsed.hostname.lower()

        # Block known dangerous hostnames
        if hostname in _BLOCKED_HOSTNAMES:
            raise ValueError("Scanning localhost or metadata endpoints is not allowed")

        # Block Docker internal hostnames
        if hostname.endswith(".internal") or hostname.endswith(".local"):
            raise ValueError("Scanning internal network hosts is not allowed")

        # Check if hostname is a direct IP address in private ranges
        try:
            ip = ipaddress.ip_address(hostname)
            for network in _BLOCKED_NETWORKS:
                if ip in network:
                    raise ValueError("Scanning private/reserved IP addresses is not allowed")
        except ValueError as e:
            if "not allowed" in str(e):
                raise
            # Not an IP address — that's fine, it's a domain name

        return v


class ScanResponse(BaseModel):
    id: uuid.UUID
    target_url: str
    status: str
    score: float | None
    checks_total: int
    checks_completed: int
    error_message: str | None
    created_at: datetime
    started_at: datetime | None
    completed_at: datetime | None
    findings_count: int = 0

    model_config = {"from_attributes": True}


class ScanDetailResponse(ScanResponse):
    findings: list["FindingResponse"] = []


class FindingResponse(BaseModel):
    id: uuid.UUID
    severity: str
    category: str
    title: str
    description: str
    location: str | None
    cwe: str | None
    owasp: str | None
    fix: str | None
    raw_evidence: str | None
    risk_explanation: str | None = None
    framework_fix: str | None = None
    detected_framework: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


# Rebuild model to resolve forward references
ScanDetailResponse.model_rebuild()
