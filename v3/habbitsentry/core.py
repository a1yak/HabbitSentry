"""
HabbitSentry scanning engine (v3).

Local-only, standard-library-only extraction of behavioural security features,
followed by the interpretable rule baseline described in MRW2 Chapter 2, a fuzzy
user level per domain (levels.py) and a ranked upskilling plan (plan.py).

Privacy rules enforced here:
  * password values are never selected or read;
  * user names, web origins and file names are only held in memory while
    features are computed and are never written to any output;
  * outputs contain counts, flags and derived findings only;
  * file contents are opened only with the user's separate agreement (check_contents).
    The text is discarded after each file, and the names of the files found stay in
    memory (Scanner.content_matches) to be shown on the screen.
"""

import json
import os
import platform
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import time
import unicodedata
from datetime import datetime, timezone
from pathlib import Path
from typing import NamedTuple
from urllib.parse import urlsplit

from . import config, contents, gliner_detector
from .detectors import CREDENTIAL, DETECTORS, PERSONAL
from .levels import infer_levels
from .plan import SEVERITY_IMPACT, build_plan

UNKNOWN = None  # tri-state: True / False / None (= unknown, not collected)

DOMAINS = [
    "OS & Device Posture",
    "Browser Security",
    "File Organization",
    "Password Management",
]

# Thresholds (kept identical to the validated v2.0 rule base).
SCREEN_LOCK_MAX_SECONDS = 900          # CIS: machine inactivity limit <= 900 s
EXTENSION_BLOAT_THRESHOLD = 8          # cumulative across profiles
DESKTOP_CLUTTER_THRESHOLD = 100        # rule fires when count > 100
REUSE_MIN_SITES = 3                    # same user name on >= 3 distinct hosts
STALE_BEFORE = datetime(2022, 1, 1, tzinfo=timezone.utc)

# WebKit/Chromium timestamps: microseconds since 1601-01-01 UTC.
_WEBKIT_EPOCH_OFFSET_S = 11644473600
STALE_BEFORE_WEBKIT = int((STALE_BEFORE.timestamp() + _WEBKIT_EPOCH_OFFSET_S) * 1_000_000)
STALE_BEFORE_MS = int(STALE_BEFORE.timestamp() * 1000)

# --------------------------------------------------------------------------
# Keyword sets (English + Lithuanian + Russian). Matching is done on
# accent-stripped, lower-cased tokens; see classify_filename().
# --------------------------------------------------------------------------
# Three kinds of keyword per category:
#   *_KEYWORDS  English words: whole token, or prefix/suffix of a concatenated token
#               when the keyword has 4+ letters ('passportscan', 'swedbank').
#   *_STEMS     Lithuanian/Russian stems: prefix of a token only, so every inflected
#               form matches ('sutart' -> sutartis, sutarties, sutarti).
#   *_WHOLE     short inflected forms that are only safe as whole tokens
#               ('paso' but not 'pasaka'; 'банк' but not 'банкет').
SENSITIVE_KEYWORDS = {
    "passport", "passports", "bank", "salary", "salaries", "invoice", "contract", "tax", "id",
    "identity", "cv", "resume", "payslip", "statement",
}
SENSITIVE_STEMS = {
    # Lithuanian
    "tapatyb", "saskait", "sutart", "atlyginim", "mokesc", "deklaracij", "isras",
    # Russian
    "паспорт", "зарплат", "договор", "налог", "выписк", "резюме", "банков",
}
SENSITIVE_WHOLE = {
    "pasas", "paso", "pasa", "pase", "pasu",
    "банк", "банка", "банке", "банку", "счет", "счета", "счете", "счету", "счетом",
}
CREDENTIAL_KEYWORDS = {
    "password", "passwords", "passwd", "pwd", "credential", "credentials",
    "login", "logins", "accounts", "wallet", "secret", "secrets", "seedphrase",
    "mnemonic",
}
CREDENTIAL_STEMS = {
    "slaptazod", "prisijungim",   # Lithuanian
    "парол", "логин",             # Russian
}
CREDENTIAL_WHOLE = set()
# Keywords shorter than this are only matched as whole tokens.
MIN_AFFIX_KEYWORD_LEN = 4

DOCUMENT_EXTENSIONS = {
    ".pdf", ".doc", ".docx", ".odt", ".rtf", ".txt", ".md", ".csv", ".xls", ".xlsx",
    ".ods", ".json", ".xml", ".jpg", ".jpeg", ".png", ".heic", ".tif", ".tiff", ".bmp",
}
PLAINTEXT_EXTENSIONS = {
    ".txt", ".md", ".csv", ".xls", ".xlsx", ".ods", ".doc", ".docx", ".odt", ".rtf",
    ".json", ".xml",
}
ARCHIVE_EXTENSIONS = {".zip", ".rar", ".tar", ".gz", ".7z", ".tgz", ".bz2", ".xz"}

# Password-manager browser extensions (Chromium store IDs / Firefox add-on IDs).
PM_CHROMIUM_EXTENSIONS = {
    "nngceckbapebfimnlniiiahkandclblb": "Bitwarden",
    "aeblfdkhhhdcdjpifhhbdiojplfjncoa": "1Password",
    "hdokiejnpimakedhajhdlcegeplioahd": "LastPass",
    "fdjamakpfbbddfjaooikfcpapjohcfmg": "Dashlane",
    "oboonakemofpalcgghocfoadofidjkkk": "KeePassXC-Browser",
    "ghmbeldphafepmbegfdlkpapadhbakde": "Proton Pass",
}
PM_FIREFOX_EXTENSIONS = {
    "{446900e4-71c2-419f-a6a7-df9c091e268b}": "Bitwarden",
    "{d634138d-c276-4fc8-924b-40a0ea21d284}": "1Password",
}

# --------------------------------------------------------------------------
# Rule catalogue: id -> (domain, severity, competency gap, remediation)
# --------------------------------------------------------------------------
RULES = {
    "ERR_OS_FW_DISABLED": ("OS & Device Posture", "CRITICAL", "Infrastructure Hardening",
                           "Enable the system firewall to block unsolicited inbound connections."),
    "ERR_OS_DISK_UNENCRYPTED": ("OS & Device Posture", "HIGH", "Data Protection Basics",
                                "Enable full-disk encryption to protect data if the device is lost or stolen."),
    "WARN_OS_SCREEN_TIMEOUT": ("OS & Device Posture", "MEDIUM", "Physical Environment Security",
                               "Set the screen to lock automatically within 300 seconds (5 minutes)."),
    "ERR_BROWSER_SB_OFF": ("Browser Security", "HIGH", "Secure Web Browsing",
                           "Re-enable phishing and malware filtering in every browser profile."),
    "WARN_BROWSER_EXT_BLOAT": ("Browser Security", "LOW", "Attack Surface Minimization",
                               "Remove unused browser extensions to limit the permissions granted to third parties."),
    "ERR_FILE_PLAINTEXT_CRED": ("File Organization", "CRITICAL", "Credential Management Hygiene",
                                "Delete plaintext credential files and move secrets into a password manager."),
    "WARN_FILE_SENSITIVE_DESKTOP": ("File Organization", "HIGH", "Secure Data Storage",
                                    "Move sensitive documents into a protected, encrypted location."),
    "WARN_FILE_SENSITIVE_DOWNLOADS": ("File Organization", "MEDIUM", "Secure Data Storage",
                                      "Relocate downloaded sensitive files and clear the Downloads folder regularly."),
    "WARN_FILE_ARCHIVES": ("File Organization", "LOW", "Data Lifecycle Management",
                           "Remove or encrypt stale archives to limit accidental data exposure."),
    "WARN_FILE_CLUTTER": ("File Organization", "LOW", "Data Lifecycle Management",
                          "Organise files into dedicated folders to reduce accidental exposure."),
    "ERR_PASS_INSECURE_TRANSIT": ("Password Management", "CRITICAL", "Secure Authentication Transport",
                                  "Update or delete credentials tied to non-HTTPS sites; they transmit in cleartext."),
    "WARN_PASS_REUSE": ("Password Management", "HIGH", "Credential Vaulting & Reuse",
                        "Use unique credentials per site to resist automated credential-stuffing attacks."),
    "WARN_PASS_STALE": ("Password Management", "LOW", "Credential Lifecycle",
                        "Review and rotate long-unchanged passwords, especially for important accounts."),
    "WARN_BROWSER_VAULT_ONLY": ("Password Management", "LOW", "Password Management",
                                "Move credentials into a dedicated password manager for stronger protection."),
    "WARN_NO_PASSWORD_MANAGER": ("Password Management", "MEDIUM", "Password Management",
                                 "Adopt Bitwarden, KeePassXC, or 1Password instead of storing credentials manually."),
}

# Findings of the optional content check. Each has the severity and the competency gap of
# the file-name rule it extends. They do not change the fixed-weight score, which would
# otherwise depend on whether the user agreed to the check; they do enter the user level
# and the upskilling plan.
CONTENT_RULES = {
    "ERR_FILE_CONTENT_CRED": ("File Organization", "CRITICAL", "Credential Management Hygiene",
                              "Move the login details in these files into a password manager and delete them from the files."),
    "WARN_FILE_CONTENT_SENSITIVE_DESKTOP": ("File Organization", "HIGH", "Secure Data Storage",
                                            "Move the files with personal numbers from the Desktop into an encrypted location."),
    "WARN_FILE_CONTENT_SENSITIVE_DOWNLOADS": ("File Organization", "MEDIUM", "Secure Data Storage",
                                              "Move the files with personal numbers out of Downloads, or delete them."),
}


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------
def _normalise(text):
    """Lower-case and strip diacritics (slaptažodis -> slaptazodis, счёт -> счет)."""
    decomposed = unicodedata.normalize("NFKD", text.lower())
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch))


_CAMEL_SPLIT = re.compile(r"(?<=[a-z])(?=[A-Z])|(?<=[A-Za-z])(?=\d)|(?<=\d)(?=[A-Za-z])")
_NON_ALNUM = re.compile(r"[^\w]+|_+", re.UNICODE)


def tokenize_filename(stem):
    parts = []
    for chunk in _NON_ALNUM.split(stem):
        if not chunk:
            continue
        for piece in _CAMEL_SPLIT.split(chunk):
            if piece:
                parts.append(_normalise(piece))
    return parts


_NORM_SENSITIVE = {_normalise(k) for k in SENSITIVE_KEYWORDS}
_NORM_CREDENTIAL = {_normalise(k) for k in CREDENTIAL_KEYWORDS}
_STEM_SENSITIVE = {_normalise(k) for k in SENSITIVE_STEMS}
_STEM_CREDENTIAL = {_normalise(k) for k in CREDENTIAL_STEMS}
_WHOLE_SENSITIVE = {_normalise(k) for k in SENSITIVE_WHOLE}
_WHOLE_CREDENTIAL = {_normalise(k) for k in CREDENTIAL_WHOLE}


def _token_matches(token, keywords):
    """English keywords: whole token, or prefix/suffix of a concatenated token for
    keywords of 4+ letters. 'passportscan' and 'scanpassport' match 'passport';
    'video' does not match 'id'; 'embankment' does not match 'bank'."""
    if token in keywords:
        return True
    for kw in keywords:
        if len(kw) >= MIN_AFFIX_KEYWORD_LEN and len(token) > len(kw):
            if token.startswith(kw) or token.endswith(kw):
                return True
    return False


def _token_matches_stem(token, stems, whole):
    """Lithuanian/Russian: inflected forms via stem prefix, short forms whole-token only."""
    if token in whole:
        return True
    return any(token.startswith(stem) for stem in stems)


def _is_sensitive_token(t):
    return _token_matches(t, _NORM_SENSITIVE) or _token_matches_stem(t, _STEM_SENSITIVE, _WHOLE_SENSITIVE)


def _is_credential_token(t):
    return _token_matches(t, _NORM_CREDENTIAL) or _token_matches_stem(t, _STEM_CREDENTIAL, _WHOLE_CREDENTIAL)


def classify_filename(name):
    """Return (is_sensitive, is_credential_file, is_archive) for a file name."""
    lower = name.lower()
    ext = ""
    for arch in (".tar.gz", ".tar.bz2", ".tar.xz"):
        if lower.endswith(arch):
            ext = ".gz"
            break
    if not ext:
        ext = Path(lower).suffix
    stem = name[: len(name) - len(Path(name).suffix)] if Path(name).suffix else name
    tokens = tokenize_filename(stem)
    is_archive = ext in ARCHIVE_EXTENSIONS
    is_sensitive = ext in DOCUMENT_EXTENSIONS and any(_is_sensitive_token(t) for t in tokens)
    is_credential = ext in PLAINTEXT_EXTENSIONS and any(_is_credential_token(t) for t in tokens)
    return is_sensitive, is_credential, is_archive


def _run(cmd, timeout=15):
    """Run a command without a console window; return stdout text or None."""
    kwargs = {"capture_output": True, "text": True, "errors": "ignore", "timeout": timeout}
    if os.name == "nt":
        kwargs["creationflags"] = 0x08000000  # CREATE_NO_WINDOW
    try:
        proc = subprocess.run(cmd, **kwargs)
        return proc.stdout
    except (OSError, subprocess.SubprocessError):
        return None


def _powershell(script, timeout=20):
    return _run(["powershell", "-NoProfile", "-NonInteractive", "-Command", script], timeout=timeout)


def is_elevated():
    try:
        if os.name == "nt":
            import ctypes
            return bool(ctypes.windll.shell32.IsUserAnAdmin())
        return os.geteuid() == 0
    except Exception:
        return False


def ratio(value, low, high):
    """Normalised 0..1 score used for ratio-based scoring (MRW2 Section 2.6)."""
    if value is None:
        return None
    if value <= low:
        return 0.0
    if value >= high:
        return 1.0
    return round((value - low) / (high - low), 3)


# --------------------------------------------------------------------------
# Scanner
# --------------------------------------------------------------------------
class ContentMatch(NamedTuple):
    """A file found by the optional content check."""
    folder: str
    name: str
    path: str
    kinds: frozenset


def _size(path):
    try:
        return os.path.getsize(path)
    except OSError:
        return 0


def content_counts(matches, answers=None):
    """Counts of the content check. answers: {match: True (confirmed by the user), False
    (rejected) or None (not sure)}; without answers nobody has looked at the files and all
    of them count. A file whose name is already a finding is not counted again in the last
    three counters, which lead to findings."""
    reviewed = answers is not None
    counts = {
        "content_flagged_files_count": len(matches),
        "content_confirmed_files_count": sum(v is True for v in answers.values()) if reviewed else None,
        "content_rejected_files_count": sum(v is False for v in answers.values()) if reviewed else None,
        "content_credential_files_count": 0,
        "content_sensitive_files_desktop_count": 0,
        "content_sensitive_files_downloads_count": 0,
    }
    for m in matches:
        if reviewed and answers.get(m) is not True:
            continue
        sensitive_name, credential_name, _ = classify_filename(m.name)
        if CREDENTIAL in m.kinds and not credential_name:
            counts["content_credential_files_count"] += 1
        # as in the file-name check, documents count on the Desktop and in Downloads only
        if PERSONAL in m.kinds and not sensitive_name and m.folder != "Documents":
            counts["content_sensitive_files_%s_count" % m.folder.lower()] += 1
    return counts


class Scanner:
    def __init__(self, home_override=None, progress=None, check_contents=None):
        self.os_type = platform.system()  # 'Windows', 'Linux', 'Darwin'
        self.test_mode = home_override is not None
        self.home = Path(home_override) if home_override else Path.home()
        self.progress = progress or (lambda step, total, label: None)
        self.uncollected = []
        self.diagnostics = {}
        self.check_contents = check_contents      # name of a detector, only with the user's separate agreement
        self.content_matches = []                 # ContentMatch items: for the screen, never saved

    # ---------------- user folders ----------------
    def user_folders(self):
        """Desktop/Downloads/Documents, following OneDrive or XDG redirection."""
        folders = {
            "Desktop": self.home / "Desktop",
            "Downloads": self.home / "Downloads",
            "Documents": self.home / "Documents",
        }
        if self.test_mode:
            return folders
        if self.os_type == "Windows":
            try:
                import winreg
                key = winreg.OpenKey(
                    winreg.HKEY_CURRENT_USER,
                    r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders",
                )
                names = {
                    "Desktop": "Desktop",
                    "Documents": "Personal",
                    "Downloads": "{374DE290-123F-4565-9164-39C4925E467B}",
                }
                for label, value_name in names.items():
                    try:
                        raw, _ = winreg.QueryValueEx(key, value_name)
                        folders[label] = Path(os.path.expandvars(raw))
                    except OSError:
                        pass
                winreg.CloseKey(key)
            except Exception:
                pass
        elif self.os_type == "Linux":
            cfg = self.home / ".config" / "user-dirs.dirs"
            mapping = {"XDG_DESKTOP_DIR": "Desktop", "XDG_DOWNLOAD_DIR": "Downloads",
                       "XDG_DOCUMENTS_DIR": "Documents"}
            try:
                for line in cfg.read_text(encoding="utf-8", errors="ignore").splitlines():
                    m = re.match(r'\s*(XDG_\w+_DIR)\s*=\s*"(.*)"', line)
                    if m and m.group(1) in mapping:
                        val = m.group(2).replace("$HOME", str(self.home))
                        folders[mapping[m.group(1)]] = Path(val)
            except OSError:
                pass
        self.diagnostics["user_folders_redirected"] = {
            k: (str(v) != str(self.home / k)) for k, v in folders.items()
        }
        return folders

    # ---------------- 1. OS & device posture ----------------
    def extract_os_posture(self):
        posture = {
            "firewall_enabled": UNKNOWN,
            "disk_encryption_enabled": UNKNOWN,
            "screen_lock_timeout_seconds": -1,
        }
        try:
            if self.os_type == "Windows":
                posture["firewall_enabled"] = self._win_firewall()
                posture["disk_encryption_enabled"] = self._win_bitlocker()
                posture["screen_lock_timeout_seconds"] = self._win_lock_timeout()
            elif self.os_type == "Linux":
                posture["firewall_enabled"] = self._linux_firewall()
                posture["disk_encryption_enabled"] = self._linux_luks()
                posture["screen_lock_timeout_seconds"] = self._linux_lock_timeout()
        except Exception as exc:  # never crash a participant's scan
            self.diagnostics["os_posture_error"] = repr(exc)

        if posture["firewall_enabled"] is UNKNOWN:
            self.uncollected.append("firewall_state")
        if posture["disk_encryption_enabled"] is UNKNOWN:
            self.uncollected.append("disk_encryption")
        if posture["screen_lock_timeout_seconds"] == -1:
            self.uncollected.append("screen_lock_timeout")
        return posture

    def _win_firewall(self):
        """Locale-independent: read profile EnableFirewall from the registry
        (Group Policy value wins). Third-party firewalls registered in Windows
        Security Center count as enabled."""
        import winreg
        profiles = ["DomainProfile", "StandardProfile", "PublicProfile"]
        states = []
        for prof in profiles:
            value = None
            for root_path in (
                "SOFTWARE\\Policies\\Microsoft\\WindowsFirewall\\" + prof,
                "SYSTEM\\CurrentControlSet\\Services\\SharedAccess\\Parameters\\FirewallPolicy\\" + prof,
            ):
                try:
                    key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, root_path)
                    v, _ = winreg.QueryValueEx(key, "EnableFirewall")
                    winreg.CloseKey(key)
                    value = int(v)
                    break
                except OSError:
                    continue
            states.append(value)
        self.diagnostics["windows_firewall_profiles"] = dict(zip(profiles, states))
        if all(s == 1 for s in states):
            return True
        third_party = self._win_third_party_firewall()
        if third_party:
            self.diagnostics["firewall_source"] = "third-party (Security Center)"
            return True
        if any(s is None for s in states):
            return UNKNOWN
        return False

    def _win_third_party_firewall(self):
        out = _powershell(
            "Get-CimInstance -Namespace root/SecurityCenter2 -ClassName FirewallProduct "
            "-ErrorAction SilentlyContinue | ForEach-Object { $_.productState }"
        )
        if not out:
            return False
        for line in out.split():
            try:
                state = int(line.strip())
            except ValueError:
                continue
            if ((state >> 8) & 0xFF) in (0x10, 0x11):  # product enabled
                return True
        return False

    def _win_bitlocker(self):
        """Non-admin probe via the Shell 'BitLockerProtection' volume property;
        falls back to Get-BitLockerVolume when elevated."""
        drive = os.environ.get("SystemDrive", "C:")
        out = _powershell(
            "(New-Object -ComObject Shell.Application).NameSpace('%s').Self."
            "ExtendedProperty('System.Volume.BitLockerProtection')" % drive
        )
        self.diagnostics["bitlocker_shell_property"] = (out or "").strip()
        if out and out.strip().isdigit():
            code = int(out.strip())
            # 1 = on, 3 = encryption in progress, 6 = on (locked)
            # 0 = not encryptable, 2 = off, 4 = decrypting, 5 = suspended, 8 = waiting for activation
            if code in (1, 3, 6):
                return True
            if code in (0, 2, 4, 5, 8):
                return False
        if is_elevated():
            # ProtectionStatus is an enum; PowerShell prints its English name
            # ('On'/'Off') regardless of the Windows display language.
            out = _powershell("(Get-BitLockerVolume -MountPoint '%s').ProtectionStatus" % drive)
            self.diagnostics["bitlocker_ps_status"] = (out or "").strip()
            if out and out.strip() in ("On", "Off"):
                self.diagnostics["bitlocker_source"] = "Get-BitLockerVolume"
                return out.strip() == "On"
        return UNKNOWN

    def _win_lock_timeout(self):
        """Effective automatic-lock timeout: the shortest of (secure screen saver,
        machine inactivity limit, sleep timeout on AC). 0 = never locks."""
        import winreg
        candidates = {}

        def read(hive, path, name):
            try:
                key = winreg.OpenKey(hive, path)
                v, _ = winreg.QueryValueEx(key, name)
                winreg.CloseKey(key)
                return v
            except OSError:
                return None

        desk_policy = r"Software\Policies\Microsoft\Windows\Control Panel\Desktop"
        desk = r"Control Panel\Desktop"
        active = read(winreg.HKEY_CURRENT_USER, desk_policy, "ScreenSaveActive") or \
            read(winreg.HKEY_CURRENT_USER, desk, "ScreenSaveActive")
        secure = read(winreg.HKEY_CURRENT_USER, desk_policy, "ScreenSaverIsSecure") or \
            read(winreg.HKEY_CURRENT_USER, desk, "ScreenSaverIsSecure")
        timeout = read(winreg.HKEY_CURRENT_USER, desk_policy, "ScreenSaveTimeOut") or \
            read(winreg.HKEY_CURRENT_USER, desk, "ScreenSaveTimeOut")
        if str(active) == "1" and str(secure) == "1" and timeout is not None:
            try:
                candidates["secure_screensaver"] = int(timeout)
            except ValueError:
                pass

        inactivity = read(winreg.HKEY_LOCAL_MACHINE,
                          r"SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System",
                          "InactivityTimeoutSecs")
        if inactivity:
            candidates["machine_inactivity_limit"] = int(inactivity)

        out = _run(["powercfg", "/query", "SCHEME_CURRENT", "SUB_SLEEP", "STANDBYIDLE"])
        if out:
            hexes = re.findall(r"0x[0-9a-fA-F]+", out)
            if len(hexes) >= 2:
                candidates["sleep_ac"] = int(hexes[-2], 16)

        self.diagnostics["lock_timeout_candidates"] = candidates
        if not candidates:
            return -1
        positive = [v for v in candidates.values() if v > 0]
        return min(positive) if positive else 0

    def _linux_firewall(self):
        conf = Path("/etc/ufw/ufw.conf")
        if conf.exists():
            try:
                text = conf.read_text(errors="ignore")
                if re.search(r"^\s*ENABLED\s*=\s*yes", text, re.M | re.I):
                    return True
            except OSError:
                pass
        out = _run(["systemctl", "is-active", "firewalld"])
        if out and out.strip() == "active":
            return True
        if conf.exists():
            return False
        return UNKNOWN

    def _linux_luks(self):
        out = _run(["lsblk", "-o", "FSTYPE"])
        if out is None:
            return UNKNOWN
        return "crypto_LUKS" in out

    def _linux_lock_timeout(self):
        out = _run(["gsettings", "get", "org.gnome.desktop.session", "idle-delay"])
        lock = _run(["gsettings", "get", "org.gnome.desktop.screensaver", "lock-enabled"])
        if out:
            m = re.search(r"(\d+)\s*$", out.strip())  # 'uint32 300' -> 300
            if m:
                if lock and lock.strip() == "false":
                    return 0
                return int(m.group(1))
        kde = self.home / ".config" / "kscreenlockerrc"
        if kde.exists():
            text = kde.read_text(errors="ignore")
            if re.search(r"^Autolock\s*=\s*false", text, re.M):
                return 0
            m = re.search(r"^Timeout\s*=\s*(\d+)", text, re.M)
            return int(m.group(1)) * 60 if m else 300  # KDE default 5 min
        return -1

    # ---------------- 2. Browser security ----------------
    def browser_roots(self):
        h = self.home
        if self.os_type == "Windows":
            local = h / "AppData" / "Local"
            roaming = h / "AppData" / "Roaming"
            return {
                "Google Chrome": ("chromium", local / "Google/Chrome/User Data"),
                "Microsoft Edge": ("chromium", local / "Microsoft/Edge/User Data"),
                "Brave Browser": ("chromium", local / "BraveSoftware/Brave-Browser/User Data"),
                "Vivaldi": ("chromium", local / "Vivaldi/User Data"),
                "Mozilla Firefox": ("firefox", roaming / "Mozilla/Firefox/Profiles"),
            }
        if self.os_type == "Darwin":
            sup = h / "Library" / "Application Support"
            return {
                "Google Chrome": ("chromium", sup / "Google/Chrome"),
                "Microsoft Edge": ("chromium", sup / "Microsoft Edge"),
                "Brave Browser": ("chromium", sup / "BraveSoftware/Brave-Browser"),
                "Mozilla Firefox": ("firefox", sup / "Firefox/Profiles"),
            }
        cfg = h / ".config"
        return {
            "Google Chrome": ("chromium", cfg / "google-chrome"),
            "Chromium": ("chromium", cfg / "chromium"),
            "Chromium (snap)": ("chromium", h / "snap/chromium/common/chromium"),
            "Brave Browser": ("chromium", cfg / "BraveSoftware/Brave-Browser"),
            "Microsoft Edge": ("chromium", cfg / "microsoft-edge"),
            "Mozilla Firefox": ("firefox", h / ".mozilla/firefox"),
            "Mozilla Firefox (snap)": ("firefox", h / "snap/firefox/common/.mozilla/firefox"),
        }

    _CHROMIUM_PROFILE = re.compile(r"^(Default|Profile \d+)$")

    def iter_profiles(self):
        """Yield (browser_name, engine, profile_dir)."""
        for name, (engine, root) in self.browser_roots().items():
            if not root.is_dir():
                continue
            try:
                entries = sorted(os.listdir(root))
            except OSError:
                continue
            for folder in entries:
                p = root / folder
                if not p.is_dir():
                    continue
                if engine == "chromium" and self._CHROMIUM_PROFILE.match(folder):
                    yield name, engine, p
                elif engine == "firefox" and (p / "prefs.js").exists():
                    yield name, engine, p

    def extract_browser_metrics(self):
        metrics = {
            "browsers_detected": [],
            "browser_profiles_count": 0,
            "safe_browsing_disabled_profiles_count": 0,
            "total_extensions_discovered": 0,
        }
        pm_from_extensions = set()
        for name, engine, prof in self.iter_profiles():
            metrics["browser_profiles_count"] += 1
            if name not in metrics["browsers_detected"]:
                metrics["browsers_detected"].append(name)
            if engine == "chromium":
                try:
                    data = json.loads((prof / "Preferences").read_text(encoding="utf-8", errors="ignore"))
                    if not data.get("safebrowsing", {}).get("enabled", True):
                        metrics["safe_browsing_disabled_profiles_count"] += 1
                except (OSError, ValueError):
                    pass
                ext_dir = prof / "Extensions"
                if ext_dir.is_dir():
                    try:
                        exts = [d for d in os.listdir(ext_dir) if (ext_dir / d).is_dir() and d != "Temp"]
                    except OSError:
                        exts = []
                    metrics["total_extensions_discovered"] += len(exts)
                    for ext_id in exts:
                        if ext_id in PM_CHROMIUM_EXTENSIONS:
                            pm_from_extensions.add(PM_CHROMIUM_EXTENSIONS[ext_id])
            else:
                try:
                    prefs = (prof / "prefs.js").read_text(encoding="utf-8", errors="ignore")
                    if re.search(r'user_pref\("browser\.safebrowsing\.(phishing|malware)\.enabled",\s*false\)', prefs):
                        metrics["safe_browsing_disabled_profiles_count"] += 1
                except OSError:
                    pass
                ext_dir = prof / "extensions"
                if ext_dir.is_dir():
                    try:
                        exts = os.listdir(ext_dir)
                    except OSError:
                        exts = []
                    metrics["total_extensions_discovered"] += len(exts)
                    for ext in exts:
                        ext_id = ext[:-4] if ext.endswith(".xpi") else ext
                        if ext_id in PM_FIREFOX_EXTENSIONS:
                            pm_from_extensions.add(PM_FIREFOX_EXTENSIONS[ext_id])
        self._pm_extensions = sorted(pm_from_extensions)
        return metrics

    # ---------------- 3. File organisation ----------------
    def extract_file_indicators(self):
        ind = {
            "plaintext_credential_files_count": 0,
            "sensitive_files_desktop_count": 0,
            "sensitive_files_downloads_count": 0,
            "unencrypted_archives_count": 0,
            "desktop_file_count": 0,
            "downloads_file_count": 0,
            "documents_file_count": 0,
        }
        for label, folder in self.user_folders().items():
            if not folder.is_dir():
                continue
            try:
                entries = os.listdir(folder)
            except OSError:
                continue
            for item in entries:
                try:
                    if not (folder / item).is_file():
                        continue
                except OSError:
                    continue
                ind[label.lower() + "_file_count"] += 1
                sensitive, credential, archive = classify_filename(item)
                if credential:
                    ind["plaintext_credential_files_count"] += 1
                if sensitive and label == "Desktop":
                    ind["sensitive_files_desktop_count"] += 1
                if sensitive and label == "Downloads":
                    ind["sensitive_files_downloads_count"] += 1
                if archive and label in ("Desktop", "Downloads"):
                    ind["unencrypted_archives_count"] += 1
        return ind

    def extract_content_indicators(self, tick=lambda done, total: None):
        """Optional content check of the files that the file-name check looks at."""
        self.content_matches = []
        checked = not_checked = 0
        files = []
        for label, folder in self.user_folders().items():
            try:
                files += [(label, e.name, e.path) for e in sorted(os.scandir(folder), key=lambda e: e.name)
                          if contents.file_format(e.name) and e.is_file()]
            except OSError:
                continue
        detect = DETECTORS[self.check_contents]
        deadline = time.monotonic() + config.CONTENT_TIME_LIMIT_SECONDS[self.check_contents]
        if self.check_contents == config.THOROUGH_DETECTOR:
            # It can take seconds for a file: the small ones first, so that the time is enough for most files.
            files.sort(key=lambda f: _size(f[2]))

            def detect(text):
                return gliner_detector.detect(text, stop=lambda: time.monotonic() > deadline)
        for i, (label, name, path) in enumerate(files):
            tick(i, len(files))
            text = contents.read_text(path) if time.monotonic() < deadline else None
            kinds = None if text is None else detect(text)
            if kinds is None:
                not_checked += 1
                continue
            checked += 1
            if kinds:
                self.content_matches.append(ContentMatch(label, name, path, frozenset(kinds)))
        gliner_detector.unload()
        self.content_matches.sort(key=lambda m: (m.folder, m.name))
        return {"content_files_checked_count": checked, "content_files_not_checked_count": not_checked}

    # ---------------- 4. Passwords & credential store ----------------
    def extract_password_indicators(self):
        ind = {
            "browser_credential_store_detected": False,
            "total_saved_passwords": 0,
            "insecure_http_passwords_count": 0,
            "stale_passwords_count": 0,
            "reused_usernames_count": 0,
        }
        user_hosts = {}
        for name, engine, prof in self.iter_profiles():
            if engine == "chromium":
                for db_name in ("Login Data", "Login Data For Account"):
                    db = prof / db_name
                    if db.exists():
                        rows = self._read_chromium_logins(db)
                        if rows is None:
                            continue
                        ind["browser_credential_store_detected"] = True
                        for origin, user, created, modified in rows:
                            self._count_login(ind, user_hosts, origin, user,
                                              (modified or created), webkit=True)
            else:
                lj = prof / "logins.json"
                if lj.exists():
                    try:
                        data = json.loads(lj.read_text(encoding="utf-8", errors="ignore"))
                    except (OSError, ValueError):
                        continue
                    ind["browser_credential_store_detected"] = True
                    for entry in data.get("logins", []):
                        # Firefox encrypts user names, so reuse cannot be derived.
                        changed = entry.get("timePasswordChanged") or entry.get("timeCreated") or 0
                        self._count_login(ind, user_hosts, entry.get("hostname", ""), None,
                                          changed, webkit=False)
        ind["reused_usernames_count"] = sum(1 for hosts in user_hosts.values()
                                            if len(hosts) >= REUSE_MIN_SITES)
        user_hosts.clear()  # discard identifiers immediately
        return ind

    @staticmethod
    def _count_login(ind, user_hosts, origin, user, timestamp, webkit):
        ind["total_saved_passwords"] += 1
        origin = origin or ""
        if origin.lower().startswith("http://"):
            ind["insecure_http_passwords_count"] += 1
        if timestamp and timestamp > 0:
            limit = STALE_BEFORE_WEBKIT if webkit else STALE_BEFORE_MS
            if timestamp < limit:
                ind["stale_passwords_count"] += 1
        if user and user.strip():
            host = (urlsplit(origin).hostname or origin).lower()
            user_hosts.setdefault(user.strip().lower(), set()).add(host)

    def _read_chromium_logins(self, db_path):
        """Copy the database (avoids the browser's file lock) and select metadata
        columns only. password_value is never selected."""
        fd, tmp = tempfile.mkstemp(prefix="hs_", suffix=".db")
        os.close(fd)
        try:
            shutil.copy2(db_path, tmp)
            conn = sqlite3.connect(tmp)
            try:
                cols = {r[1] for r in conn.execute("PRAGMA table_info(logins)")}
                modified = "date_password_modified" if "date_password_modified" in cols else "0"
                where = "WHERE blacklisted_by_user = 0" if "blacklisted_by_user" in cols else ""
                rows = conn.execute(
                    "SELECT origin_url, username_value, date_created, %s FROM logins %s"
                    % (modified, where)
                ).fetchall()
            finally:
                conn.close()
            return rows
        except (OSError, sqlite3.Error) as exc:
            self.diagnostics.setdefault("credential_store_errors", []).append(type(exc).__name__)
            return None
        finally:
            try:
                os.remove(tmp)
            except OSError:
                pass

    def detect_password_managers(self):
        found = set(getattr(self, "_pm_extensions", []))
        h = self.home
        candidates = []
        if self.os_type == "Windows":
            local = h / "AppData" / "Local"
            roaming = h / "AppData" / "Roaming"
            candidates += [
                ("Bitwarden", local / "Programs/Bitwarden"),
                ("1Password", local / "1Password"),
                ("KeePassXC", roaming / "KeePassXC"),
                ("KeePass", roaming / "KeePass"),
                ("NordPass", local / "Programs/nordpass"),
            ]
            if not self.test_mode:
                pf = [Path(os.environ.get("ProgramFiles", r"C:\Program Files")),
                      Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"))]
                for base in pf:
                    candidates += [
                        ("KeePass", base / "KeePass Password Safe 2"),
                        ("KeePassXC", base / "KeePassXC"),
                        ("Bitwarden", base / "Bitwarden"),
                        ("1Password", base / "1Password"),
                    ]
        elif self.os_type == "Linux":
            candidates += [
                ("Bitwarden", h / ".local/share/flatpak/app/com.bitwarden.desktop"),
                ("KeePassXC", h / ".local/share/flatpak/app/org.keepassxc.KeePassXC"),
                ("KeePassXC", h / ".config/keepassxc"),
                ("Bitwarden", h / ".config/Bitwarden"),
                ("1Password", h / ".config/1Password"),
            ]
            if not self.test_mode:
                candidates += [
                    ("Bitwarden", Path("/opt/Bitwarden")),
                    ("Bitwarden", Path("/snap/bin/bitwarden")),
                    ("Bitwarden", Path("/var/lib/flatpak/app/com.bitwarden.desktop")),
                    ("KeePassXC", Path("/usr/bin/keepassxc")),
                    ("KeePassXC", Path("/snap/bin/keepassxc")),
                    ("KeePassXC", Path("/var/lib/flatpak/app/org.keepassxc.KeePassXC")),
                    ("1Password", Path("/opt/1Password")),
                    ("1Password", Path("/usr/bin/1password")),
                ]
        elif self.os_type == "Darwin":
            for app in ("Bitwarden", "1Password", "KeePassXC", "1Password 7"):
                candidates.append((app.split()[0], Path("/Applications") / (app + ".app")))
        for name, path in candidates:
            try:
                if path.exists():
                    found.add(name)
            except OSError:
                pass
        return {"password_manager_detected": bool(found), "password_managers": sorted(found)}

    # ---------------- run ----------------
    def scan(self):
        steps = [
            ("Checking device settings", self.extract_os_posture),
            ("Checking browsers", self.extract_browser_metrics),
            ("Checking file storage habits", self.extract_file_indicators),
            ("Checking saved-password metadata", self.extract_password_indicators),
            ("Looking for password managers", self.detect_password_managers),
        ]
        if self.check_contents:
            def check():
                number, label = len(steps) - 1, steps[-1][0]
                return self.extract_content_indicators(lambda done, total: self.progress(
                    number, len(steps), "%s (%d of %d)" % (label, done + 1, total)))
            check.__name__ = "extract_content_indicators"
            steps.append(("Checking file contents", check))
        raw = {}
        for i, (label, fn) in enumerate(steps):
            self.progress(i, len(steps), label)
            try:
                raw[fn.__name__] = fn()
            except Exception as exc:
                self.diagnostics[fn.__name__ + "_error"] = repr(exc)
                raw[fn.__name__] = {}
        self.progress(len(steps), len(steps), "Building your report")

        features = {}
        for part in ("extract_os_posture", "extract_browser_metrics", "extract_file_indicators",
                     "extract_password_indicators", "detect_password_managers", "extract_content_indicators"):
            features.update(raw.get(part, {}))
        if self.check_contents and "content_files_checked_count" not in features:
            self.uncollected.append("file_contents")
        self.features = features
        return self.report()

    def report(self, answers=None):
        """The report of the last scan; answers: see content_counts()."""
        features = dict(self.features)
        if "content_files_checked_count" in features:
            features.update(content_counts(self.content_matches, answers))
        return build_report(features, self.os_type, sorted(set(self.uncollected)), self.diagnostics,
                            self.check_contents)


# --------------------------------------------------------------------------
# Rule evaluation and scoring (interpretable baseline)
# --------------------------------------------------------------------------
def evaluate_rules(f):
    findings = []

    def fire(rule_id, text):
        domain, severity, gap, remediation = RULES.get(rule_id) or CONTENT_RULES[rule_id]
        findings.append({
            "id": rule_id, "domain": domain, "risk_level": severity, "finding": text,
            "remediation": remediation, "competency_gap": gap,
            "score_impact": -SEVERITY_IMPACT[severity] if rule_id in RULES else 0,
        })

    if f.get("firewall_enabled") is False:
        fire("ERR_OS_FW_DISABLED", "The operating-system host firewall is turned off.")
    if f.get("disk_encryption_enabled") is False:
        fire("ERR_OS_DISK_UNENCRYPTED", "Full-disk encryption (BitLocker / LUKS) was not detected.")
    t = f.get("screen_lock_timeout_seconds", -1)
    if t is not None and t != -1 and (t == 0 or t > SCREEN_LOCK_MAX_SECONDS):
        fire("WARN_OS_SCREEN_TIMEOUT", "Automatic screen lock is disabled or too loose (%ss)." % t)

    if f.get("safe_browsing_disabled_profiles_count", 0) > 0:
        fire("ERR_BROWSER_SB_OFF", "Safe Browsing is disabled in %d browser profile(s)."
             % f["safe_browsing_disabled_profiles_count"])
    if f.get("total_extensions_discovered", 0) >= EXTENSION_BLOAT_THRESHOLD:
        fire("WARN_BROWSER_EXT_BLOAT", "High browser extension footprint (%d add-ons across profiles)."
             % f["total_extensions_discovered"])

    if f.get("plaintext_credential_files_count", 0) > 0:
        fire("ERR_FILE_PLAINTEXT_CRED", "%d plaintext credential file(s) in your user folders."
             % f["plaintext_credential_files_count"])
    if f.get("sensitive_files_desktop_count", 0) > 0:
        fire("WARN_FILE_SENSITIVE_DESKTOP", "%d potentially sensitive document(s) on the Desktop."
             % f["sensitive_files_desktop_count"])
    if f.get("sensitive_files_downloads_count", 0) > 0:
        fire("WARN_FILE_SENSITIVE_DOWNLOADS", "%d potentially sensitive document(s) in Downloads."
             % f["sensitive_files_downloads_count"])
    if f.get("unencrypted_archives_count", 0) > 0:
        fire("WARN_FILE_ARCHIVES", "%d unencrypted archive(s) in exposed folders."
             % f["unencrypted_archives_count"])
    if f.get("desktop_file_count", 0) > DESKTOP_CLUTTER_THRESHOLD:
        fire("WARN_FILE_CLUTTER", "Desktop holds an unusually large number of files (%d)."
             % f["desktop_file_count"])

    if f.get("insecure_http_passwords_count", 0) > 0:
        fire("ERR_PASS_INSECURE_TRANSIT", "%d credential(s) saved for unencrypted HTTP sites."
             % f["insecure_http_passwords_count"])
    if f.get("reused_usernames_count", 0) > 0:
        fire("WARN_PASS_REUSE", "%d username(s) reused across %d+ sites."
             % (f["reused_usernames_count"], REUSE_MIN_SITES))
    if f.get("stale_passwords_count", 0) > 0:
        fire("WARN_PASS_STALE", "%d stored credential(s) have not been updated since 2022."
             % f["stale_passwords_count"])
    pm = f.get("password_manager_detected", False)
    if f.get("total_saved_passwords", 0) > 0 and not pm:
        fire("WARN_BROWSER_VAULT_ONLY", "%d credential(s) stored in the browser with no dedicated manager."
             % f["total_saved_passwords"])
    if not pm:
        fire("WARN_NO_PASSWORD_MANAGER", "No dedicated password manager was detected.")

    if f.get("content_credential_files_count", 0) > 0:
        fire("ERR_FILE_CONTENT_CRED", "%d more file(s) seem to contain login details, found by reading the contents."
             % f["content_credential_files_count"])
    if f.get("content_sensitive_files_desktop_count", 0) > 0:
        fire("WARN_FILE_CONTENT_SENSITIVE_DESKTOP", "%d more file(s) on the Desktop seem to contain card, bank account or "
             "personal ID numbers." % f["content_sensitive_files_desktop_count"])
    if f.get("content_sensitive_files_downloads_count", 0) > 0:
        fire("WARN_FILE_CONTENT_SENSITIVE_DOWNLOADS", "%d more file(s) in Downloads seem to contain card, bank account or "
             "personal ID numbers." % f["content_sensitive_files_downloads_count"])

    order = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}
    findings.sort(key=lambda x: order[x["risk_level"]])
    return findings


def score(findings):
    domain_scores = {d: 100 for d in DOMAINS}
    for item in findings:
        domain_scores[item["domain"]] = max(0, domain_scores[item["domain"]] + item["score_impact"])
    overall = int(sum(domain_scores.values()) / len(domain_scores) + 0.5)
    return domain_scores, overall


def normalised_features(f):
    t = f.get("screen_lock_timeout_seconds", -1)
    if t is None or t == -1:
        lock = None
    elif t == 0:
        lock = 1.0
    else:
        lock = ratio(t, 60, 3600)
    return {
        "screen_lock_risk": lock,
        "extension_footprint": ratio(f.get("total_extensions_discovered", 0), 0, 20),
        "desktop_clutter": ratio(f.get("desktop_file_count", 0), 0, 300),
        "credential_reuse": ratio(f.get("reused_usernames_count", 0), 0, 10),
    }


def experience_proxies(f, overall):
    controls = sum(1 for v in (
        f.get("firewall_enabled") is True,
        f.get("disk_encryption_enabled") is True,
        0 < f.get("screen_lock_timeout_seconds", -1) <= SCREEN_LOCK_MAX_SECONDS,
        f.get("safe_browsing_disabled_profiles_count", 0) == 0 and f.get("browser_profiles_count", 0) > 0,
        f.get("password_manager_detected", False),
    ) if v)
    return {
        "controls_in_place": controls,
        "password_manager": bool(f.get("password_manager_detected", False)),
        "maturity_score": overall,
    }


def build_report(features, os_type, uncollected, diagnostics, content_detector=None):
    findings = evaluate_rules(features)
    domain_scores, overall = score(findings)
    levels = infer_levels(features)
    plan = build_plan(findings, levels, os_type, features.get("browsers_detected", []))
    content_done = "content_files_checked_count" in features
    return {
        "meta": {
            "engine_version": config.ENGINE_VERSION,
            "scan_timestamp_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
            "target_os": os_type,
            "os_release": platform.release(),
            "elevated_privileges": is_elevated(),
            "privacy_note": ("Local-only scan. Only aggregate counts are stored. Usernames, origins, "
                             "and file names are read transiently and never persisted. Password "
                             "values are never read."
                             + (" With the user's separate agreement, file contents were checked in "
                                "memory; no text was stored." if content_done else "")),
            "uncollected_checks": uncollected,
            "content_check": {"done": content_done,
                              "detector": content_detector if content_done else None,
                              "reviewed_by_user": features.get("content_confirmed_files_count") is not None},
        },
        "discovered_environments": features.get("browsers_detected", []),
        "competency_portfolio": {"domain_scores": domain_scores,
                                 "overall_behavioral_hygiene_score": overall,
                                 "user_levels": levels},
        "anomalies": findings,
        "upskilling_plan": plan,
        "features": {k: v for k, v in features.items() if k not in ("browsers_detected", "password_managers")},
        "normalised_features": normalised_features(features),
        "experience_proxies": experience_proxies(features, overall),
        "diagnostics": diagnostics,
    }


# --------------------------------------------------------------------------
# Anonymous research export
# --------------------------------------------------------------------------
def build_export(report, participant_id, self_assessment, consent_given, content_consent=False):
    meta = report["meta"]
    feats = dict(report["features"])
    levels = report["competency_portfolio"]["user_levels"]
    return {
        "schema": config.EXPORT_SCHEMA,
        "participant_id": participant_id,
        "engine_version": meta["engine_version"],
        "scan_date": meta["scan_timestamp_utc"][:10],
        "os": {"family": meta["target_os"], "release": meta.get("os_release", ""),
               "build": platform.version() if meta["target_os"] == "Windows" else ""},
        "elevated_privileges": meta["elevated_privileges"],
        "consent": {"version": config.CONSENT_VERSION, "given": bool(consent_given),
                    "file_contents": bool(content_consent)},
        "content_check": meta["content_check"],
        "self_assessment": self_assessment or {},
        "features": feats,
        "browsers_detected": report.get("discovered_environments", []),
        "normalised_features": report["normalised_features"],
        "experience_proxies": report["experience_proxies"],
        "findings": [{"id": f["id"], "risk_level": f["risk_level"]} for f in report["anomalies"]],
        "domain_scores": report["competency_portfolio"]["domain_scores"],
        "overall_score": report["competency_portfolio"]["overall_behavioral_hygiene_score"],
        "user_levels": {
            "model": levels["model"],
            "domains": {d: {"level": r["level"], "fuzzy_score": r["fuzzy_score"]}
                        for d, r in levels["domains"].items()},
            "overall": {"level": levels["overall"]["level"],
                        "fuzzy_score": levels["overall"]["fuzzy_score"]},
        },
        "uncollected_checks": meta["uncollected_checks"],
    }


def default_save_dir():
    for cand in (Path.home() / "Desktop", Path.home() / "Documents", Path.home()):
        if cand.is_dir():
            return cand
    return Path.cwd()


if __name__ == "__main__":  # pragma: no cover
    print(json.dumps(Scanner().scan(), indent=2, ensure_ascii=False))
    sys.exit(0)
