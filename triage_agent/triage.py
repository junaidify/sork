"""
SORK Triage Engine — Makes intelligent triage decisions.

This is the BRAIN of the Triage agent. It takes raw vulnerabilities
from the scanners and decides:
  - Is this REAL? (confirm it)
  - Is this a FALSE ALARM? (dismiss it with reasoning)
  - Am I UNSURE? (flag for human review)

The logic follows the decision matrix from agents/triage.md:
  - Hardcoded secret found → TRUE POSITIVE (CRITICAL)
  - Vulnerable dependency not actually used → FALSE POSITIVE
  - SQL injection with input sanitization → FALSE POSITIVE (mitigated)
  - Outdated library, no known exploits → NEEDS REVIEW

Key concept: "False positive detection" means looking at the code
AROUND the vulnerability to see if it's already been fixed or mitigated.
For example, if Bandit flags a SQL query, but the code uses
parameterized queries (?), it's not actually vulnerable.
"""

from datetime import datetime, timezone
from pathlib import Path

from .constants import SAFE_PATTERNS, CVSS_RANGES
from .models import (
    Severity,
    TriageDecision,
    TriageReport,
    TriageStatus,
    Vulnerability,
)


# ═════════════════════════════════════════════════════════════════
# SEVERITY CLASSIFICATION
# ═════════════════════════════════════════════════════════════════


def classify_severity(cvss: float) -> Severity:
    """
    Convert a CVSS score (0.0-10.0) to a Severity level.

    Uses the ranges from agents/triage.md:
      9.0-10.0 → CRITICAL
      7.0-8.9  → HIGH
      4.0-6.9  → MEDIUM
      0.1-3.9  → LOW

    Example:
        classify_severity(8.5)  → Severity.HIGH
        classify_severity(9.8)  → Severity.CRITICAL
    """
    for min_score, max_score, label in CVSS_RANGES:
        if min_score <= cvss <= max_score:
            return Severity(label)
    return Severity.MEDIUM  # Default fallback


# ═════════════════════════════════════════════════════════════════
# FALSE POSITIVE DETECTION
# ═════════════════════════════════════════════════════════════════


def _read_code_context(file_path: str, line: int, context_lines: int = 5) -> str:
    """
    Read the source code around a vulnerability for context.

    Returns a few lines before and after the flagged line so we can
    check if there are mitigating patterns nearby.

    Args:
        file_path: Path to the source file
        line: The flagged line number
        context_lines: How many lines before/after to read
    """
    try:
        path = Path(file_path)
        if not path.exists():
            return ""
        content = path.read_text(encoding="utf-8", errors="ignore")
        lines = content.split("\n")

        start = max(0, line - context_lines - 1)
        end = min(len(lines), line + context_lines)

        return "\n".join(lines[start:end])
    except Exception:
        return ""


def detect_false_positive(
    vuln: Vulnerability, target_path: str
) -> tuple[bool, str]:
    """
    Check if a vulnerability is actually a false positive.

    Looks at the code context around the vulnerability and checks
    for "safe patterns" that indicate the issue is mitigated.

    Returns:
        (is_false_positive, reasoning)

    Examples:
        - SQL with parameterized query → (True, "Uses parameterized query")
        - Hardcoded secret using os.getenv → (True, "Loaded from environment")
        - XSS with Jinja2 auto-escaping → (True, "Template auto-escapes")
    """
    # Build the full file path for reading context
    full_path = Path(target_path) / vuln.file
    if not full_path.exists():
        # Try the path as-is (might already be absolute)
        full_path = Path(vuln.file)

    code_context = _read_code_context(str(full_path), vuln.line)

    if not code_context:
        return False, "Could not read code context for verification"

    # Check if safe patterns exist for this CWE type
    safe_patterns = SAFE_PATTERNS.get(vuln.cwe_id, [])

    for pattern in safe_patterns:
        if pattern in code_context:
            return True, f"Code contains safe pattern: '{pattern}' — vulnerability is mitigated"

    # Additional heuristic checks:

    # Check if the line is in a comment or docstring
    if vuln.code_snippet.strip().startswith("#"):
        return True, "Flagged code is in a comment, not executable"

    # Check if this is in a test file (test vulnerabilities are intentional)
    if "test" in vuln.file.lower() and "vuln" in vuln.file.lower():
        # This could be our test-vulns app — check if it's already fixed
        if "FIXED" in code_context or "✅" in code_context:
            return True, "Code is marked as FIXED — vulnerability has been remediated"

    return False, "No mitigating patterns found — vulnerability appears genuine"


# ═════════════════════════════════════════════════════════════════
# TRIAGE DECISION ENGINE
# ═════════════════════════════════════════════════════════════════


def triage_vulnerability(
    vuln: Vulnerability, target_path: str
) -> TriageDecision:
    """
    Make a triage decision for a single vulnerability.

    Decision process:
      1. Check for false positives (safe patterns in code)
      2. If confidence is LOW, flag for review
      3. Otherwise, confirm as a real threat

    Returns a TriageDecision with the verdict and reasoning.
    """
    # Step 1: Check for false positives
    is_fp, reasoning = detect_false_positive(vuln, target_path)

    if is_fp:
        return TriageDecision(
            vulnerability=vuln,
            status=TriageStatus.FALSE_POSITIVE,
            reasoning=reasoning,
        )

    # Step 2: Low confidence = needs review (don't guess)
    if vuln.confidence == "LOW":
        return TriageDecision(
            vulnerability=vuln,
            status=TriageStatus.NEEDS_REVIEW,
            reasoning=f"Scanner confidence is LOW — {reasoning}. Needs manual review.",
        )

    # Step 3: Confirmed threat
    return TriageDecision(
        vulnerability=vuln,
        status=TriageStatus.CONFIRMED,
        reasoning=reasoning,
    )


# ═════════════════════════════════════════════════════════════════
# MAIN TRIAGE ORCHESTRATOR
# ═════════════════════════════════════════════════════════════════


def run_triage(
    vulnerabilities: list[Vulnerability], target_path: str
) -> TriageReport:
    """
    Run triage on all vulnerabilities and produce a complete report.

    This is the main entry point for the triage engine.
    It processes each vulnerability through the decision engine
    and categorizes them into confirmed/false_positive/needs_review.

    Args:
        vulnerabilities: List of vulns from all scanners
        target_path: The path that was scanned (for code context)

    Returns:
        A TriageReport ready for rendering
    """
    report = TriageReport(
        target_path=target_path,
        total_found=len(vulnerabilities),
        timestamp=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
    )

    for vuln in vulnerabilities:
        decision = triage_vulnerability(vuln, target_path)

        if decision.status == TriageStatus.CONFIRMED:
            report.confirmed.append(decision)
        elif decision.status == TriageStatus.FALSE_POSITIVE:
            report.false_positives.append(decision)
        else:
            report.needs_review.append(decision)

    # Sort confirmed by severity (critical first)
    severity_order = {
        Severity.CRITICAL: 0,
        Severity.HIGH: 1,
        Severity.MEDIUM: 2,
        Severity.LOW: 3,
    }
    report.confirmed.sort(
        key=lambda d: severity_order.get(d.vulnerability.severity, 99)
    )

    return report
