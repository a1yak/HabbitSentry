"""Immutable configuration constants for PrivaCoach.

Centralising these keeps scoring transparent and the result tables in the
thesis evaluation grouped cleanly. Nothing in this module performs I/O.
"""

import re

ENGINE_VERSION = "2.0.0"

# ---------------------------------------------------------------------------
# Behavioural domains
# ---------------------------------------------------------------------------
# Keep this list closed so result tables group cleanly in the evaluation.
DOMAIN_OS = "OS & Device Posture"
DOMAIN_BROWSER = "Browser Security"
DOMAIN_FILES = "File Organization"
DOMAIN_PASSWORDS = "Password Management"
ALL_DOMAINS = [DOMAIN_OS, DOMAIN_BROWSER, DOMAIN_FILES, DOMAIN_PASSWORDS]

# Starting score for every domain before findings deduct from it.
DOMAIN_START_SCORE = 100

# ---------------------------------------------------------------------------
# Scoring
# ---------------------------------------------------------------------------
# Score impact is a deterministic function of severity only. This keeps scoring
# transparent ("why -30?") instead of relying on per-rule magic numbers.
SEVERITY_WEIGHTS = {"CRITICAL": 30, "HIGH": 18, "MEDIUM": 10, "LOW": 5}

# Canonical ordering used when sorting anomalies for the report.
SEVERITY_ORDER = ["CRITICAL", "HIGH", "MEDIUM", "LOW"]

# ---------------------------------------------------------------------------
# Filename keyword vocabularies
# ---------------------------------------------------------------------------
# Matching is done on whole filename TOKENS (split on non-alphanumeric
# boundaries, extension stripped), NOT substrings. Substring matching
# previously caused "id" to match "video", "acc" to match "soccer", etc.;
# token matching keeps short keywords like id/cv/tax usable while controlling
# false positives.
SENSITIVE_KEYWORDS = {
    "passport", "id", "identity", "ssn", "insurance",
    "bank", "salary", "payslip", "invoice", "contract", "tax",
    "cv", "resume",
}
CREDENTIAL_KEYWORDS = {
    "password", "passwords", "credential", "credentials",
    "account", "accounts", "login", "logins", "wallet",
    "secret", "secrets", "seed", "recovery",
}
CREDENTIAL_DOC_EXTENSIONS = (".txt", ".csv", ".xlsx", ".docx", ".json")
ARCHIVE_EXTENSIONS = (".zip", ".rar", ".tar", ".gz", ".7z")

# ---------------------------------------------------------------------------
# Browser / credential-store constants
# ---------------------------------------------------------------------------
CHROMIUM_PROFILE_PATTERN = re.compile(r"^(Default|Profile \d+)$")

# WebKit/Chrome timestamp (microseconds since 1601-01-01) for ~2022-01-01.
# Credentials created before this are treated as "stale".
STALE_THRESHOLD_WEBKIT = 13285468800000000
