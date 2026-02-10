import pytest

from app.scanner.base import CheckResult
from app.scanner.scoring import calculate_score


class TestScoring:
    def test_perfect_score(self):
        findings = [
            CheckResult(
                title="Header present",
                severity="INFO",
                category="test",
                description="All good",
                passed=True,
            ),
        ]
        assert calculate_score(findings) == 100

    def test_critical_deduction(self):
        findings = [
            CheckResult(
                title="Critical issue",
                severity="CRITICAL",
                category="test",
                description="Bad",
                passed=False,
            ),
        ]
        assert calculate_score(findings) == 85  # 100 - 15

    def test_mixed_findings(self):
        findings = [
            CheckResult(title="Crit", severity="CRITICAL", category="t", description="", passed=False),
            CheckResult(title="High", severity="HIGH", category="t", description="", passed=False),
            CheckResult(title="Med", severity="MEDIUM", category="t", description="", passed=False),
            CheckResult(title="Low", severity="LOW", category="t", description="", passed=False),
            CheckResult(title="Pass", severity="INFO", category="t", description="", passed=True),
        ]
        # 100 - 15 - 10 - 5 - 2 = 68
        assert calculate_score(findings) == 68

    def test_min_score_zero(self):
        findings = [
            CheckResult(title=f"Crit {i}", severity="CRITICAL", category="t", description="", passed=False)
            for i in range(10)
        ]
        # 100 - 150 = clamped to 0
        assert calculate_score(findings) == 0

    def test_no_findings(self):
        assert calculate_score([]) == 100

    def test_all_passed(self):
        findings = [
            CheckResult(title="Pass", severity="HIGH", category="t", description="", passed=True),
            CheckResult(title="Pass2", severity="CRITICAL", category="t", description="", passed=True),
        ]
        assert calculate_score(findings) == 100


class TestSSRFGuard:
    def test_private_ip_blocked(self):
        from app.scanner.ssrf_guard import is_safe_target

        safe, reason = is_safe_target("http://127.0.0.1")
        assert not safe
        assert "blocked" in reason.lower()

    def test_localhost_blocked(self):
        from app.scanner.ssrf_guard import is_safe_target

        safe, reason = is_safe_target("http://localhost")
        assert not safe

    def test_public_ip_allowed(self):
        from app.scanner.ssrf_guard import is_safe_target

        safe, reason = is_safe_target("https://example.com")
        assert safe


class TestScanCreate:
    def test_valid_url(self):
        from app.schemas.scan import ScanCreate

        scan = ScanCreate(target_url="https://example.com")
        assert scan.target_url == "https://example.com"

    def test_invalid_scheme(self):
        from app.schemas.scan import ScanCreate

        with pytest.raises(ValueError, match="http or https"):
            ScanCreate(target_url="ftp://example.com")

    def test_localhost_blocked(self):
        from app.schemas.scan import ScanCreate

        with pytest.raises(ValueError, match="not allowed"):
            ScanCreate(target_url="http://localhost:8080")

    def test_private_ip_blocked(self):
        from app.schemas.scan import ScanCreate

        with pytest.raises(ValueError, match="not allowed"):
            ScanCreate(target_url="http://192.168.1.1")

    def test_metadata_blocked(self):
        from app.schemas.scan import ScanCreate

        with pytest.raises(ValueError, match="not allowed"):
            ScanCreate(target_url="http://169.254.169.254/latest/meta-data/")

    def test_internal_hostname_blocked(self):
        from app.schemas.scan import ScanCreate

        with pytest.raises(ValueError, match="not allowed"):
            ScanCreate(target_url="http://backend.internal/api")
