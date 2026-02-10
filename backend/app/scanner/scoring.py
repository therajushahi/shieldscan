from app.scanner.base import CheckResult

SEVERITY_WEIGHTS = {
    "CRITICAL": 15,
    "HIGH": 10,
    "MEDIUM": 5,
    "LOW": 2,
    "INFO": 0,
}


def calculate_score(findings: list[CheckResult]) -> float:
    failed_findings = [f for f in findings if not f.passed]
    total_deduction = sum(
        SEVERITY_WEIGHTS.get(f.severity, 0) for f in failed_findings
    )
    score = max(0, min(100, 100 - total_deduction))
    return round(score, 1)
