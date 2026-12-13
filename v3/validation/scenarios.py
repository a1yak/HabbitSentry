"""
Controlled environments for validating HabbitSentry's feature extraction.

Each non-posture scenario is a fake home folder seeded with synthetic
artefacts (file names, a browser Preferences file, extension folders, a
credential database with fake rows). The scanner is pointed at that folder,
so it reads only the seeded artefacts and never the real user's data.

The four OS-posture scenarios (os_fw_off, os_lock_off, os_lock_900,
os_lock_901) change real system settings and must be run by hand on a
machine with admin rights; see README.

Scenarios marked v3=True are regression cases added for the v3 changes.
"""

import json
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from habbitsentry.core import Scanner

_WEBKIT_OFFSET = 11644473600


def webkit(dt):
    return int((dt.timestamp() + _WEBKIT_OFFSET) * 1_000_000)


RECENT = datetime(2025, 6, 1, tzinfo=timezone.utc)
OLD = datetime(2019, 3, 1, tzinfo=timezone.utc)


# --------------------------------------------------------------------------
# seeding helpers
# --------------------------------------------------------------------------
def touch(folder, names):
    folder.mkdir(parents=True, exist_ok=True)
    for n in names:
        (folder / n).write_text("synthetic test artefact\n", encoding="utf-8")


def chrome_profile(home, profile="Default"):
    root = Scanner(home_override=home).browser_roots()["Google Chrome"][1]
    p = root / profile
    p.mkdir(parents=True, exist_ok=True)
    return p


def set_safe_browsing(home, enabled, profile="Default"):
    p = chrome_profile(home, profile)
    (p / "Preferences").write_text(json.dumps({"safebrowsing": {"enabled": enabled}}), encoding="utf-8")


def add_extensions(home, ids, profile="Default"):
    p = chrome_profile(home, profile)
    for ext_id in ids:
        (p / "Extensions" / ext_id / "1.0.0_0").mkdir(parents=True, exist_ok=True)


def fake_ext_ids(n):
    return ["%s" % (chr(97 + i) * 32) for i in range(n)]


def login_db(home, rows, profile="Default"):
    """rows: (origin_url, username, created_dt, blacklisted)"""
    p = chrome_profile(home, profile)
    db = p / "Login Data"
    if db.exists():
        db.unlink()
    conn = sqlite3.connect(db)
    conn.execute(
        "CREATE TABLE logins (origin_url TEXT, username_value TEXT, password_value BLOB, "
        "date_created INTEGER, blacklisted_by_user INTEGER, date_password_modified INTEGER)"
    )
    for origin, user, created, black in rows:
        conn.execute("INSERT INTO logins VALUES (?,?,?,?,?,?)",
                     (origin, user, os.urandom(16), webkit(created), int(black), 0))
    conn.commit()
    conn.close()


# --------------------------------------------------------------------------
# scenario definitions
# --------------------------------------------------------------------------
def s_hardened(h):
    touch(h / "Desktop", ["meeting_notes.txt", "holiday_photo.jpg", "project"])
    touch(h / "Downloads", ["setup_installer.exe", "report_q3.pdf"])
    set_safe_browsing(h, True)
    add_extensions(h, fake_ext_ids(2))


def s_files_highrisk(h):
    touch(h / "Desktop", ["passwords.txt", "passport_scan.pdf", "bank_statement.pdf", "salary_2025.xlsx"])
    touch(h / "Downloads", ["invoice_1042.pdf", "old_backup.zip"])


def s_files_precision(h):
    # Decoys: keywords appear only inside longer unrelated words, or with a
    # non-document extension.
    touch(h / "Desktop", ["video_tutorial.mp4", "taxi_receipt.jpg", "cvs_pharmacy.txt",
                          "android_photo.png", "embankment_walk.jpg", "bypass_valve.txt"])
    touch(h / "Downloads", ["banking_app_setup.exe", "idle_game.exe"])


def s_files_recall(h):
    touch(h / "Desktop", ["passportscan.pdf"])


def s_files_clutter(h):
    touch(h / "Desktop", ["note_%03d.txt" % i for i in range(101)])


def s_browser_sb(h):
    set_safe_browsing(h, False)


def s_browser_ext7(h):
    set_safe_browsing(h, True)
    add_extensions(h, fake_ext_ids(7))


def s_browser_ext8(h):
    set_safe_browsing(h, True)
    add_extensions(h, fake_ext_ids(8))


def s_pass_highrisk(h):
    login_db(h, [
        ("http://old-forum.example/login", "alice", RECENT, 0),
        ("https://shop-a.example/", "anton", RECENT, 0),
        ("https://shop-b.example/", "anton", RECENT, 0),
        ("https://shop-c.example/", "anton", RECENT, 0),
        ("https://legacy.example/", "legacy_user", OLD, 0),
    ])


def s_pass_reuse2(h):
    login_db(h, [
        ("https://site-a.example/", "anton", RECENT, 0),
        ("https://site-b.example/", "anton", RECENT, 0),
    ])


def s_pass_reuse3(h):
    login_db(h, [
        ("https://site-a.example/", "anton", RECENT, 0),
        ("https://site-b.example/", "anton", RECENT, 0),
        ("https://site-c.example/", "anton", RECENT, 0),
    ])


# ---- v3 regression scenarios ----
def s_files_localized(h):
    touch(h / "Desktop", ["slaptažodžiai.txt", "паспорт.pdf", "sąskaita_faktūra.pdf"])


def s_files_localized_inflected(h):
    # Inflected Lithuanian/Russian forms, as people actually name files.
    touch(h / "Desktop", ["Paso_kopija.pdf", "Darbo_sutarties_kopija.pdf"])
    touch(h / "Downloads", ["выписки.pdf", "slaptažodžių_sąrašas.txt"])


def s_pass_same_site_paths(h):
    # Same user name on three paths of ONE site must not count as reuse.
    login_db(h, [
        ("https://site-a.example/login", "anton", RECENT, 0),
        ("https://site-a.example/account", "anton", RECENT, 0),
        ("https://site-a.example/admin", "anton", RECENT, 0),
    ])


def s_pass_never_save(h):
    # 'Never save' entries carry no credential and must be ignored.
    login_db(h, [
        ("http://blocked-a.example/", "", RECENT, 1),
        ("http://blocked-b.example/", "", RECENT, 1),
    ])


def s_pass_pm_extension(h):
    set_safe_browsing(h, True)
    add_extensions(h, ["nngceckbapebfimnlniiiahkandclblb"])  # Bitwarden
    login_db(h, [("https://site-a.example/", "anton", RECENT, 0)])


SCENARIOS = [
    # name, seeder, domains compared, expected finding ids, v3-only
    ("hardened", s_hardened, ["File Organization", "Browser Security"], [], False),
    ("files_highrisk", s_files_highrisk, ["File Organization"],
     ["ERR_FILE_PLAINTEXT_CRED", "WARN_FILE_SENSITIVE_DESKTOP", "WARN_FILE_SENSITIVE_DOWNLOADS",
      "WARN_FILE_ARCHIVES"], False),
    ("files_precision", s_files_precision, ["File Organization"], [], False),
    ("files_recall", s_files_recall, ["File Organization"], ["WARN_FILE_SENSITIVE_DESKTOP"], False),
    ("files_clutter", s_files_clutter, ["File Organization"], ["WARN_FILE_CLUTTER"], False),
    ("browser_sb", s_browser_sb, ["Browser Security"], ["ERR_BROWSER_SB_OFF"], False),
    ("browser_ext7", s_browser_ext7, ["Browser Security"], [], False),
    ("browser_ext8", s_browser_ext8, ["Browser Security"], ["WARN_BROWSER_EXT_BLOAT"], False),
    ("pass_highrisk", s_pass_highrisk, ["Password Management"],
     ["ERR_PASS_INSECURE_TRANSIT", "WARN_PASS_REUSE", "WARN_PASS_STALE", "WARN_BROWSER_VAULT_ONLY",
      "WARN_NO_PASSWORD_MANAGER"], False),
    ("pass_reuse2", s_pass_reuse2, ["Password Management"],
     ["WARN_BROWSER_VAULT_ONLY", "WARN_NO_PASSWORD_MANAGER"], False),
    ("pass_reuse3", s_pass_reuse3, ["Password Management"],
     ["WARN_PASS_REUSE", "WARN_BROWSER_VAULT_ONLY", "WARN_NO_PASSWORD_MANAGER"], False),
    ("files_localized", s_files_localized, ["File Organization"],
     ["ERR_FILE_PLAINTEXT_CRED", "WARN_FILE_SENSITIVE_DESKTOP"], True),
    ("files_localized_inflected", s_files_localized_inflected, ["File Organization"],
     ["ERR_FILE_PLAINTEXT_CRED", "WARN_FILE_SENSITIVE_DESKTOP", "WARN_FILE_SENSITIVE_DOWNLOADS"], True),
    ("pass_same_site_paths", s_pass_same_site_paths, ["Password Management"],
     ["WARN_BROWSER_VAULT_ONLY", "WARN_NO_PASSWORD_MANAGER"], True),
    ("pass_never_save", s_pass_never_save, ["Password Management"],
     ["WARN_NO_PASSWORD_MANAGER"], True),
    ("pass_pm_extension", s_pass_pm_extension, ["Password Management"], [], True),
]
