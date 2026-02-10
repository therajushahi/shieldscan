import enum
from dataclasses import dataclass

import httpx


class DetectedFramework(str, enum.Enum):
    NEXTJS = "nextjs"
    EXPRESS = "express"
    DJANGO = "django"
    FLASK = "flask"
    RAILS = "rails"
    LARAVEL = "laravel"
    WORDPRESS = "wordpress"
    STATIC = "static"
    UNKNOWN = "unknown"


@dataclass
class FrameworkDetection:
    framework: DetectedFramework
    confidence: float  # 0.0 - 1.0
    evidence: str


def detect_framework(response: httpx.Response) -> FrameworkDetection:
    """Detect the web framework from an HTTP response."""
    headers = {k.lower(): v.lower() for k, v in response.headers.items()}
    body = response.text[:10000] if response.text else ""
    body_lower = body.lower()

    # Check in order of specificity

    # Next.js
    if headers.get("x-powered-by", "") == "next.js" or "__next" in body_lower or "/_next/" in body_lower:
        evidence = "x-powered-by: Next.js" if "next.js" in headers.get("x-powered-by", "") else "__next or /_next/ found in HTML"
        return FrameworkDetection(DetectedFramework.NEXTJS, 0.9, evidence)

    # Express
    if headers.get("x-powered-by", "") == "express":
        return FrameworkDetection(DetectedFramework.EXPRESS, 0.9, "x-powered-by: Express")

    # Django
    if "csrfmiddlewaretoken" in body_lower:
        return FrameworkDetection(DetectedFramework.DJANGO, 0.85, "csrfmiddlewaretoken found in HTML")
    cookies = headers.get("set-cookie", "")
    if "csrftoken" in cookies or "django" in cookies:
        return FrameworkDetection(DetectedFramework.DJANGO, 0.8, "Django CSRF cookie detected")

    # Flask/Werkzeug
    server = headers.get("server", "")
    if "werkzeug" in server:
        return FrameworkDetection(DetectedFramework.FLASK, 0.85, "Werkzeug server header")

    # Rails
    if "x-request-id" in headers and "x-runtime" in headers:
        return FrameworkDetection(DetectedFramework.RAILS, 0.7, "x-request-id + x-runtime headers")
    if "_rails" in body_lower:
        return FrameworkDetection(DetectedFramework.RAILS, 0.8, "_rails reference in HTML")

    # Laravel
    if "laravel_session" in cookies or "xsrf-token" in cookies:
        return FrameworkDetection(DetectedFramework.LARAVEL, 0.85, "Laravel session cookie detected")

    # WordPress
    if "/wp-content/" in body_lower or "/wp-includes/" in body_lower:
        return FrameworkDetection(DetectedFramework.WORDPRESS, 0.95, "wp-content/wp-includes paths in HTML")

    # Static site hosts
    if "vercel" in server or headers.get("x-vercel-id", ""):
        return FrameworkDetection(DetectedFramework.STATIC, 0.6, "Vercel hosting detected")
    if "netlify" in server or "x-nf-request-id" in headers:
        return FrameworkDetection(DetectedFramework.STATIC, 0.6, "Netlify hosting detected")
    if "cloudflare" in server:
        return FrameworkDetection(DetectedFramework.STATIC, 0.5, "Cloudflare detected")

    return FrameworkDetection(DetectedFramework.UNKNOWN, 0.0, "No framework detected")
