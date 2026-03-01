"""
SORK CLI — Command-line interface for the Triage agent.

This is the entry point you run from the terminal:
    sork-triage scan test-vulns/

It wires together the full pipeline:
    scan → triage → report

Built with Click — a Python library for building CLI tools.
Click is simpler than argparse: you just add decorators to functions.

Key Click concepts:
  - @click.group(): Creates a command group (like 'git' has 'git add', 'git commit')
  - @click.command(): Creates a single command
  - @click.argument(): A required positional argument
  - @click.option(): An optional flag (--output, --verbose, etc.)
"""

import sys
from pathlib import Path

import click

from . import __version__
from .report import generate_report
from .scanner import BanditScanner, SecretScanner
from .triage import run_triage


# ═════════════════════════════════════════════════════════════════
# CLI GROUP — The top-level 'sork-triage' command
# ═════════════════════════════════════════════════════════════════


@click.group()
@click.version_option(version=__version__, prog_name="sork-triage")
def main():
    """
    🔒 SORK Triage — Security vulnerability scanner and triage agent.

    Scans Python code for security vulnerabilities, classifies them
    by severity, and generates a prioritized triage report.
    """
    pass


# ═════════════════════════════════════════════════════════════════
# SCAN COMMAND — The main action
# ═════════════════════════════════════════════════════════════════


@main.command()
@click.argument("target", type=click.Path(exists=True))
@click.option(
    "--output", "-o",
    type=click.Path(),
    default=None,
    help="Save report to a file (default: print to terminal).",
)
@click.option(
    "--format", "-f",
    "output_format",  # Avoid shadowing Python's built-in 'format'
    type=click.Choice(["markdown", "json"]),
    default="markdown",
    help="Output format (default: markdown).",
)
@click.option(
    "--verbose", "-v",
    is_flag=True,
    default=False,
    help="Show detailed scan progress.",
)
def scan(target: str, output: str | None, output_format: str, verbose: bool):
    """
    Scan TARGET for security vulnerabilities and generate a triage report.

    TARGET is a file or directory to scan.

    Examples:

        sork-triage scan test-vulns/

        sork-triage scan test-vulns/ --output report.md

        sork-triage scan app.py --verbose
    """
    target_path = str(Path(target).resolve())

    # ─── Header ─────────────────────────────────────────────
    click.echo()
    click.echo("=" * 60)
    click.echo("  🔒 SORK Triage — Security Vulnerability Scanner")
    click.echo("=" * 60)
    click.echo(f"  Target: {target}")
    click.echo()

    # ─── Step 1: Scan ──────────────────────────────────────
    click.echo("📡 Step 1/3: Scanning for vulnerabilities...")

    all_vulnerabilities = []

    # Run Bandit scanner
    if verbose:
        click.echo("  → Running Bandit (Python SAST)...")

    bandit_scanner = BanditScanner()
    bandit_vulns = bandit_scanner.scan(target_path)
    all_vulnerabilities.extend(bandit_vulns)

    if verbose:
        click.echo(f"  ✓ Bandit found {len(bandit_vulns)} issue(s)")

    # Run Secret scanner
    if verbose:
        click.echo("  → Running Secret scanner...")

    secret_scanner = SecretScanner()
    secret_vulns = secret_scanner.scan(target_path)
    all_vulnerabilities.extend(secret_vulns)

    if verbose:
        click.echo(f"  ✓ Secret scanner found {len(secret_vulns)} issue(s)")

    click.echo(f"  Total: {len(all_vulnerabilities)} finding(s) from all scanners")
    click.echo()

    # ─── Step 2: Triage ────────────────────────────────────
    click.echo("🧠 Step 2/3: Running triage analysis...")

    report = run_triage(all_vulnerabilities, target_path)

    if verbose:
        click.echo(f"  ✓ Confirmed: {report.confirmed_count}")
        click.echo(f"  ✓ False positives: {report.false_positive_count}")
        click.echo(f"  ✓ Needs review: {report.needs_review_count}")

    click.echo("  Triage complete.")
    click.echo()

    # ─── Step 3: Generate Report ───────────────────────────
    click.echo("📝 Step 3/3: Generating report...")

    report_content = generate_report(report)

    if output:
        # Save to file
        output_path = Path(output)
        output_path.write_text(report_content, encoding="utf-8")
        click.echo(f"  ✓ Report saved to: {output}")
    else:
        # Print to terminal
        click.echo()
        click.echo("-" * 60)
        click.echo(report_content)

    # ─── Summary ───────────────────────────────────────────
    click.echo()
    click.echo("=" * 60)
    breakdown = report.severity_breakdown
    click.echo(
        f"  Done! [{breakdown['critical']}] Critical, "
        f"[{breakdown['high']}] High, "
        f"[{breakdown['medium']}] Medium, "
        f"[{breakdown['low']}] Low"
    )
    click.echo("  ✓ SORK Triage 🔒")
    click.echo("=" * 60)
    click.echo()

    # Exit with error code if critical/high issues found
    if breakdown["critical"] > 0 or breakdown["high"] > 0:
        sys.exit(1)


# ═════════════════════════════════════════════════════════════════
# ALLOW RUNNING AS: python -m sork.cli
# ═════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    main()
