from app.scanner.checks.security_headers import SecurityHeadersCheck
from app.scanner.checks.tls_check import TLSCheck
from app.scanner.checks.cors_check import CORSCheck
from app.scanner.checks.cookie_check import CookieSecurityCheck
from app.scanner.checks.info_disclosure import InfoDisclosureCheck
from app.scanner.checks.sensitive_paths import SensitivePathsCheck
from app.scanner.checks.http_methods import HTTPMethodsCheck
from app.scanner.checks.redirect_check import RedirectCheck
from app.scanner.checks.dns_check import DNSSecurityCheck
from app.scanner.checks.clickjacking import ClickjackingCheck
from app.scanner.checks.content_type import ContentTypeCheck
from app.scanner.checks.rate_limiting import RateLimitingCheck

ALL_CHECKS = [
    SecurityHeadersCheck(),
    TLSCheck(),
    CORSCheck(),
    CookieSecurityCheck(),
    InfoDisclosureCheck(),
    SensitivePathsCheck(),
    HTTPMethodsCheck(),
    RedirectCheck(),
    DNSSecurityCheck(),
    ClickjackingCheck(),
    ContentTypeCheck(),
    RateLimitingCheck(),
]

__all__ = ["ALL_CHECKS"]
