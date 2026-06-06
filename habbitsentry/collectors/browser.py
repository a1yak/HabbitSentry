"""Domain 2 -- Browser Security (multi-browser, multi-profile).

Discovers Chrome/Edge/Brave/Chromium/Firefox profiles; reads Safe Browsing
state and counts extensions. Configuration only -- no history, no cookies,
no credentials.
"""

import os
import json

from habbitsentry.config import CHROMIUM_PROFILE_PATTERN


def extract_browser_metrics(ctx):
    metrics = {
        "safe_browsing_disabled_profiles_count": 0,
        "total_extensions_discovered": 0,
        "detected_browsers_and_profiles": [],
    }

    for name, (kind, root) in _browser_roots(ctx).items():
        if not root.exists():
            continue
        if kind == "chromium":
            _scan_chromium_browser(name, root, metrics)
        elif kind == "firefox":
            _scan_firefox_browser(name, root, metrics)

    return metrics


def _browser_roots(ctx):
    if ctx.is_windows:
        local = ctx.home_dir / "AppData/Local"
        roaming = ctx.home_dir / "AppData/Roaming"
        return {
            "Google Chrome": ("chromium", local / "Google/Chrome/User Data"),
            "Microsoft Edge": ("chromium", local / "Microsoft/Edge/User Data"),
            "Brave Browser": ("chromium", local / "BraveSoftware/Brave-Browser/User Data"),
            "Mozilla Firefox": ("firefox", roaming / "Mozilla/Firefox/Profiles"),
        }
    if ctx.is_linux:
        cfg = ctx.home_dir / ".config"
        return {
            "Google Chrome": ("chromium", cfg / "google-chrome"),
            "Chromium": ("chromium", cfg / "chromium"),
            "Brave Browser": ("chromium", cfg / "BraveSoftware/Brave-Browser"),
            "Mozilla Firefox": ("firefox", ctx.home_dir / ".mozilla/firefox"),
        }
    return {}


def _scan_chromium_browser(name, root, metrics):
    try:
        for folder in os.listdir(root):
            if not CHROMIUM_PROFILE_PATTERN.match(folder):
                continue
            profile = root / folder
            metrics["detected_browsers_and_profiles"].append(f"{name} ({folder})")

            pref = profile / "Preferences"
            if pref.exists():
                try:
                    with open(pref, "r", encoding="utf-8", errors="ignore") as f:
                        data = json.load(f)
                    # Safe Browsing defaults to enabled if the key is absent.
                    if not data.get("safebrowsing", {}).get("enabled", True):
                        metrics["safe_browsing_disabled_profiles_count"] += 1
                except Exception:
                    pass

            ext_dir = profile / "Extensions"
            if ext_dir.exists():
                try:
                    metrics["total_extensions_discovered"] += sum(
                        1 for d in os.listdir(ext_dir) if (ext_dir / d).is_dir())
                except Exception:
                    pass
    except Exception:
        pass


def _scan_firefox_browser(name, root, metrics):
    try:
        for folder in os.listdir(root):
            profile = root / folder
            # Robust profile detection: any directory containing prefs.js,
            # rather than relying only on .default/.default-release suffixes.
            if not profile.is_dir() or not (profile / "prefs.js").exists():
                continue
            metrics["detected_browsers_and_profiles"].append(f"{name} ({folder})")

            try:
                content = (profile / "prefs.js").read_text(errors="ignore")
                if ('user_pref("browser.safebrowsing.phishing.enabled", false)' in content
                        or 'user_pref("browser.safebrowsing.malware.enabled", false)' in content):
                    metrics["safe_browsing_disabled_profiles_count"] += 1
            except Exception:
                pass

            ext_dir = profile / "extensions"
            if ext_dir.exists():
                try:
                    metrics["total_extensions_discovered"] += len(os.listdir(ext_dir))
                except Exception:
                    pass
    except Exception:
        pass
