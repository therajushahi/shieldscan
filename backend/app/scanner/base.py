from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass
class CheckResult:
    title: str
    severity: str  # CRITICAL, HIGH, MEDIUM, LOW, INFO
    category: str
    description: str
    location: str = ""
    cwe: str = ""
    owasp: str = ""
    fix: str = ""
    raw_evidence: str = ""
    passed: bool = False
    risk_explanation: str = ""
    framework_fix: str | None = None


@dataclass
class CheckOutput:
    check_name: str
    findings: list[CheckResult] = field(default_factory=list)
    error: str | None = None


class BaseCheck(ABC):
    name: str = "Unknown Check"
    description: str = ""

    @abstractmethod
    async def run(self, target_url: str, response: "httpx.Response | None" = None) -> CheckOutput:
        pass
