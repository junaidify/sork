"""
SORK Constants — CWE database and severity mappings.

This file contains the "knowledge base" for the Triage agent:
  - CWE_DATABASE: Common vulnerability types with default severities
  - CVSS_RANGES: How CVSS scores map to severity levels
  - SECRET_PATTERNS: Regex patterns for detecting hardcoded secrets

CWE = Common Weakness Enumeration (industry standard ID system for vuln types)
CVSS = Common Vulnerability Scoring System (0-10 severity score)
"""

import re

# ═════════════════════════════════════════════════════════════════
# CWE DATABASE
# Maps CWE IDs to human-readable names and default severity.
# Source: https://cwe.mitre.org/
# ═════════════════════════════════════════════════════════════════

CWE_DATABASE: dict[str, dict] = {
    "CWE-78": {
        "name": "OS Command Injection",
        "severity": "critical",
        "cvss": 9.8,
        "description": "User input used in shell commands without sanitization.",
    },
    "CWE-79": {
        "name": "Cross-Site Scripting (XSS)",
        "severity": "high",
        "cvss": 7.5,
        "description": "User input rendered in HTML without escaping.",
    },
    "CWE-89": {
        "name": "SQL Injection",
        "severity": "high",
        "cvss": 8.6,
        "description": "User input used in SQL queries without parameterization.",
    },
    "CWE-209": {
        "name": "Information Disclosure via Error Messages",
        "severity": "medium",
        "cvss": 5.3,
        "description": "Detailed error messages expose system internals.",
    },
    "CWE-215": {
        "name": "Insertion of Sensitive Information Into Debugging Code",
        "severity": "medium",
        "cvss": 5.3,
        "description": "Debug mode exposes sensitive information.",
    },
    "CWE-259": {
        "name": "Use of Hard-Coded Password",
        "severity": "high",
        "cvss": 7.8,
        "description": "Password is hardcoded in source code.",
    },
    "CWE-295": {
        "name": "Improper Certificate Validation",
        "severity": "high",
        "cvss": 7.4,
        "description": "SSL/TLS certificate validation is disabled.",
    },
    "CWE-306": {
        "name": "Missing Authentication for Critical Function",
        "severity": "critical",
        "cvss": 9.1,
        "description": "Critical function accessible without authentication.",
    },
    "CWE-307": {
        "name": "Improper Restriction of Excessive Authentication Attempts",
        "severity": "high",
        "cvss": 7.5,
        "description": "No rate limiting on authentication endpoints.",
    },
    "CWE-327": {
        "name": "Use of Broken Cryptographic Algorithm",
        "severity": "high",
        "cvss": 7.5,
        "description": "Weak or broken cryptographic algorithm used.",
    },
    "CWE-502": {
        "name": "Deserialization of Untrusted Data",
        "severity": "critical",
        "cvss": 9.8,
        "description": "Untrusted data deserialized, enabling code execution.",
    },
    "CWE-798": {
        "name": "Hard-Coded Credentials",
        "severity": "high",
        "cvss": 7.8,
        "description": "Credentials (API keys, passwords, tokens) hardcoded in source.",
    },
}


# ═════════════════════════════════════════════════════════════════
# CVSS → SEVERITY MAPPING
# Matches the table in agents/triage.md
# ═════════════════════════════════════════════════════════════════

CVSS_RANGES = [
    # (min_score, max_score, severity_label)
    (9.0, 10.0, "critical"),
    (7.0, 8.9, "high"),
    (4.0, 6.9, "medium"),
    (0.1, 3.9, "low"),
]


# ═════════════════════════════════════════════════════════════════
# BANDIT TEST ID → CWE MAPPING
#
# Bandit uses its own test IDs (e.g. B608). This maps them to
# standard CWE IDs so our reports use industry-standard naming.
# ═════════════════════════════════════════════════════════════════

BANDIT_TO_CWE: dict[str, str] = {
    # SQL Injection
    "B608": "CWE-89",   # hardcoded_sql_expressions
    "B610": "CWE-89",   # django_extra_used
    "B611": "CWE-89",   # django_rawsql_used

    # Command Injection
    "B602": "CWE-78",   # subprocess_popen_with_shell_equals_true
    "B603": "CWE-78",   # subprocess_without_shell_equals_true
    "B604": "CWE-78",   # any_other_function_with_shell_equals_true
    "B605": "CWE-78",   # start_process_with_a_shell
    "B607": "CWE-78",   # start_process_with_partial_path

    # Hardcoded secrets
    "B105": "CWE-798",  # hardcoded_password_string
    "B106": "CWE-798",  # hardcoded_password_funcarg
    "B107": "CWE-798",  # hardcoded_password_default

    # Insecure deserialization
    "B301": "CWE-502",  # pickle
    "B302": "CWE-502",  # marshal
    "B303": "CWE-327",  # insecure hash (MD5, SHA1)

    # Dangerous functions
    "B307": "CWE-78",   # eval
    "B308": "CWE-79",   # mark_safe (Django XSS)

    # Crypto
    "B413": "CWE-327",  # pycrypto
    "B504": "CWE-295",  # ssl_with_no_version

    # Debug mode
    "B201": "CWE-215",  # flask_debug_true

    # Try/except pass
    "B110": "CWE-209",  # try_except_pass (can hide errors)
}


# ═════════════════════════════════════════════════════════════════
# SECRET PATTERNS
#
# Regex patterns for detecting hardcoded secrets in source code.
# Each pattern has a name and a compiled regex.
# ═════════════════════════════════════════════════════════════════

SECRET_PATTERNS: list[dict] = [
    {
        "name": "AWS Access Key",
        "pattern": re.compile(r'AKIA[0-9A-Z]{12,}'),
    },
    {
        "name": "Generic API Key",
        "pattern": re.compile(
            r'''(?:api[_-]?key|apikey)\s*[=:]\s*['"][A-Za-z0-9\-_]{16,}['"]''',
            re.IGNORECASE,
        ),
    },
    {
        "name": "Generic Secret/Token",
        "pattern": re.compile(
            r'''(?:secret|token|password|passwd|pwd)\s*[=:]\s*['"][A-Za-z0-9\-_!@#$%^&*]{8,}['"]''',
            re.IGNORECASE,
        ),
    },
    {
        "name": "Private Key",
        "pattern": re.compile(r'-----BEGIN (?:RSA |EC )?PRIVATE KEY-----'),
    },
    {
        "name": "GitHub Token",
        "pattern": re.compile(r'gh[ps]_[A-Za-z0-9_]{36,}'),
    },
    {
        "name": "Slack Token",
        "pattern": re.compile(r'xox[bporas]-[A-Za-z0-9\-]{10,}'),
    },
    {
        "name": "Stripe API Key",
        "pattern": re.compile(r'sk_live_[A-Za-z0-9]{20,}'),
    },
    {
        "name": "JWT Token",
        "pattern": re.compile(r'eyJ[A-Za-z0-9\-_]+\.eyJ[A-Za-z0-9\-_]+\.[A-Za-z0-9\-_]+'),
    },
    {
        "name": "Bearer Token in Code",
        "pattern": re.compile(
            r'''['"]Bearer\s+[A-Za-z0-9\-_\.]{20,}['"]''',
        ),
    },
]


# ═════════════════════════════════════════════════════════════════
# SAFE PATTERNS (used by triage to detect false positives)
#
# If code matches these patterns, the vulnerability may be
# mitigated — the triage engine checks these before confirming.
# ═════════════════════════════════════════════════════════════════

SAFE_PATTERNS: dict[str, list[str]] = {
    # SQL: Parameterized queries are safe (must have param markers)
    "CWE-89": [
        "= ?",          # SQLite parameterized query marker
        "= %s",         # psycopg2/MySQL parameterized query marker
        ", (",          # Tuple argument = parameterized
    ],

    # XSS: Template variables with auto-escaping are safe
    "CWE-79": [
        "{{ ",          # Jinja2 auto-escaping
        "render_template(",  # Flask's safe rendering
    ],

    # Hardcoded secrets: Environment variables are safe
    "CWE-798": [
        "os.getenv(",
        "os.environ[",
        "os.environ.get(",
    ],

    # Deserialization: JSON is safe (vs pickle)
    "CWE-502": [
        "json.loads(",
        "json.load(",
    ],
}
