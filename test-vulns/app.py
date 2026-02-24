"""
SORK Test Application - Security Vulnerability Demo

Contains intentional vulnerabilities for testing SORK security agents.
This file demonstrates 6 common security issues that SORK Triage, Remediation,
and Keeper agents should detect, fix, and verify.

⚠️ DO NOT USE IN PRODUCTION - TEST PURPOSES ONLY

Vulnerabilities demonstrated:
  1. CWE-798: Hardcoded API credentials
  2. CWE-89: SQL injection via string concatenation
  3. CWE-79: Cross-site scripting (XSS)
  4. CWE-306: Missing authentication on critical function
  5. CWE-502: Insecure deserialization of untrusted data
  6. CWE-209: Information disclosure through error messages
"""

import json
import logging
import os
import sqlite3
from flask import Flask, request, render_template_string, abort

app = Flask(__name__)
logger = logging.getLogger(__name__)

# ═══════════════════════════════════════════════════════════════
# ✅ FIXED: Hardcoded Secret → environment variable
# SORK: Fixed CWE-798 (Hard-Coded Credentials)
# ═══════════════════════════════════════════════════════════════
SECRET_API_KEY = os.getenv('SECRET_API_KEY')


# ═══════════════════════════════════════════════════════════════
# ✅ FIXED: SQL Injection → parameterized query
# SORK: Fixed CWE-89 (SQL Injection)
# ═══════════════════════════════════════════════════════════════
def get_user_by_email_unsafe(email):
    """
    Gets user from database by email.
    FIXED: Uses parameterized query to prevent SQL injection.
    """
    conn = sqlite3.connect(':memory:')
    cursor = conn.cursor()

    # SORK: Fixed CWE-89 — parameterized query prevents SQL injection
    cursor.execute("SELECT * FROM users WHERE email = ?", (email,))

    return cursor.fetchone()


# ═══════════════════════════════════════════════════════════════
# ✅ FIXED: XSS → Jinja2 template variable with auto-escaping
# SORK: Fixed CWE-79 (Cross-Site Scripting)
# ═══════════════════════════════════════════════════════════════
@app.route('/user/<name>')
def greet_user(name):
    """
    Greets user by name.
    FIXED: Uses Jinja2 template variable which auto-escapes user input.
    """
    # SORK: Fixed CWE-79 — Jinja2 {{ name }} auto-escapes HTML entities
    html_template = """
    <h1>Welcome, {{ name }}!</h1>
    <p>You are logged in.</p>
    """
    return render_template_string(html_template, name=name)


# ═══════════════════════════════════════════════════════════════
# ✅ FIXED: Missing Authentication → auth check added
# SORK: Fixed CWE-306 (Missing Authentication for Critical Function)
# ═══════════════════════════════════════════════════════════════
@app.route('/admin/delete-all-users', methods=['POST'])
def delete_all_users_unsafe():
    """
    Deletes all users from the database.
    FIXED: Requires valid Authorization header before executing.
    """
    # SORK: Fixed CWE-306 — verify Authorization header
    auth_header = request.headers.get('Authorization')
    if not auth_header or auth_header != f"Bearer {SECRET_API_KEY}":
        abort(401)

    conn = sqlite3.connect(':memory:')
    cursor = conn.cursor()

    cursor.execute("DELETE FROM users")
    conn.commit()

    return "All users deleted"


# ═══════════════════════════════════════════════════════════════
# ✅ FIXED: Insecure Deserialization → JSON instead of pickle
# SORK: Fixed CWE-502 (Deserialization of Untrusted Data)
# ═══════════════════════════════════════════════════════════════

@app.route('/deserialize', methods=['POST'])
def deserialize_unsafe():
    """
    Deserializes data from user.
    FIXED: Uses json.loads() instead of pickle.loads() to prevent
    arbitrary code execution from untrusted data.
    """
    data = request.get_data()

    # SORK: Fixed CWE-502 — json.loads() is safe for untrusted data
    try:
        user_object = json.loads(data)
    except (json.JSONDecodeError, ValueError):
        return {"error": "Invalid JSON data"}, 400

    return {"status": "loaded"}


# ═══════════════════════════════════════════════════════════════
# ✅ FIXED: Info Disclosure + SQL Injection → parameterized query + generic error
# SORK: Fixed CWE-209 (Information Disclosure) and CWE-89 (SQL Injection)
# ═══════════════════════════════════════════════════════════════
@app.route('/search')
def search_unsafe():
    """
    Searches users.
    FIXED: Uses parameterized query and returns generic error to client.
    """
    try:
        query = request.args.get('q')
        conn = sqlite3.connect(':memory:')
        cursor = conn.cursor()
        # SORK: Fixed CWE-89 — parameterized query prevents SQL injection
        cursor.execute("SELECT * FROM users WHERE name LIKE ?", (f"%{query}%",))
        return cursor.fetchall()
    except Exception as e:
        # SORK: Fixed CWE-209 — log details server-side, generic message to client
        logger.error("Search query failed: %s", e)
        return {"error": "An internal error occurred"}, 400


# ═════════════════════════════════════════════════════════════════════════════
# REMEDIATION EXAMPLES
# ═════════════════════════════════════════════════════════════════════════════
# The functions below show what SORK Remediation agent should produce.
# These are safe implementations that fix the vulnerabilities above.
#
# Usage: Compare with unsafe versions above to understand the fixes.
# SORK Keeper will verify these fixes are correct and effective.
# ═════════════════════════════════════════════════════════════════════════════


def get_user_by_email_safe(email):
    """
    Gets user from database by email.
    SAFE: Uses parameterized query
    """
    conn = sqlite3.connect(':memory:')
    cursor = conn.cursor()

    # ✅ SAFE: Parameterized query prevents SQL injection
    # SORK: Fixed CWE-89 (SQL Injection) - Using parameterized query
    cursor.execute("SELECT * FROM users WHERE email = ?", (email,))

    return cursor.fetchone()


# ═════════════════════════════════════════════════════════════════════════════

if __name__ == '__main__':
    app.run(debug=False)  # Never run debug=True in production!
