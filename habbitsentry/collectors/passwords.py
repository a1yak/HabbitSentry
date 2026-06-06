"""Domain 4 -- Password Management.

Two collectors:

* ``detect_password_managers`` -- looks for installed dedicated managers.
* ``extract_password_indicators`` -- reads privacy-preserving METADATA from
  Chromium login databases: insecure-HTTP origins, stale entries, and
  username-reuse clustering. The ``password_value`` column is never selected.
  Usernames/origins live only in a local map for clustering and are never
  persisted.
"""

import os
import shutil
import sqlite3
import tempfile
from pathlib import Path

from habbitsentry.config import (
    CHROMIUM_PROFILE_PATTERN,
    STALE_THRESHOLD_WEBKIT,
)


def detect_password_managers(ctx):
    result = {"password_manager_detected": False, "detected_managers": []}

    if ctx.is_windows:
        local = ctx.home_dir / "AppData/Local"
        candidates = [
            ("Bitwarden", local / "Programs/Bitwarden"),
            ("1Password", local / "1Password"),
            ("KeePass", Path("C:/Program Files/KeePass Password Safe 2")),
            ("KeePassXC", Path("C:/Program Files/KeePassXC")),
        ]
    elif ctx.is_linux:
        candidates = [
            ("Bitwarden", Path("/opt/Bitwarden")),
            ("KeePassXC", Path("/usr/bin/keepassxc")),
            ("KeePassXC", Path("/usr/bin/keepass2")),
            ("pass", Path("/usr/bin/pass")),
        ]
    else:
        candidates = []

    for mgr, path in candidates:
        if path.exists():
            result["password_manager_detected"] = True
            if mgr not in result["detected_managers"]:
                result["detected_managers"].append(mgr)

    return result


def extract_password_indicators(ctx):
    indicators = {
        "local_browser_credential_store_detected": False,
        "total_saved_passwords_found": 0,
        "insecure_http_passwords_count": 0,
        "stale_passwords_count": 0,
        "high_reuse_risk_usernames_count": 0,
    }

    username_domain_map = {}  # local only; never written to disk

    for root in _credential_store_roots(ctx):
        if not root.exists():
            continue
        try:
            profiles = os.listdir(root)
        except Exception:
            continue

        for folder in profiles:
            if not CHROMIUM_PROFILE_PATTERN.match(folder):
                continue
            login_db = root / folder / "Login Data"
            if not login_db.exists():
                continue

            indicators["local_browser_credential_store_detected"] = True
            _read_login_metadata(login_db, indicators, username_domain_map)

    # A username appearing on >= 3 distinct origins => reuse risk cluster.
    for domains in username_domain_map.values():
        if len(domains) >= 3:
            indicators["high_reuse_risk_usernames_count"] += 1

    return indicators


def _credential_store_roots(ctx):
    if ctx.is_windows:
        local = ctx.home_dir / "AppData/Local"
        return [local / "Google/Chrome/User Data",
                local / "Microsoft/Edge/User Data",
                local / "BraveSoftware/Brave-Browser/User Data"]
    if ctx.is_linux:
        cfg = ctx.home_dir / ".config"
        return [cfg / "google-chrome", cfg / "chromium",
                cfg / "BraveSoftware/Brave-Browser"]
    return []


def _read_login_metadata(login_db, indicators, username_domain_map):
    """Copy the locked DB to a unique temp file, read metadata only, clean up."""
    tmp = None
    conn = None
    try:
        fd, tmp = tempfile.mkstemp(prefix="pc_meta_", suffix=".db")
        os.close(fd)
        shutil.copy2(login_db, tmp)

        conn = sqlite3.connect(tmp)
        cur = conn.cursor()
        # NOTE: password_value is deliberately NOT selected.
        cur.execute("SELECT origin_url, username_value, date_created FROM logins")
        rows = cur.fetchall()

        for origin, username, date_created in rows:
            indicators["total_saved_passwords_found"] += 1

            if origin and origin.startswith("http://"):
                indicators["insecure_http_passwords_count"] += 1

            if date_created and 0 < date_created < STALE_THRESHOLD_WEBKIT:
                indicators["stale_passwords_count"] += 1

            if username and username.strip():
                username_domain_map.setdefault(username, set()).add(origin)
    except Exception:
        # Sanitised: do not echo paths or DB contents to the console.
        print("[-] A browser credential store could not be read (skipped).")
    finally:
        if conn is not None:
            try:
                conn.close()
            except Exception:
                pass
        if tmp and os.path.exists(tmp):
            try:
                os.remove(tmp)
            except Exception:
                pass
