"""Rule-based inference engine.

Translates the raw feature dicts produced by the collectors into findings on a
``FindingsCollector``. Each rule is explicit and explainable: it only decides
*whether* something is wrong and *how to describe* it -- the severity-driven
scoring lives entirely in ``FindingsCollector.add``.
"""

from habbitsentry.config import (
    DOMAIN_OS,
    DOMAIN_BROWSER,
    DOMAIN_FILES,
    DOMAIN_PASSWORDS,
)


def evaluate_rules(raw_features, findings):
    """Apply all domain rules. ``raw_features`` is the dict assembled by the
    scanner; ``findings`` is the FindingsCollector to populate."""
    _os_rules(raw_features["os_posture"], findings)
    _browser_rules(raw_features["browser_metrics"], findings)
    _file_rules(raw_features["file_organization"], findings)
    _password_rules(
        raw_features["password_indicators"],
        raw_features["password_manager"],
        findings,
    )


def _os_rules(os_p, findings):
    if os_p["firewall_enabled"] is False:
        findings.add(
            "ERR_OS_FW_DISABLED", DOMAIN_OS, "CRITICAL",
            "The operating-system host firewall is turned off.",
            "Enable the system firewall to block unsolicited inbound connections.",
            "Infrastructure Hardening")

    if os_p["disk_encryption_enabled"] is False:
        findings.add(
            "ERR_OS_DISK_UNENCRYPTED", DOMAIN_OS, "HIGH",
            "Full-disk encryption (BitLocker / LUKS) was not detected.",
            "Enable full-disk encryption to protect data if the device is lost or stolen.",
            "Data Protection Basics")

    timeout = os_p["screen_lock_timeout_seconds"]
    if timeout == 0 or timeout > 900:
        findings.add(
            "WARN_OS_SCREEN_TIMEOUT", DOMAIN_OS, "MEDIUM",
            f"Automatic screen lock is disabled or too loose ({timeout}s).",
            "Set the screen to lock automatically within 300 seconds (5 minutes).",
            "Physical Environment Security")


def _browser_rules(browser, findings):
    sb_off = browser["safe_browsing_disabled_profiles_count"]
    if sb_off > 0:
        findings.add(
            "ERR_BROWSER_SB_OFF", DOMAIN_BROWSER, "HIGH",
            f"Safe Browsing is disabled in {sb_off} browser profile(s).",
            "Re-enable phishing and malware filtering in every browser profile.",
            "Secure Web Browsing")

    ext = browser["total_extensions_discovered"]
    if ext >= 8:
        findings.add(
            "WARN_BROWSER_EXT_BLOAT", DOMAIN_BROWSER, "LOW",
            f"Large cumulative extension footprint detected ({ext} add-ons).",
            "Remove unused extensions to reduce the granted-permission attack surface.",
            "Attack Surface Minimization")


def _file_rules(files, findings):
    if files["credential_files_exposed"] > 0:
        findings.add(
            "ERR_FILE_PLAINTEXT_CRED", DOMAIN_FILES, "CRITICAL",
            f"{files['credential_files_exposed']} plaintext credential file(s) in exposed folders.",
            "Delete plaintext credential files and move secrets into a password manager.",
            "Credential Management Hygiene")

    if files["sensitive_files_desktop"] > 0:
        findings.add(
            "WARN_FILE_SENSITIVE_DESKTOP", DOMAIN_FILES, "HIGH",
            f"{files['sensitive_files_desktop']} potentially sensitive document(s) on the Desktop.",
            "Move sensitive documents into a protected, encrypted location.",
            "Secure Data Storage")

    if files["sensitive_files_downloads"] > 0:
        findings.add(
            "WARN_FILE_SENSITIVE_DOWNLOADS", DOMAIN_FILES, "MEDIUM",
            f"{files['sensitive_files_downloads']} potentially sensitive document(s) in Downloads.",
            "Relocate downloaded sensitive files and clear the Downloads folder regularly.",
            "Secure Data Storage")

    if files["unencrypted_archives_exposed"] > 0:
        findings.add(
            "WARN_FILE_ARCHIVES", DOMAIN_FILES, "LOW",
            f"{files['unencrypted_archives_exposed']} unencrypted archive(s) in exposed folders.",
            "Remove or encrypt stale archives to limit accidental data exposure.",
            "Data Lifecycle Management")

    if files["desktop_file_count"] > 100:
        findings.add(
            "WARN_FILE_CLUTTER", DOMAIN_FILES, "LOW",
            f"Desktop holds an unusually large number of files ({files['desktop_file_count']}).",
            "Organise files into dedicated folders to reduce accidental exposure.",
            "Data Lifecycle Management")


def _password_rules(passw, pm, findings):
    if passw["insecure_http_passwords_count"] > 0:
        findings.add(
            "ERR_PASS_INSECURE_TRANSIT", DOMAIN_PASSWORDS, "CRITICAL",
            f"{passw['insecure_http_passwords_count']} credential(s) saved for unencrypted HTTP sites.",
            "Update or delete credentials tied to non-HTTPS sites; they transmit in cleartext.",
            "Secure Authentication Transport")

    if passw["high_reuse_risk_usernames_count"] > 0:
        findings.add(
            "WARN_PASS_REUSE", DOMAIN_PASSWORDS, "HIGH",
            f"{passw['high_reuse_risk_usernames_count']} username(s) reused across 3+ sites.",
            "Use unique credentials per site to resist automated credential-stuffing attacks.",
            "Credential Vaulting & Reuse")

    if passw["stale_passwords_count"] > 0:
        findings.add(
            "WARN_PASS_STALE", DOMAIN_PASSWORDS, "LOW",
            f"{passw['stale_passwords_count']} stored credential(s) have not been updated since 2022.",
            "Review and rotate long-unchanged passwords, especially for important accounts.",
            "Credential Lifecycle")

    if passw["total_saved_passwords_found"] > 0 and not pm["password_manager_detected"]:
        findings.add(
            "WARN_BROWSER_VAULT_ONLY", DOMAIN_PASSWORDS, "LOW",
            f"{passw['total_saved_passwords_found']} credential(s) stored in the browser with no dedicated manager.",
            "Move credentials into a dedicated password manager for stronger protection.",
            "Password Management")

    if not pm["password_manager_detected"]:
        findings.add(
            "WARN_NO_PASSWORD_MANAGER", DOMAIN_PASSWORDS, "MEDIUM",
            "No dedicated password manager was detected.",
            "Adopt Bitwarden, KeePassXC, or 1Password instead of storing credentials manually.",
            "Password Management")
