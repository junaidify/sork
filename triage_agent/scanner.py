"""
SORK Scanner — Finds security vulnerabilities in code.

Two scanners work together:
  1. BanditScanner: Runs the 'bandit' tool (Python SAST) to find code vulns
  2. SecretScanner: Uses regex to find hardcoded secrets (API keys, passwords)

Both return a list of Vulnerability objects that feed into the Triage engine.

How Bandit works:
  - Bandit is a command-line tool that reads Python files
  - It checks for known dangerous patterns (SQL injection, eval, pickle, etc.)
  - It outputs results as JSON
  - We parse that JSON into our Vulnerability model
"""

import json
import os
import subprocess
from pathlib import Path

from .constants import BANDIT_TO_CWE, CWE_DATABASE, SECRET_PATTERNS
from .models import Severity, Vulnerability


# ═════════════════════════════════════════════════════════════════
# HELPER: Convert Bandit severity string → our Severity enum
# ═════════════════════════════════════════════════════════════════


def _bandit_severity_to_enum(severity_str: str) -> Severity:
    """
    Bandit uses 'HIGH', 'MEDIUM', 'LOW' for severity.
    We map these to our Severity enum.
    """
    mapping = {
        "HIGH": Severity.HIGH,
        "MEDIUM": Severity.MEDIUM,
        "LOW": Severity.LOW,
    }
    return mapping.get(severity_str.upper(), Severity.MEDIUM)


def _get_cvss_for_cwe(cwe_id: str, bandit_severity: str) -> float:
    """
    Look up CVSS score from our CWE database.
    Falls back to a default based on Bandit's severity rating.
    """
    if cwe_id in CWE_DATABASE:
        return CWE_DATABASE[cwe_id]["cvss"]

    # Fallback scores if CWE not in our database
    defaults = {"HIGH": 7.5, "MEDIUM": 5.0, "LOW": 2.5}
    return defaults.get(bandit_severity.upper(), 5.0)


# ═════════════════════════════════════════════════════════════════
# SCANNER 1: BANDIT (Python SAST)
# ═════════════════════════════════════════════════════════════════


class BanditScanner:
    """
    Runs Bandit (a Python static analysis tool) on target files.

    Bandit checks Python code for common security issues like:
      - SQL injection (B608)
      - Use of eval/exec (B307)
      - Hardcoded passwords (B105, B106, B107)
      - Insecure deserialization with pickle (B301)
      - Weak cryptography (B303)
      - subprocess with shell=True (B602)

    Usage:
        scanner = BanditScanner()
        vulns = scanner.scan("path/to/code")
    """

    def scan(self, target_path: str) -> list[Vulnerability]:
        """
        Run bandit on the target path and return found vulnerabilities.

        Steps:
          1. Run 'bandit' as a subprocess with JSON output
          2. Parse the JSON results
          3. Convert each result into a Vulnerability object
        """
        target = Path(target_path)
        if not target.exists():
            raise FileNotFoundError(f"Target path not found: {target_path}")

        # Build the bandit command
        # -r = recursive, -f json = output as JSON, -q = quiet (less noise)
        cmd = ["bandit", "-r", "-f", "json", "-q", str(target)]

        try:
            # Run bandit — it returns exit code 1 if it finds issues (that's OK)
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=120,
            )

            # Bandit returns exit code 0 = no issues, 1 = issues found
            # Both are valid. Only error if something really broke.
            if result.returncode not in (0, 1):
                # Real error — bandit couldn't run
                return []

            if not result.stdout.strip():
                return []  # No output = no vulnerabilities found

            return self._parse_results(result.stdout, target_path)

        except FileNotFoundError:
            print("  ⚠ Bandit is not installed. Install with: pip install bandit")
            return []
        except subprocess.TimeoutExpired:
            print("  ⚠ Bandit scan timed out (120s limit)")
            return []
        except Exception as e:
            print(f"  ⚠ Bandit scan failed: {e}")
            return []

    def _parse_results(
        self, json_output: str, target_path: str
    ) -> list[Vulnerability]:
        """
        Parse Bandit's JSON output into Vulnerability objects.

        Bandit JSON structure:
        {
          "results": [
            {
              "test_id": "B608",
              "test_name": "hardcoded_sql_expressions",
              "filename": "app.py",
              "line_number": 48,
              "issue_severity": "MEDIUM",
              "issue_confidence": "LOW",
              "issue_text": "Possible SQL injection...",
              "code": "48 cursor.execute(f\"SELECT...\")\n",
              ...
            }
          ]
        }
        """
        try:
            data = json.loads(json_output)
        except json.JSONDecodeError:
            return []

        vulnerabilities = []
        results = data.get("results", [])

        for i, result in enumerate(results):
            test_id = result.get("test_id", "")
            bandit_severity = result.get("issue_severity", "MEDIUM")

            # Map Bandit test ID → CWE ID (e.g. B608 → CWE-89)
            cwe_id = BANDIT_TO_CWE.get(test_id, "CWE-Unknown")
            cwe_info = CWE_DATABASE.get(cwe_id, {})

            # Determine severity — use CWE database if available, else Bandit's
            if cwe_id in CWE_DATABASE:
                severity = Severity(cwe_info["severity"])
            else:
                severity = _bandit_severity_to_enum(bandit_severity)

            # Make the file path relative to target for cleaner output
            raw_filename = result.get("filename", "unknown")
            try:
                file_path = os.path.relpath(raw_filename, target_path)
            except ValueError:
                file_path = raw_filename

            # Extract just the code line (bandit includes line numbers in code)
            code = result.get("code", "").strip()
            # Remove leading line number if present (e.g. "48 cursor.execute(...)")
            lines = code.split("\n")
            code_snippet = lines[0].strip() if lines else code

            vuln = Vulnerability(
                id=f"BANDIT-{i + 1:03d}",
                file=file_path,
                line=result.get("line_number", 0),
                cwe_id=cwe_id,
                cwe_name=cwe_info.get("name", result.get("test_name", "Unknown")),
                severity=severity,
                cvss=_get_cvss_for_cwe(cwe_id, bandit_severity),
                confidence=result.get("issue_confidence", "MEDIUM"),
                description=result.get("issue_text", "No description"),
                code_snippet=code_snippet,
                scanner="bandit",
                test_id=test_id,
            )
            vulnerabilities.append(vuln)

        return vulnerabilities


# ═════════════════════════════════════════════════════════════════
# SCANNER 2: SECRET DETECTION (Regex-based)
# ═════════════════════════════════════════════════════════════════


class SecretScanner:
    """
    Scans files for hardcoded secrets using regex patterns.

    Looks for:
      - AWS access keys (starts with AKIA)
      - API keys, tokens, passwords in assignments
      - Private keys (-----BEGIN PRIVATE KEY-----)
      - Platform-specific tokens (GitHub, Slack, Stripe)

    Usage:
        scanner = SecretScanner()
        vulns = scanner.scan("path/to/code")
    """

    # File extensions to scan (skip images, binaries, etc.)
    SCANNABLE_EXTENSIONS = {
        ".py", ".js", ".ts", ".java", ".go", ".rb", ".php",
        ".yml", ".yaml", ".json", ".toml", ".cfg", ".ini",
        ".env", ".sh", ".bash", ".txt", ".xml", ".html",
    }

    # Files/dirs to skip
    SKIP_DIRS = {".git", ".venv", "venv", "node_modules", "__pycache__", ".tox"}

    def scan(self, target_path: str) -> list[Vulnerability]:
        """Scan all files in target_path for hardcoded secrets."""
        target = Path(target_path)
        if not target.exists():
            raise FileNotFoundError(f"Target path not found: {target_path}")

        vulnerabilities = []
        vuln_counter = 0

        # Get all files to scan
        if target.is_file():
            files = [target]
        else:
            files = self._get_scannable_files(target)

        for file_path in files:
            file_vulns = self._scan_file(file_path, target_path, vuln_counter)
            vuln_counter += len(file_vulns)
            vulnerabilities.extend(file_vulns)

        return vulnerabilities

    def _get_scannable_files(self, directory: Path) -> list[Path]:
        """Recursively find all scannable files, skipping binary/git dirs."""
        files = []
        for item in directory.rglob("*"):
            # Skip directories we don't care about
            if any(skip in item.parts for skip in self.SKIP_DIRS):
                continue
            # Only scan text files with known extensions
            if item.is_file() and item.suffix.lower() in self.SCANNABLE_EXTENSIONS:
                files.append(item)
        return sorted(files)

    def _scan_file(
        self, file_path: Path, target_path: str, counter_start: int
    ) -> list[Vulnerability]:
        """Scan a single file for secret patterns."""
        try:
            content = file_path.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            return []

        vulnerabilities = []
        lines = content.split("\n")

        for line_num, line in enumerate(lines, start=1):
            # Skip comments that describe patterns (like in our constants.py)
            stripped = line.strip()
            if stripped.startswith("#") or stripped.startswith("//"):
                continue
            # Skip lines that are clearly examples/documentation
            if "example" in stripped.lower() or "sample" in stripped.lower():
                continue

            for pattern_info in SECRET_PATTERNS:
                if pattern_info["pattern"].search(line):
                    # Check if it's actually an os.getenv() call (safe)
                    if "os.getenv(" in line or "os.environ" in line:
                        continue

                    counter_start += 1
                    try:
                        rel_path = os.path.relpath(file_path, target_path)
                    except ValueError:
                        rel_path = str(file_path)

                    vuln = Vulnerability(
                        id=f"SECRET-{counter_start:03d}",
                        file=rel_path,
                        line=line_num,
                        cwe_id="CWE-798",
                        cwe_name="Hard-Coded Credentials",
                        severity=Severity.HIGH,
                        cvss=7.8,
                        confidence="HIGH",
                        description=f"Possible {pattern_info['name']} found in source code.",
                        code_snippet=stripped[:120],  # Truncate long lines
                        scanner="secret",
                    )
                    vulnerabilities.append(vuln)
                    break  # One match per line is enough

        return vulnerabilities
