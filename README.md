# 🔒 SORK — Security Orchestration, Remediation & Keeping

> **Automate your entire vulnerability lifecycle** — from detection through triage, remediation, and verification — on the GitLab Duo Agent Platform.
>
> **Tagline:** *SORK watches your pipelines so you don't have to. It triages, fixes, and verifies — all before your morning coffee.* ☕

---

## 📖 Table of Contents

1. [What is SORK?](#what-is-sork)
2. [Quick Start (5 Minutes)](#quick-start-5-minutes)
3. [Complete Installation Guide](#complete-installation-guide)
4. [How It Works](#how-it-works)
5. [API Reference & Curl Examples](#api-reference--curl-examples)
6. [Configuration](#configuration)
7. [Usage Examples](#usage-examples)
8. [Troubleshooting](#troubleshooting)
9. [Development & Customization](#development--customization)

---

## What is SORK?

SORK is a **three-agent AI security automation system** built on the GitLab Duo Agent Platform. When your CI/CD pipeline finds vulnerabilities, SORK automatically:

1. **🔒 Triages** (S in SORK) — Analyzes findings, dismisses false positives, prioritizes real threats
2. **🔧 Remediates** (O+R in SORK) — Generates targeted code fixes and creates merge requests
3. **✔️ Keeps** (K in SORK) — Verifies fixes work and maintains the audit trail

### The Problem SORK Solves

Security teams face the **"AI Paradox"**: AI tools find more vulnerabilities than humans can manually fix. SORK closes this loop by automating the entire response:

| Without SORK | With SORK |
|---|---|
| Security scan finds 15 vulns | ✓ SORK triages & priorities |
| Manual review (hours) | ✓ SORK generates fixes (minutes) |
| Developer creates PR | ✓ SORK creates + links MR |
| Manual verification | ✓ SORK verifies & approves |
| **Result: Days to fix** | **Result: Hours to fix** |

---

## Quick Start (5 Minutes)

### Prerequisites

```bash
# Check you have these
git --version                 # Git 2.0+
gitlab --version              # GitLab CLI (optional but recommended)
python3 --version            # Python 3.11+
```

### Step 1: Clone the Repository

```bash
git clone https://gitlab.com/[your-namespace]/sork.git
cd sork
git status
```

**Expected output:**
```
On branch main
Your branch is up to date with 'origin/main'.

nothing to commit, working tree clean
```

### Step 2: Push to Your GitLab Project

```bash
# If cloning from template, set your remote
git remote set-url origin https://gitlab.com/[your-namespace]/sork.git
git push -u origin main

# Verify
git remote -v
# origin  https://gitlab.com/[your-namespace]/sork.git (fetch)
# origin  https://gitlab.com/[your-namespace]/sork.git (push)
```

### Step 3: Enable SORK Flows in GitLab

SORK v2.0 uses GitLab Duo Custom Flows. The flow definitions in `.gitlab/duo/flows/` are auto-detected when pushed to the default branch.

1. **Enable GitLab Duo Agent Platform** in your group settings:
   - Go to **Settings** → **General** → **Permissions and group features**
   - Enable **GitLab Duo Agent Platform**

2. **Push to default branch** — GitLab auto-discovers the flows:
   ```bash
   git push -u origin main
   ```

3. **Verify flows appear** in AI Catalog:
   - Go to your project → **AI Catalog** → **Custom Flows**
   - You should see: `sork-triage`, `sork-remediation`, `sork-keeper`

4. **Enable each flow** — GitLab auto-creates service accounts with Developer role

### Step 4: Trigger a Test Scan

```bash
# Push to trigger the CI/CD pipeline
git push origin main

# The pipeline will automatically:
# 1. Run SAST scan (now includes test-vulns/)
# 2. Run Secret Detection
# 3. Run Dependency Scanning
# Vulnerabilities appear in Security Dashboard
```

### Step 5: Activate SORK Agents

```bash
# 1. Triage: Create an issue and mention the triage agent
#    Comment on any issue: @sork-triage
#    → Triage report created as a new issue

# 2. Remediation: On the triage issue, mention the remediation agent
#    Comment: @sork-remediation
#    → Fix MR created with linked vulnerabilities

# 3. Keeper: On the remediation MR, mention the keeper agent
#    Comment: @sork-keeper
#    → Verification report posted as MR note
```

**Watch the pipeline:**
- Go to: `https://gitlab.com/[your-namespace]/sork/-/pipelines`
- Click the latest pipeline
- See SAST, Secret Detection, Dependency Scanning results
- Mention `@sork-triage` on an issue to start the workflow

### Step 6: Done!

SORK is now active. Use `@sork-triage`, `@sork-remediation`, and `@sork-keeper` mentions to trigger agents.

---

## Complete Installation Guide

### Full System Requirements

| Component | Version | Purpose |
|-----------|---------|---------|
| **GitLab** | 15.0+ | Host platform |
| **GitLab Duo** | Enabled | AI agent platform |
| **Git** | 2.0+ | Version control |
| **Python** | 3.11+ | Test vulnerabilities |
| **curl** | Any | API testing (optional) |
| **gh CLI** | 2.0+ | GitLab API (optional but recommended) |

### Install Prerequisites

#### macOS

```bash
# Install Homebrew if needed
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install Git
brew install git

# Install GitLab CLI (recommended)
brew install gitlab-cli

# Install Python 3.11+
brew install python@3.11

# Install curl (usually pre-installed)
brew install curl

# Verify installations
git --version
gitlab --version
python3 --version
curl --version
```

#### Linux (Ubuntu/Debian)

```bash
# Update package manager
sudo apt-get update

# Install Git
sudo apt-get install -y git

# Install GitLab CLI
curl https://gitlab.com/cli/cli/-/raw/main/scripts/install_linux.sh | bash

# Install Python 3.11+
sudo apt-get install -y python3.11 python3-pip

# Install curl
sudo apt-get install -y curl

# Verify
git --version
gitlab --version
python3 --version
curl --version
```

#### Windows (PowerShell)

```powershell
# Using Chocolatey
choco install git
choco install gitlab-cli
choco install python
choco install curl

# Or using Windows Package Manager
winget install Git.Git
winget install GitLabCLI
winget install Python.Python.3.11
winget install curl

# Verify
git --version
gitlab --version
python --version
curl --version
```

### Clone & Setup SORK

```bash
# Clone the repository
git clone https://gitlab.com/[your-namespace]/sork.git
cd sork

# Verify structure
ls -la
# Expected files:
# .gitlab-ci.yml    ← CI/CD configuration
# README.md         ← This file
# LICENSE           ← MIT License
# AGENTS.md         ← Security conventions
# CHANGELOG.md      ← Version history
# agents/           ← AI agent prompts
# config/           ← Configuration files
# test-vulns/       ← Test vulnerabilities

# Verify git setup
git status
git log --oneline -5
```

### Configure Environment Variables

```bash
# Create .env file for development (DON'T commit this!)
cat > .env << 'EOF'
# GitLab API Token
GITLAB_PRIVATE_TOKEN=glpat-your-token-here

# Project ID
GITLAB_PROJECT_ID=123456

# Environment for agents
SORK_ENVIRONMENT=development
SORK_LOG_LEVEL=info

# Security settings
REQUIRE_APPROVAL=true
ALLOW_AUTO_MERGE=false
EOF

# Secure the file
chmod 600 .env

# Add to .gitignore (already included, but verify)
echo ".env" >> .gitignore
```

### Test Local Setup

```bash
# Test Python for running test vulnerabilities
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install test dependencies
pip install -r test-vulns/requirements.txt

# Test SAST tool (optional)
pip install bandit
bandit test-vulns/app.py

# Deactivate when done
deactivate
```

---

## API Reference & Curl Examples

SORK interacts with GitLab's API to trigger agents, manage issues, and create merge requests. Here are the most common operations:

### 1. List Project Vulnerabilities

**Endpoint:** `GET /projects/:id/vulnerability_findings`

```bash
# Get your project ID and GitLab token first
export GITLAB_URL="https://gitlab.com"
export PROJECT_ID="123456"  # Find in Settings → General → Project ID
export GITLAB_TOKEN="glpat-your-token-here"

# List all vulnerabilities
curl --header "PRIVATE-TOKEN: $GITLAB_TOKEN" \
  "$GITLAB_URL/api/v4/projects/$PROJECT_ID/vulnerability_findings"
```

**Response:**
```json
[
  {
    "id": 1,
    "name": "SQL Injection",
    "severity": "high",
    "state": "detected",
    "location": {
      "file": "test-vulns/app.py",
      "start_line": 45
    }
  }
]
```

### 2. Create an Issue (Trigger SORK Triage)

**Endpoint:** `POST /projects/:id/issues`

```bash
# Manually trigger triage by creating an issue
curl --request POST \
  --header "PRIVATE-TOKEN: $GITLAB_TOKEN" \
  --header "Content-Type: application/json" \
  --data '{
    "title": "SORK: Analyze all vulnerabilities",
    "description": "@sork-triage please analyze all vulnerabilities in this project",
    "labels": "security,auto-triage"
  }' \
  "$GITLAB_URL/api/v4/projects/$PROJECT_ID/issues"
```

**Response:**
```json
{
  "id": 42,
  "iid": 1,
  "title": "SORK: Analyze all vulnerabilities",
  "web_url": "https://gitlab.com/[namespace]/sork/-/issues/1"
}
```

### 3. List Issues (Get Triage Results)

**Endpoint:** `GET /projects/:id/issues`

```bash
# List all issues
curl --header "PRIVATE-TOKEN: $GITLAB_TOKEN" \
  "$GITLAB_URL/api/v4/projects/$PROJECT_ID/issues"

# List only security issues
curl --header "PRIVATE-TOKEN: $GITLAB_TOKEN" \
  "$GITLAB_URL/api/v4/projects/$PROJECT_ID/issues?labels=security"

# List SORK triage reports
curl --header "PRIVATE-TOKEN: $GITLAB_TOKEN" \
  "$GITLAB_URL/api/v4/projects/$PROJECT_ID/issues?search=SORK%20Security%20Triage%20Report"
```

### 4. Create a Merge Request (SORK Remediation)

**Endpoint:** `POST /projects/:id/merge_requests`

```bash
# This is typically done by SORK Remediation agent, but you can create manually
curl --request POST \
  --header "PRIVATE-TOKEN: $GITLAB_TOKEN" \
  --header "Content-Type: application/json" \
  --data '{
    "source_branch": "fix/sql-injection-app-py",
    "target_branch": "main",
    "title": "SORK: Fix HIGH SQL Injection in app.py",
    "description": "Fixes CWE-89: SQL Injection\n\nCloses #42",
    "labels": "security-fix,automated"
  }' \
  "$GITLAB_URL/api/v4/projects/$PROJECT_ID/merge_requests"
```

### 5. Get Pipeline Status (SORK Keeper Verification)

**Endpoint:** `GET /projects/:id/pipelines`

```bash
# Get latest pipelines
curl --header "PRIVATE-TOKEN: $GITLAB_TOKEN" \
  "$GITLAB_URL/api/v4/projects/$PROJECT_ID/pipelines"

# Get specific pipeline details
PIPELINE_ID="123"
curl --header "PRIVATE-TOKEN: $GITLAB_TOKEN" \
  "$GITLAB_URL/api/v4/projects/$PROJECT_ID/pipelines/$PIPELINE_ID"

# Get pipeline jobs
curl --header "PRIVATE-TOKEN: $GITLAB_TOKEN" \
  "$GITLAB_URL/api/v4/projects/$PROJECT_ID/pipelines/$PIPELINE_ID/jobs"

# Get SAST report
curl --header "PRIVATE-TOKEN: $GITLAB_TOKEN" \
  "$GITLAB_URL/api/v4/projects/$PROJECT_ID/pipelines/$PIPELINE_ID/security_report_summary"
```

**Response:**
```json
{
  "id": 123,
  "status": "success",
  "created_at": "2026-03-24T10:00:00Z",
  "duration": 300
}
```

### 6. Post MR Note (SORK Keeper Report)

**Endpoint:** `POST /projects/:id/merge_requests/:mr_iid/notes`

```bash
# Add verification report to MR
MR_IID="5"
curl --request POST \
  --header "PRIVATE-TOKEN: $GITLAB_TOKEN" \
  --header "Content-Type: application/json" \
  --data '{
    "body": "## ✓ SORK Verification Report\n\n**Status:** RESOLVED ✓\n\nOriginal vulnerability no longer detected. All tests passing. Safe to merge.\n\n✓ SORK Keeper ✔️"
  }' \
  "$GITLAB_URL/api/v4/projects/$PROJECT_ID/merge_requests/$MR_IID/notes"
```

### 7. Get Issue Notes (View Triage Findings)

**Endpoint:** `GET /projects/:id/issues/:issue_iid/notes`

```bash
# Get all triage findings for an issue
ISSUE_IID="42"
curl --header "PRIVATE-TOKEN: $GITLAB_TOKEN" \
  "$GITLAB_URL/api/v4/projects/$PROJECT_ID/issues/$ISSUE_IID/notes"
```

### 8. Link Vulnerabilities to Issue

**Endpoint:** `POST /projects/:id/issues/:issue_iid/links`

```bash
# Link vulnerabilities to triage issue
curl --request POST \
  --header "PRIVATE-TOKEN: $GITLAB_TOKEN" \
  --header "Content-Type: application/json" \
  --data '{
    "target_project_id": '$PROJECT_ID',
    "target_issue_iid": 123
  }' \
  "$GITLAB_URL/api/v4/projects/$PROJECT_ID/issues/$ISSUE_IID/links"
```

### Using GitLab CLI (Simpler Alternative)

If you have `gitlab-cli` installed, use this simpler syntax:

```bash
# List vulnerabilities
gitlab project vulnerability-findings list \
  --project $PROJECT_ID

# Create issue
gitlab project issue create \
  --project $PROJECT_ID \
  --title "SORK: Analyze vulnerabilities" \
  --description "@sork-triage please analyze"

# Create MR
gitlab project merge-request create \
  --project $PROJECT_ID \
  --source-branch fix/bug-123 \
  --target-branch main \
  --title "SORK: Fix vulnerability"

# Get pipeline status
gitlab project pipeline list \
  --project $PROJECT_ID \
  --status success
```

---

## 📁 Project Structure

```
sork/
├── .gitlab-ci.yml              # Full security scanning pipeline
├── README.md                   # This file
├── LICENSE                     # MIT License
├── AGENTS.md                   # Security conventions for all agents
├── CHANGELOG.md                # Version history
│
├── agents/                     # AI Agent System Prompts
│   ├── triage.md              # Triage agent prompt
│   ├── remediation.md         # Remediation agent prompt
│   └── keeper.md              # Keeper agent prompt
│
├── config/                     # Configuration Files
│   ├── agent-config.yml       # Agent environment & settings
│   └── mr-review.yml          # MR review instructions
│
└── test-vulns/                # Test Vulnerabilities (for demo)
    ├── app.py                 # Vulnerable Flask app with 6 vulns
    ├── requirements.txt       # Outdated dependencies with CVEs
    └── config.py              # Hardcoded secrets for testing
```

---

## 🔄 How SORK Works

### Workflow: S → O+R → K

```
┌─────────────────────────────────┐
│  Pipeline runs & finds vulns    │
└────────────┬────────────────────┘
             ↓
┌─────────────────────────────────┐
│  🔒 SORK TRIAGE AGENT           │
│  • Lists vulnerabilities        │
│  • Reads vulnerable code        │
│  • Assesses severity            │
│  • Dismisses false positives    │
│  • Creates triage issue         │
└────────────┬────────────────────┘
             ↓
     [Triage Issue Created]
             ↓
┌─────────────────────────────────┐
│  🔧 SORK REMEDIATION AGENT      │
│  • Reads triage issue           │
│  • Generates security fix       │
│  • Creates new branch           │
│  • Commits changes              │
│  • Opens merge request          │
└────────────┬────────────────────┘
             ↓
      [MR Created with Fix]
             ↓
┌─────────────────────────────────┐
│  ✔️ SORK KEEPER AGENT           │
│  • Monitors MR pipeline         │
│  • Checks security scans        │
│  • Verifies fix works           │
│  • Posts verification report    │
│  • Marks ready to merge         │
└────────────┬────────────────────┘
             ↓
    [Vulnerability RESOLVED] ✓
```

---

## 🔐 Security Conventions

All SORK agents follow these principles:

### Code Fixes
- ✅ **Minimal changes** — Only fix the vulnerability, no refactoring
- ✅ **CWE references** — Every fix includes inline comments with CWE IDs
- ✅ **No new secrets** — All credentials moved to environment variables
- ✅ **Safe versions** — Use patched versions, not latest major versions

### Vulnerability Assessment
- ✅ **CVSS scoring** — Assess severity numerically
- ✅ **Exploitability** — Consider real-world impact
- ✅ **False positive reasoning** — Document why something is dismissed
- ✅ **Priority ordering** — Critical > High > Medium > Low

### Merge Requests
- ✅ **Linked issues** — All MRs reference triage issues
- ✅ **Complete descriptions** — CVE/CWE IDs, what changed, why
- ✅ **Tests passing** — All checks pass before merge
- ✅ **Keeper approval** — SORK Keeper must verify

See [AGENTS.md](AGENTS.md) for complete conventions.

---

## 📊 Example: SQL Injection Fix

### The Vulnerability
```python
# ❌ UNSAFE: SQL Injection in user lookup
query = f"SELECT * FROM users WHERE id = '{user_id}'"
cursor.execute(query)
```

### SORK Triage Finds It
- Detects: **CWE-89** (SQL Injection)
- Severity: **HIGH** (CVSS 7.2)
- Status: **CONFIRMED** — Code path is reachable in production

### SORK Remediation Fixes It
```python
# ✅ SAFE: Parameterized query prevents injection
# SORK: Fixed CWE-89 (SQL Injection) - Using parameterized query
cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
```

Creates MR with:
- Title: `SORK: Fix HIGH SQL Injection in user_lookup.py`
- Links triage issue: `Closes #123`
- Lists vulnerabilities: `Addresses: CWE-89`

### SORK Keeper Verifies
- ✓ Pipeline passed
- ✓ Original vulnerability gone
- ✓ No new issues introduced
- ✓ Tests passing
- ✓ **Status: SAFE TO MERGE**

---

## 🧪 Testing SORK

The `test-vulns/` folder contains intentionally vulnerable code for testing:

### Test Files
- **app.py** — Flask app with 6 vulnerabilities:
  - Hardcoded secrets (CWE-798)
  - SQL injection (CWE-89)
  - XSS (CWE-79)
  - Missing auth (CWE-306)
  - Insecure deserialization (CWE-502)
  - Information disclosure (CWE-209)

- **requirements.txt** — Outdated dependencies with CVEs
- **config.py** — Hardcoded API keys and credentials

To test SORK:
```bash
# The CI/CD pipeline will scan these files
# SORK agents will triage, fix, and verify
```

---

## 📋 Agent Roles

### 🔒 SORK Triage Agent
- **Role:** Senior security analyst
- **Input:** Raw vulnerability findings from SAST/Secret Detection/Dependency Scan
- **Output:** Prioritized triage issue with confirmed vs. dismissed findings
- **Key Skill:** Separates false positives from real threats

### 🔧 SORK Remediation Agent
- **Role:** Security-focused developer
- **Input:** Confirmed vulnerabilities from triage issue
- **Output:** Merge request with security fix committed
- **Key Skill:** Minimal, precise fixes that don't break anything

### ✔️ SORK Keeper Agent
- **Role:** QA/security verifier
- **Input:** Remediation MR + pipeline results
- **Output:** Verification report + deployment readiness
- **Key Skill:** Confirms the fix actually works

---

## 🚀 Usage Examples

### Scenario 1: Automatic Workflow (No Manual Steps)

**What happens automatically:**

1. **Developer pushes code** with vulnerabilities
   ```bash
   git commit -m "feat: add user search feature"
   git push origin feature/user-search
   ```

2. **GitLab pipeline runs automatically**
   - SAST scan finds SQL injection
   - Secret Detection finds hardcoded API key
   - Dependency scan finds 2 CVEs
   ```
   Pipeline Status: RUNNING
   ├─ SAST scan: 1 vulnerability found
   ├─ Secret Detection: 2 secrets found
   └─ Dependency scan: 2 CVEs found
   ```

3. **SORK Triage agent automatically analyzes**
   - Creates issue: "SORK Security Triage Report"
   - Dismisses false positives with reasoning
   - Confirms real threats with CVSS scores
   - Prioritizes by severity (Critical → High → Medium → Low)

4. **SORK Remediation agent automatically fixes**
   - Reads confirmed vulnerabilities
   - Generates code fixes
   - Creates branch: `fix/security-issues-#42`
   - Commits with proper messages
   - Opens MR: "SORK: Fix HIGH SQL Injection in app.py"
   - Links all vulnerabilities

5. **SORK Keeper agent automatically verifies**
   - Monitors MR pipeline
   - Checks security scans pass
   - Verifies vulnerability is gone
   - Posts approval note: "✓ SORK Keeper ✔️ SAFE TO MERGE"

6. **Developer merges** (if auto-merge enabled, it merges automatically)
   ```bash
   git merge origin/fix/security-issues-42
   ```

**Result:** 3 vulnerabilities fixed automatically with audit trail. ✓

---

### Scenario 2: Manual Trigger - Triage Only

**Use case:** You want to analyze vulnerabilities without auto-fixing.

**Step 1:** Create an issue
```bash
curl --request POST \
  --header "PRIVATE-TOKEN: $GITLAB_TOKEN" \
  --header "Content-Type: application/json" \
  --data '{
    "title": "Request: Triage all vulnerabilities",
    "description": "@sork-triage please analyze all vulnerabilities in this project"
  }' \
  "$GITLAB_URL/api/v4/projects/$PROJECT_ID/issues"
```

**Step 2:** SORK Triage responds with analysis
```markdown
## SORK Security Triage Report

**Summary:**
- Total: 12 vulnerabilities
- Confirmed: 4 (Critical: 1, High: 2, Medium: 1)
- False Positives: 8 (dismissed with reasoning)

**Critical Issues:**
- CWE-89: SQL Injection in app.py:45
  Severity: 9.8 | Exploitable: YES

**Action:** Review and fix before merging to main

✓ SORK Triage 🔒
```

**Step 3:** You manually request fixes
```bash
# Comment on the triage issue
curl --request POST \
  --header "PRIVATE-TOKEN: $GITLAB_TOKEN" \
  --data '{
    "body": "@sork-remediation please fix the critical SQL injection in app.py"
  }' \
  "$GITLAB_URL/api/v4/projects/$PROJECT_ID/issues/$ISSUE_IID/notes"
```

---

### Scenario 3: Manual Trigger - Fix a Specific Vulnerability

**Use case:** You have a known vulnerability and want SORK to fix it.

**Step 1:** Label the issue
```bash
# Add "ready-to-fix" label to triage issue
curl --request PUT \
  --header "PRIVATE-TOKEN: $GITLAB_TOKEN" \
  --data '{
    "add_labels": "ready-to-fix"
  }' \
  "$GITLAB_URL/api/v4/projects/$PROJECT_ID/issues/$ISSUE_IID"
```

**Step 2:** SORK Remediation creates fix
- Automatically triggered by "ready-to-fix" label
- Creates MR with fix
- Links vulnerability

**Step 3:** Review and merge
```bash
# SORK Keeper automatically posts verification
# You review the MR
git checkout origin/fix/security-xxx
git merge origin/main

# Approve and merge
curl --request PUT \
  --header "PRIVATE-TOKEN: $GITLAB_TOKEN" \
  --data '{"state_event": "approve"}' \
  "$GITLAB_URL/api/v4/projects/$PROJECT_ID/merge_requests/$MR_IID/approve"
```

---

### Scenario 4: Interactive Mode - Using Comments

**In any GitLab issue/MR:**

```bash
# Trigger triage
@sork-triage analyze vulnerabilities in this project

# Ask for specific fix
@sork-remediation fix the hardcoded secrets in config.py

# Request verification
@sork-keeper verify this fix resolves CWE-798

# Get current status
@sork-triage show vulnerability status

# Dismiss false positive with reasoning
@sork-triage dismiss vulnerability #456 because it's in test code only
```

---

### Scenario 5: Bulk Operation - Fix All Vulnerabilities

**Step 1:** Create issue with all vulnerabilities
```bash
curl --request POST \
  --header "PRIVATE-TOKEN: $GITLAB_TOKEN" \
  --data '{
    "title": "SORK: Fix ALL vulnerabilities",
    "description": "@sork-remediation please fix all confirmed vulnerabilities",
    "labels": "bulk-fix,security"
  }' \
  "$GITLAB_URL/api/v4/projects/$PROJECT_ID/issues"
```

**Step 2:** SORK creates separate MR for each vulnerability
- Each MR is independent
- Can be reviewed/merged separately
- Reduces merge conflicts

**Step 3:** Keeper verifies all
- Posts summary report
- Confirms all fixes work
- Updates main triage issue

---

## 🔧 Troubleshooting

### Problem: Pipeline Not Running

**Symptoms:**
- No security scans in pipeline
- `.gitlab-ci.yml` not executing

**Solutions:**

```bash
# 1. Verify .gitlab-ci.yml syntax
curl -F file=@.gitlab-ci.yml \
  --header "PRIVATE-TOKEN: $GITLAB_TOKEN" \
  "$GITLAB_URL/api/v4/projects/$PROJECT_ID/ci/lint"

# 2. Check pipeline settings
# Go to: Settings → CI/CD → General pipelines
# Ensure: "Pipeline triggered" is enabled

# 3. Manually trigger pipeline
curl --request POST \
  --header "PRIVATE-TOKEN: $GITLAB_TOKEN" \
  "$GITLAB_URL/api/v4/projects/$PROJECT_ID/pipeline"

# 4. View logs
curl --header "PRIVATE-TOKEN: $GITLAB_TOKEN" \
  "$GITLAB_URL/api/v4/projects/$PROJECT_ID/pipelines" | jq '.[0]'
```

### Problem: SORK Agents Not Responding

**Symptoms:**
- Agents don't respond to @mentions
- No triage issues created

**Solutions:**

```bash
# 1. Verify agents are enabled in project
# Go to: AI Catalog → Project Settings
# Check: All 3 agents are enabled

# 2. Check agent configuration
cat config/agent-config.yml
# Verify: All agents have triggers defined

# 3. Test with simple issue
curl --request POST \
  --header "PRIVATE-TOKEN: $GITLAB_TOKEN" \
  --data '{
    "title": "Test: @sork-triage please respond"
  }' \
  "$GITLAB_URL/api/v4/projects/$PROJECT_ID/issues"

# 4. View GitLab agent logs
# Go to: Deployments → Environments → Agent details
```

### Problem: Security Scan Found No Vulnerabilities (But Expecting Some)

**Symptoms:**
- SAST runs but finds nothing
- Test vulnerabilities not detected

**Solutions:**

```bash
# 1. Check SAST job output
curl --header "PRIVATE-TOKEN: $GITLAB_TOKEN" \
  "$GITLAB_URL/api/v4/projects/$PROJECT_ID/pipelines/$PIPELINE_ID/jobs" | \
  jq '.[] | select(.name == "sast")'

# 2. Verify SAST can see your files
# Check .gitlab-ci.yml for SAST_EXCLUDED_PATHS
# Ensure test-vulns/ is NOT excluded if you want to scan it

# 3. Manually run SAST locally
pip install semgrep bandit
bandit test-vulns/app.py  # Should find vulnerabilities

# 4. Check SAST configuration
# Go to: Settings → Security and Compliance → Security testing
# Ensure: SAST is enabled
```

### Problem: MR Not Auto-Created After Triage

**Symptoms:**
- Triage issue created successfully
- But no remediation MR appears

**Solutions:**

```bash
# 1. Check if vulnerabilities are marked "confirmed"
# In triage issue, verify vulnerabilities show "confirmed: true"

# 2. Check remediation agent logs
curl --header "PRIVATE-TOKEN: $GITLAB_TOKEN" \
  "$GITLAB_URL/api/v4/projects/$PROJECT_ID/issues" | \
  jq '.[] | select(.title | contains("SORK Remediation"))'

# 3. Verify "ready-to-fix" label exists
curl --header "PRIVATE-TOKEN: $GITLAB_TOKEN" \
  "$GITLAB_URL/api/v4/projects/$PROJECT_ID/labels"

# 4. Manually trigger remediation
curl --request POST \
  --header "PRIVATE-TOKEN: $GITLAB_TOKEN" \
  --data '{
    "body": "@sork-remediation please create a fix MR"
  }' \
  "$GITLAB_URL/api/v4/projects/$PROJECT_ID/issues/$ISSUE_IID/notes"
```

### Problem: False Positives Not Dismissed

**Symptoms:**
- Triage report lists findings as "confirmed"
- But they appear to be false positives

**Solutions:**

```bash
# 1. Verify triage agent can access the code
# Agent needs to READ the vulnerable file to assess context

# 2. Add evidence to issue
curl --request POST \
  --header "PRIVATE-TOKEN: $GITLAB_TOKEN" \
  --data '{
    "body": "@sork-triage this is a false positive because:\n- Code is in test file only\n- Input is validated before use\n- Vulnerable function is not called from user-facing endpoints"
  }' \
  "$GITLAB_URL/api/v4/projects/$PROJECT_ID/issues/$ISSUE_IID/notes"

# 3. Request re-assessment
curl --request POST \
  --header "PRIVATE-TOKEN: $GITLAB_TOKEN" \
  --data '{
    "body": "@sork-triage please reassess vulnerability #456 as false positive with reasoning"
  }' \
  "$GITLAB_URL/api/v4/projects/$PROJECT_ID/issues/$ISSUE_IID/notes"
```

### Problem: Tests Failing After Fix

**Symptoms:**
- SORK creates MR with fix
- But CI/CD tests fail

**Solutions:**

```bash
# 1. View test failure logs
PIPELINE_ID="123"
curl --header "PRIVATE-TOKEN: $GITLAB_TOKEN" \
  "$GITLAB_URL/api/v4/projects/$PROJECT_ID/pipelines/$PIPELINE_ID/jobs" | \
  jq '.[] | select(.status == "failed")'

# 2. Check if fix broke anything
git diff origin/main..fix/security-xxx
# Review changes for unintended side effects

# 3. Run tests locally
pip install -r test-vulns/requirements.txt
pytest test-vulns/  # If tests exist

# 4. Request remediation adjustment
curl --request POST \
  --header "PRIVATE-TOKEN: $GITLAB_TOKEN" \
  --data '{
    "body": "@sork-remediation the fix breaks test_user_lookup(). Please adjust the fix to preserve backward compatibility"
  }' \
  "$GITLAB_URL/api/v4/projects/$PROJECT_ID/merge_requests/$MR_IID/notes"
```

### Problem: Need to Debug Agent Behavior

**Solutions:**

```bash
# 1. Enable debug logging
export SORK_LOG_LEVEL="debug"

# 2. View all issues created by SORK
curl --header "PRIVATE-TOKEN: $GITLAB_TOKEN" \
  "$GITLAB_URL/api/v4/projects/$PROJECT_ID/issues" | \
  jq '.[] | select(.author.username | contains("sork"))'

# 3. View all MRs created by SORK
curl --header "PRIVATE-TOKEN: $GITLAB_TOKEN" \
  "$GITLAB_URL/api/v4/projects/$PROJECT_ID/merge_requests" | \
  jq '.[] | select(.author.username | contains("sork"))'

# 4. View agent activity logs
# Go to: Monitor → Event logs
# Filter by "agent activity"

# 5. Test agent manually via Chat
# In GitLab project: Chat → Select agent → Test prompt
# Example: "What vulnerabilities do you see in test-vulns/app.py?"
```

---

## ⚙️ Configuration

### Agent Configuration (`config/agent-config.yml`)

**SORK Triage Agent Settings:**
```yaml
agents:
  - name: "SORK Triage"
    timeout_minutes: 30
    allow_failure: false
    triggers:
      - event: "pipeline_complete"
        condition: "security_scan_found_vulnerabilities"
      - event: "mention"
        pattern: "@sork-triage"
```

**SORK Remediation Agent Settings:**
```yaml
  - name: "SORK Remediation"
    timeout_minutes: 45
    allow_failure: false
    triggers:
      - event: "issue_labeled"
        label: "ready-to-fix"
      - event: "mention"
        pattern: "@sork-remediation"
```

**SORK Keeper Agent Settings:**
```yaml
  - name: "SORK Keeper"
    timeout_minutes: 60
    allow_failure: false
    triggers:
      - event: "mr_created"
        source: "SORK Remediation"
      - event: "pipeline_complete"
        mr_source: "SORK Remediation"
```

See [config/agent-config.yml](config/agent-config.yml) for complete configuration.

### MR Review Rules (`config/mr-review.yml`)

All SORK-generated MRs are automatically reviewed against these rules:

```yaml
rules:
  - name: "Security Review First"
    priority: 1
    checks:
      - vulnerability_addressed
      - cwe_id_referenced
      - no_new_vulnerabilities
      - tests_passing

  - name: "Secrets Scanning Required"
    priority: 2
    checks:
      - no_hardcoded_api_keys
      - no_database_passwords
      - no_private_keys
      - no_oauth_secrets

  - name: "Dependency Updates Safe"
    priority: 2
    checks:
      - patched_version_only
      - no_breaking_changes
      - full_test_suite_passes
```

See [config/mr-review.yml](config/mr-review.yml) for complete rules.

### CI/CD Pipeline (`.gitlab-ci.yml`)

**Security scanning stages:**

```yaml
stages:
  - test
  - security
  - review

include:
  - template: Security/SAST.gitlab-ci.yml
  - template: Security/Secret-Detection.gitlab-ci.yml
  - template: Security/Dependency-Scanning.gitlab-ci.yml

variables:
  SAST_EXCLUDED_PATHS: 'docs/,assets/,test-vulns/'
  SECRET_DETECTION_ENABLED: 'true'
  DEPENDENCY_SCANNING_DISABLED: 'false'
```

**To customize scanning:**

1. **Skip certain paths:** Edit `SAST_EXCLUDED_PATHS`
2. **Enable additional scanners:** Add to `include:` section
3. **Set severity thresholds:** Configure in each scanning job

Example - exclude a specific file from SAST:
```yaml
variables:
  SAST_EXCLUDED_PATHS: 'docs/,assets/,test-vulns/,legacy/'
```

### Environment Variables

Create a `.env` file for development (not committed to git):

```bash
# .env (DO NOT COMMIT)
export GITLAB_URL="https://gitlab.com"
export GITLAB_TOKEN="glpat-your-token-here"
export PROJECT_ID="123456"
export PROJECT_NAME="sork"

# Agent settings
export SORK_TRIAGE_TIMEOUT=30
export SORK_REMEDIATION_TIMEOUT=45
export SORK_KEEPER_TIMEOUT=60

# Security settings
export REQUIRE_HUMAN_APPROVAL=true
export AUTO_MERGE_SAFE_FIXES=false
export LOG_LEVEL="info"
```

Load when needed:
```bash
source .env
echo $GITLAB_TOKEN
```

### Logging Configuration

SORK logs everything for audit trails. View logs:

```bash
# GitLab CI/CD logs
gl project pipeline list --project $PROJECT_ID
gl project pipeline show --project $PROJECT_ID --pipeline-id $PIPELINE_ID

# Agent action logs
gl project issue list --project $PROJECT_ID --labels "security"
gl project merge-request list --project $PROJECT_ID --labels "security-fix"
```

---

## 🛠 Development & Customization

### Adding a New Agent

**Step 1: Create Agent Prompt**

```bash
# Create agents/custom-agent.md
cat > agents/custom-agent.md << 'EOF'
# Custom SORK Agent — System Prompt

## Role & Mission
[Define what this agent does]

## Process
[Define step-by-step workflow]

## Tools
[List required GitLab tools]
EOF
```

**Step 2: Add to Configuration**

```yaml
# config/agent-config.yml
agents:
  - name: "SORK Custom Agent"
    display_name: "🔍 Custom Agent"
    system_prompt_file: "agents/custom-agent.md"
    triggers:
      - event: "custom_event"
    output:
      signature: "✓ SORK Custom Agent"
```

**Step 3: Enable in GitLab**

- Go to: AI Catalog → Agents → New Agent
- Name: `SORK Custom Agent`
- Paste system prompt from `agents/custom-agent.md`
- Enable in project

**Step 4: Test**

```bash
# Create issue to trigger agent
curl --request POST \
  --header "PRIVATE-TOKEN: $GITLAB_TOKEN" \
  --data '{
    "title": "Test: @sork-custom-agent please respond"
  }' \
  "$GITLAB_URL/api/v4/projects/$PROJECT_ID/issues"
```

### Modifying Agent Behavior

**Change Triage Severity Thresholds:**

```markdown
# agents/triage.md

## Severity Guide
| Severity | CVSS | Action |
|----------|------|--------|
| CRITICAL | 9.0+ | Fix immediately |
| HIGH | 7.0-8.9 | Fix this sprint |
| MEDIUM | 4.0-6.9 | Fix next sprint |
| LOW | 0.1-3.9 | Fix in backlog |
```

Then commit and reload agent:

```bash
git add agents/triage.md
git commit -m "feat(agents): update severity thresholds"
git push origin main
# Refresh agent in GitLab UI
```

**Change MR Review Rules:**

```yaml
# config/mr-review.yml
rules:
  - name: "Custom Security Check"
    priority: 1
    triggers:
      - author: "SORK Remediation"
    instructions: |
      Custom security review checklist:
      - [ ] Check specific security concern
      - [ ] Verify custom requirement
```

### Customizing Test Vulnerabilities

**Add Your Own Vulnerabilities:**

```bash
# Create test-vulns/custom-app.py
cat > test-vulns/custom-app.py << 'EOF'
# ❌ Your vulnerable code here
# SORK agents will find and fix it

def unsafe_operation(user_input):
    # Your vulnerability for testing
    pass
EOF

# Add to test-vulns/requirements.txt
echo "your-vulnerable-package==1.0.0" >> test-vulns/requirements.txt

# Push and run pipeline
git add test-vulns/
git commit -m "test(vulns): add custom test vulnerabilities"
git push origin test/custom-vulns
```

### Testing Locally

**Run Security Scanners Locally:**

```bash
# Install security tools
pip install bandit semgrep safety

# Run SAST on test vulnerabilities
bandit -r test-vulns/

# Run dependency check
safety check -r test-vulns/requirements.txt

# Run code quality checks
pylint test-vulns/app.py
```

**Test Agent Responses:**

```bash
# Set up test environment
python3 -m venv test-env
source test-env/bin/activate
pip install -r test-vulns/requirements.txt

# Import vulnerable code
python3 << 'EOF'
import sys
sys.path.insert(0, 'test-vulns')
from app import get_user_by_email_unsafe

# Try the vulnerable function
result = get_user_by_email_unsafe("' OR '1'='1")
print(result)
EOF
```

**Manual Agent Testing:**

```bash
# In GitLab project: Chat → Select SORK Triage agent

# Test with prompt:
"Analyze test-vulns/app.py and list all security vulnerabilities you find"

# Expected response:
# - CWE-89 (SQL Injection) at line 45
# - CWE-798 (Hardcoded Secret) at line 12
# - CWE-79 (XSS) at line 78
# etc.
```

### Contributing Improvements

**Submit a Pull Request:**

```bash
# Create feature branch
git checkout -b feat/improve-sork

# Make changes to agents, config, or docs
# Update agent prompts, add security rules, etc.

# Commit with clear message
git commit -m "feat(agents): improve triage accuracy for false positives"

# Push to GitLab
git push origin feat/improve-sork

# Create MR via CLI
gitlab project merge-request create \
  --project $PROJECT_ID \
  --source-branch feat/improve-sork \
  --target-branch main \
  --title "Improve SORK triage accuracy"
```

### Debugging Agent Behavior

**Enable Debug Logging:**

```bash
# Set environment variable
export SORK_LOG_LEVEL=debug

# View detailed logs
curl --header "PRIVATE-TOKEN: $GITLAB_TOKEN" \
  "$GITLAB_URL/api/v4/projects/$PROJECT_ID/events"
```

**Test Agent Prompts:**

```bash
# Use ChatGPT/Claude to test agent prompts before deploying
# Copy agent system prompt from agents/*.md
# Test with sample vulnerability data
# Verify output format and completeness
```

**Validate Configuration:**

```bash
# Validate YAML syntax
yamllint .gitlab-ci.yml
yamllint config/agent-config.yml
yamllint config/mr-review.yml

# Lint CI/CD configuration via API
curl -F file=@.gitlab-ci.yml \
  --header "PRIVATE-TOKEN: $GITLAB_TOKEN" \
  "$GITLAB_URL/api/v4/projects/$PROJECT_ID/ci/lint"
```

### Performance Tuning

**Optimize Agent Timeouts:**

```yaml
# config/agent-config.yml
agents:
  - name: "SORK Triage"
    timeout_minutes: 30  # Increase if scanning large codebases
  - name: "SORK Remediation"
    timeout_minutes: 45  # Increase if fixes are complex
  - name: "SORK Keeper"
    timeout_minutes: 60  # Increase if pipelines are slow
```

**Exclude Paths from Scanning:**

```yaml
# .gitlab-ci.yml
variables:
  SAST_EXCLUDED_PATHS: 'docs/,assets/,test-vulns/,vendor/,node_modules/'
  DEPENDENCY_SCANNING_EXCLUDED_PATHS: 'test-vulns/,vendor/'
```

**Cache Dependencies:**

```yaml
# .gitlab-ci.yml
cache:
  paths:
    - .cache/pip
    - node_modules/
  policy: pull-push
```

---

## 📚 Resources

| Resource | URL |
|----------|-----|
| GitLab Duo Docs | https://docs.gitlab.com/user/duo_agent_platform/ |
| Custom Agents Guide | https://docs.gitlab.com/user/duo_agent_platform/agents/custom/ |
| Agent Tools Reference | https://docs.gitlab.com/user/duo_agent_platform/agents/tools/ |
| OWASP Top 10 | https://owasp.org/www-project-top-ten/ |
| CWE/CVSS Guide | https://cwe.mitre.org/ |

---

## 🤝 Contributing

SORK welcomes improvements! To contribute:

1. Read [AGENTS.md](AGENTS.md) for security conventions
2. Create an issue describing your improvement
3. Follow the MR review rules in `config/mr-review.yml`
4. Ensure all SORK agents approve your changes

---

## 🔒 Security

SORK practices what it preaches — our own code is secured with the same standards we enforce for others.

- **Security Policy**: See [SECURITY.md](SECURITY.md)
- **Security Audit**: ✅ PASSED (verified 2026-02-24)
- **Test Vulnerabilities**: Intentionally isolated in `test-vulns/` for demo purposes
- **Production Code**: Zero hardcoded secrets, zero intentional vulnerabilities
- **CI/CD Security**: SAST, Secret Detection, Dependency Scanning enabled on every commit

---

## 📝 License

SORK is licensed under the MIT License. See [LICENSE](LICENSE) for details.

---

## ❓ FAQ

**Q: Will SORK fix every vulnerability automatically?**
A: SORK handles most common code and dependency vulnerabilities. Complex fixes may require manual review. All fixes are audited by SORK Keeper before marking safe.

**Q: Can I ignore false positives?**
A: SORK Triage dismisses false positives with documented reasoning. But dismissal requires high confidence — when uncertain, it flags for review rather than guessing.

**Q: What if the fix breaks something?**
A: SORK runs the full test suite before creating an MR. If tests fail, the remediation is blocked and flagged for manual review.

**Q: How does this work with my existing CI/CD?**
A: SORK integrates with GitLab's native security scanning (.gitlab-ci.yml templates). It doesn't replace them — it automates the response to their findings.

---

## 🔗 Links

- **Project:** [gitlab.com/[namespace]/sork](https://gitlab.com/)
- **Issues:** [gitlab.com/[namespace]/sork/-/issues](https://gitlab.com/)
- **License:** MIT

---

**SORK — Security Orchestration, Remediation & Keeping. Keeping your code secure, automatically.** ✓
