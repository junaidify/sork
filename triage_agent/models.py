"""
SORK Models — Data structures for vulnerabilities and triage.

These are Python dataclasses — think of them as blueprints that define
what a Vulnerability, a TriageDecision, and a TriageReport look like.

Key concepts:
  - @dataclass: Auto-generates __init__, __repr__ etc. from fields
  - Enum: A fixed set of named values (like a dropdown menu)
  - field(default_factory=list): Default value is a new empty list
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


# ═════════════════════════════════════════════════════════════════
# ENUMS — Fixed categories
# ═════════════════════════════════════════════════════════════════


class Severity(Enum):
    """
    How dangerous a vulnerability is. Based on CVSS score ranges
    from the triage.md severity guide.

    CRITICAL (9.0-10.0) = Fix immediately (e.g. remote code execution)
    HIGH     (7.0-8.9)  = Fix this sprint (e.g. SQL injection)
    MEDIUM   (4.0-6.9)  = Fix next sprint (e.g. missing validation)
    LOW      (0.1-3.9)  = Backlog (e.g. informational findings)
    """
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class TriageStatus(Enum):
    """
    The triage decision for a vulnerability.

    CONFIRMED     = Real threat, needs fixing
    FALSE_POSITIVE = Not a real threat (dismissed with reasoning)
    NEEDS_REVIEW  = Uncertain, needs human review
    """
    CONFIRMED = "confirmed"
    FALSE_POSITIVE = "false_positive"
    NEEDS_REVIEW = "needs_review"


# ═════════════════════════════════════════════════════════════════
# DATA MODELS
# ═════════════════════════════════════════════════════════════════


@dataclass
class Vulnerability:
    """
    A single security vulnerability found by the scanner.

    Example:
        Vulnerability(
            id="VULN-001",
            file="app.py",
            line=48,
            cwe_id="CWE-89",
            cwe_name="SQL Injection",
            severity=Severity.HIGH,
            cvss=7.5,
            confidence="HIGH",
            description="SQL query built with string concatenation",
            code_snippet='cursor.execute(f"SELECT * FROM users WHERE id={id}")',
            scanner="bandit",
        )
    """
    id: str                          # Unique ID (e.g. "VULN-001")
    file: str                        # File path where found
    line: int                        # Line number
    cwe_id: str                      # CWE classification (e.g. "CWE-89")
    cwe_name: str                    # Human name (e.g. "SQL Injection")
    severity: Severity               # How dangerous
    cvss: float                      # CVSS score (0.0-10.0)
    confidence: str                  # Scanner confidence: HIGH/MEDIUM/LOW
    description: str                 # What the vulnerability is
    code_snippet: str                # The vulnerable line of code
    scanner: str                     # Which scanner found it (bandit/secret)
    test_id: Optional[str] = None    # Scanner-specific test ID (e.g. "B608")


@dataclass
class TriageDecision:
    """
    The triage verdict for a single vulnerability.

    Links a Vulnerability to a decision (confirm/dismiss/flag)
    with reasoning explaining why.
    """
    vulnerability: Vulnerability     # The vuln being triaged
    status: TriageStatus             # Decision: confirmed/false_positive/needs_review
    reasoning: str                   # Why this decision was made


@dataclass
class TriageReport:
    """
    The final output of the Triage agent — a complete report.

    Contains all triage decisions grouped by status, plus summary stats.
    This gets rendered into the markdown report.
    """
    target_path: str                                  # What was scanned
    total_found: int = 0                              # Total vulns found
    confirmed: list[TriageDecision] = field(default_factory=list)
    false_positives: list[TriageDecision] = field(default_factory=list)
    needs_review: list[TriageDecision] = field(default_factory=list)
    timestamp: str = ""                               # When the scan ran

    @property
    def confirmed_count(self) -> int:
        return len(self.confirmed)

    @property
    def false_positive_count(self) -> int:
        return len(self.false_positives)

    @property
    def needs_review_count(self) -> int:
        return len(self.needs_review)

    @property
    def severity_breakdown(self) -> dict[str, int]:
        """Count confirmed vulnerabilities by severity level."""
        breakdown = {"critical": 0, "high": 0, "medium": 0, "low": 0}
        for decision in self.confirmed:
            breakdown[decision.vulnerability.severity.value] += 1
        return breakdown
