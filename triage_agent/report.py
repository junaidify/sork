"""
SORK Report Generator — Creates the markdown triage report.

Takes a TriageReport (from the triage engine) and renders it as
a formatted markdown document matching the template in agents/triage.md.

The report includes:
  - Summary statistics (total, confirmed, false positives, needs review)
  - Severity breakdown table
  - Detailed sections for each severity level
  - Recommendations
  - SORK signature footer
"""

from .models import Severity, TriageDecision, TriageReport, TriageStatus


# ═════════════════════════════════════════════════════════════════
# SEVERITY EMOJI MAPPING (for pretty output)
# ═════════════════════════════════════════════════════════════════

SEVERITY_EMOJI = {
    Severity.CRITICAL: "🔴",
    Severity.HIGH: "🟠",
    Severity.MEDIUM: "🟡",
    Severity.LOW: "🔵",
}

STATUS_EMOJI = {
    TriageStatus.CONFIRMED: "⚠️",
    TriageStatus.FALSE_POSITIVE: "✅",
    TriageStatus.NEEDS_REVIEW: "🔍",
}


# ═════════════════════════════════════════════════════════════════
# REPORT GENERATOR
# ═════════════════════════════════════════════════════════════════


def generate_report(report: TriageReport) -> str:
    """
    Generate a full markdown triage report.

    Follows the template defined in agents/triage.md.
    """
    sections = [
        _header(report),
        _summary(report),
        _severity_breakdown(report),
    ]

    # Add sections for confirmed vulnerabilities by severity
    breakdown = report.severity_breakdown
    if breakdown["critical"] > 0:
        sections.append(_vuln_section("Critical Issues", Severity.CRITICAL, report.confirmed))
    if breakdown["high"] > 0:
        sections.append(_vuln_section("High Priority Issues", Severity.HIGH, report.confirmed))
    if breakdown["medium"] > 0:
        sections.append(_vuln_section("Medium Priority Issues", Severity.MEDIUM, report.confirmed))
    if breakdown["low"] > 0:
        sections.append(_vuln_section("Low Priority Issues", Severity.LOW, report.confirmed))

    # False positives section
    if report.false_positives:
        sections.append(_false_positives_section(report.false_positives))

    # Needs review section
    if report.needs_review:
        sections.append(_needs_review_section(report.needs_review))

    # Recommendations and signature
    sections.append(_recommendations(report))
    sections.append(_signature(report))

    return "\n\n".join(sections)


# ═════════════════════════════════════════════════════════════════
# REPORT SECTIONS
# ═════════════════════════════════════════════════════════════════


def _header(report: TriageReport) -> str:
    return f"""# SORK Security Triage Report

**Target:** `{report.target_path}`
**Scan Date:** {report.timestamp}"""


def _summary(report: TriageReport) -> str:
    return f"""## Vulnerability Summary

| Metric | Count |
|--------|-------|
| **Total Found** | {report.total_found} |
| **Confirmed Threats** | {report.confirmed_count} |
| **False Positives** | {report.false_positive_count} |
| **Needs Review** | {report.needs_review_count} |"""


def _severity_breakdown(report: TriageReport) -> str:
    breakdown = report.severity_breakdown
    return f"""## Severity Breakdown

| Severity | Count | Action |
|----------|-------|--------|
| 🔴 **CRITICAL** | {breakdown['critical']} | Fix immediately |
| 🟠 **HIGH** | {breakdown['high']} | Fix this sprint |
| 🟡 **MEDIUM** | {breakdown['medium']} | Fix next sprint |
| 🔵 **LOW** | {breakdown['low']} | Backlog |"""


def _vuln_section(
    title: str, severity: Severity, decisions: list[TriageDecision]
) -> str:
    """Render a section of vulnerabilities filtered by severity."""
    emoji = SEVERITY_EMOJI[severity]
    lines = [f"## {emoji} {title}\n"]

    filtered = [d for d in decisions if d.vulnerability.severity == severity]

    for decision in filtered:
        vuln = decision.vulnerability
        lines.append(f"### {vuln.id}: {vuln.cwe_id} — {vuln.cwe_name}\n")
        lines.append(f"- **File:** `{vuln.file}` (line {vuln.line})")
        lines.append(f"- **CVSS:** {vuln.cvss}")
        lines.append(f"- **Confidence:** {vuln.confidence}")
        lines.append(f"- **Scanner:** {vuln.scanner}")
        lines.append(f"- **Description:** {vuln.description}")
        lines.append(f"- **Code:**")
        lines.append(f"  ```python")
        lines.append(f"  {vuln.code_snippet}")
        lines.append(f"  ```")
        lines.append(f"- **Triage:** {decision.reasoning}")
        lines.append("")

    return "\n".join(lines)


def _false_positives_section(decisions: list[TriageDecision]) -> str:
    """Render the dismissed false positives section."""
    lines = ["## ✅ False Positives (Dismissed)\n"]
    lines.append("The following findings were analyzed and dismissed:\n")

    for decision in decisions:
        vuln = decision.vulnerability
        lines.append(
            f"- **{vuln.id}** `{vuln.file}:{vuln.line}` — "
            f"{vuln.cwe_id} ({vuln.cwe_name})"
        )
        lines.append(f"  - *Reason:* {decision.reasoning}")
        lines.append("")

    return "\n".join(lines)


def _needs_review_section(decisions: list[TriageDecision]) -> str:
    """Render the needs-review section."""
    lines = ["## 🔍 Needs Review\n"]
    lines.append("The following findings need manual verification:\n")

    for decision in decisions:
        vuln = decision.vulnerability
        lines.append(
            f"- **{vuln.id}** `{vuln.file}:{vuln.line}` — "
            f"{vuln.cwe_id} ({vuln.cwe_name})"
        )
        lines.append(f"  - *Note:* {decision.reasoning}")
        lines.append(f"  - *Code:* `{vuln.code_snippet[:80]}`")
        lines.append("")

    return "\n".join(lines)


def _recommendations(report: TriageReport) -> str:
    """Generate recommendations based on the triage results.

    Per triage.md, includes:
      1. Recommended remediation order
      2. Quick wins / easy fixes
      3. Warnings about risky dependencies
    """
    lines = ["## Recommendations\n"]

    if report.confirmed_count == 0 and report.needs_review_count == 0:
        lines.append("✅ **No confirmed vulnerabilities found.** The codebase appears secure.")
        lines.append("")
        if report.false_positive_count > 0:
            lines.append(
                f"ℹ️ {report.false_positive_count} findings were automatically dismissed "
                f"as false positives (mitigated in code)."
            )
        return "\n".join(lines)

    rec_num = 1

    # --- 1. Recommended remediation order (by severity) ---
    breakdown = report.severity_breakdown
    if breakdown["critical"] > 0:
        lines.append(
            f"{rec_num}. 🚨 **URGENT:** {breakdown['critical']} critical "
            f"vulnerability(ies) found — fix immediately before next deploy."
        )
        rec_num += 1

    if breakdown["high"] > 0:
        lines.append(
            f"{rec_num}. ⚠️ **HIGH priority:** {breakdown['high']} high-severity "
            f"issue(s) — schedule fixes for this sprint."
        )
        rec_num += 1

    if breakdown["medium"] > 0:
        lines.append(
            f"{rec_num}. 🟡 {breakdown['medium']} medium-severity issue(s) — "
            f"plan fixes for next sprint."
        )
        rec_num += 1

    if breakdown["low"] > 0:
        lines.append(
            f"{rec_num}. 🔵 {breakdown['low']} low-severity issue(s) — "
            f"add to backlog."
        )
        rec_num += 1

    if report.needs_review_count > 0:
        lines.append(
            f"{rec_num}. 🔍 {report.needs_review_count} finding(s) need manual "
            f"review — assign to a security engineer."
        )
        rec_num += 1

    # --- 2. Quick wins / easy fixes ---
    quick_win_cwes = {"CWE-798", "CWE-215"}  # Secrets + debug mode are easy to fix
    quick_wins = [
        d for d in report.confirmed
        if d.vulnerability.cwe_id in quick_win_cwes
    ]
    if quick_wins:
        cwe_names = set(d.vulnerability.cwe_name for d in quick_wins)
        lines.append(
            f"{rec_num}. 💡 **Quick wins:** {len(quick_wins)} issue(s) are "
            f"easy to fix ({', '.join(cwe_names)}). "
            f"These typically require replacing hardcoded values with environment "
            f"variables or disabling debug mode."
        )
        rec_num += 1

    # --- 3. Risky dependency warnings ---
    risky_cwes = {"CWE-502", "CWE-327"}  # Deserialization + weak crypto
    risky_deps = [
        d for d in report.confirmed
        if d.vulnerability.cwe_id in risky_cwes
    ]
    if risky_deps:
        cwe_names = set(d.vulnerability.cwe_name for d in risky_deps)
        lines.append(
            f"{rec_num}. ⚠️ **Risky dependencies:** {len(risky_deps)} issue(s) "
            f"involve dangerous library usage ({', '.join(cwe_names)}). "
            f"Consider replacing with safer alternatives."
        )

    return "\n".join(lines)


def _signature(report: TriageReport) -> str:
    """The SORK Triage signature footer."""
    breakdown = report.severity_breakdown
    return f"""---

✓ SORK Triage 🔒
Report generated by SORK on {report.timestamp}
Severity Breakdown: [{breakdown['critical']}] Critical, [{breakdown['high']}] High, [{breakdown['medium']}] Medium, [{breakdown['low']}] Low"""
