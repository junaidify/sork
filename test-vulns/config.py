"""
SORK Test Configuration

SORK: Fixed CWE-798 — All hardcoded secrets replaced with os.getenv() calls.
Secrets must be provided via environment variables or a .env file.
"""

import os

# ═══════════════════════════════════════════════════════════════
# ✅ FIXED: API Keys — loaded from environment variables
# SORK: Fixed CWE-798 (Hard-Coded Credentials)
# ═══════════════════════════════════════════════════════════════

# API Keys
STRIPE_API_KEY = os.getenv('STRIPE_API_KEY')  # SORK: Fixed CWE-798
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')  # SORK: Fixed CWE-798
GITHUB_TOKEN = os.getenv('GITHUB_TOKEN')  # SORK: Fixed CWE-798
SLACK_BOT_TOKEN = os.getenv('SLACK_BOT_TOKEN')  # SORK: Fixed CWE-798

# ═══════════════════════════════════════════════════════════════
# ✅ FIXED: Database Credentials — loaded from environment variables
# SORK: Fixed CWE-798 (Hard-Coded Credentials)
# ═══════════════════════════════════════════════════════════════

DATABASE_URL = os.getenv('DATABASE_URL')  # SORK: Fixed CWE-798
MYSQL_PASSWORD = os.getenv('MYSQL_PASSWORD')  # SORK: Fixed CWE-798
MONGODB_URI = os.getenv('MONGODB_URI')  # SORK: Fixed CWE-798

# ═══════════════════════════════════════════════════════════════
# ✅ FIXED: Cloud Credentials — loaded from environment variables
# SORK: Fixed CWE-798 (Hard-Coded Credentials)
# ═══════════════════════════════════════════════════════════════

# AWS
AWS_ACCESS_KEY = os.getenv('AWS_ACCESS_KEY')  # SORK: Fixed CWE-798
AWS_SECRET_KEY = os.getenv('AWS_SECRET_KEY')  # SORK: Fixed CWE-798
AWS_ACCOUNT_ID = os.getenv('AWS_ACCOUNT_ID')  # SORK: Fixed CWE-798

# Azure
AZURE_STORAGE_ACCOUNT = os.getenv('AZURE_STORAGE_ACCOUNT')  # SORK: Fixed CWE-798
AZURE_STORAGE_KEY = os.getenv('AZURE_STORAGE_KEY')  # SORK: Fixed CWE-798

# Google Cloud
GCP_PROJECT_ID = os.getenv('GCP_PROJECT_ID')  # SORK: Fixed CWE-798
GCP_PRIVATE_KEY = os.getenv('GCP_PRIVATE_KEY')  # SORK: Fixed CWE-798

# ═══════════════════════════════════════════════════════════════
# ✅ FIXED: OAuth/JWT Secrets — loaded from environment variables
# SORK: Fixed CWE-798 (Hard-Coded Credentials)
# ═══════════════════════════════════════════════════════════════

JWT_SECRET = os.getenv('JWT_SECRET')  # SORK: Fixed CWE-798
OAuth2_CLIENT_SECRET = os.getenv('OAuth2_CLIENT_SECRET')  # SORK: Fixed CWE-798

# ═══════════════════════════════════════════════════════════════
# ✅ FIXED: Private Keys — loaded from environment variables
# SORK: Fixed CWE-798 (Hard-Coded Credentials)
# ═══════════════════════════════════════════════════════════════

PRIVATE_KEY = os.getenv('PRIVATE_KEY')  # SORK: Fixed CWE-798

# ═══════════════════════════════════════════════════════════════
# ✅ FIXED: Bearer Tokens — loaded from environment variables
# SORK: Fixed CWE-798 (Hard-Coded Credentials)
# ═══════════════════════════════════════════════════════════════

BEARER_TOKEN = os.getenv('BEARER_TOKEN')  # SORK: Fixed CWE-798

# ═══════════════════════════════════════════════════════════════
# ✅ FIXED: Email/Webhook Credentials — loaded from environment variables
# SORK: Fixed CWE-798 (Hard-Coded Credentials)
# ═══════════════════════════════════════════════════════════════

SENDGRID_API_KEY = os.getenv('SENDGRID_API_KEY')  # SORK: Fixed CWE-798
WEBHOOK_SECRET = os.getenv('WEBHOOK_SECRET')  # SORK: Fixed CWE-798

# ═════════════════════════════════════════════════════════════════════════════
# ENVIRONMENT SETUP INSTRUCTIONS
# ═════════════════════════════════════════════════════════════════════════════

"""
To run this securely, set environment variables:

$ export STRIPE_API_KEY="sk_live_..."
$ export OPENAI_API_KEY="sk-proj-..."
$ export DATABASE_URL="postgresql://..."
...

Or use a .env file with python-dotenv:

from dotenv import load_dotenv
load_dotenv()

# Now os.getenv() will load from .env file
"""
