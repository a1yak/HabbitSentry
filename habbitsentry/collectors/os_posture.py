"""Domain 1 -- OS & Device Posture.

Audits firewall, full-disk encryption, and screen-lock timeout. Each value is
tri-state: True / False / None (unknown). Privileged checks that cannot be
read without elevation are recorded as unknown via ``ctx.note_uncollected``
rather than assumed insecure.
"""

import re
from pathlib import Path


def extract_os_posture(ctx):
    posture = {
        "firewall_enabled": None,
        "disk_encryption_enabled": None,
        "screen_lock_timeout_seconds": -1,
    }

    if ctx.is_windows:
        _windows_posture(ctx, posture)
    elif ctx.is_linux:
        _linux_posture(ctx, posture)

    return posture


def _windows_posture(ctx, posture):
    # Firewall (readable by standard users on most systems)
    out = ctx.run(["netsh", "advfirewall", "show", "allprofiles"])
    states = re.findall(r"State\s+(ON|OFF)", out, re.IGNORECASE)
    if states:
        posture["firewall_enabled"] = all(s.upper() == "ON" for s in states)

    # BitLocker (requires elevation)
    if ctx.elevated:
        bl = ctx.run(["manage-bde", "-status"])
        if bl.strip():
            posture["disk_encryption_enabled"] = "Protection On" in bl
    else:
        ctx.note_uncollected(
            "disk_encryption (Windows/BitLocker requires elevated privileges)")

    # Screen-saver lock timeout (HKCU, no elevation needed). Heuristic:
    # only meaningful if the saver is set to lock on resume.
    reg = ctx.run(["reg", "query", r"HKCU\Control Panel\Desktop",
                   "/v", "ScreenSaveTimeOut"])
    m = re.search(r"ScreenSaveTimeOut\s+REG_SZ\s+(\d+)", reg)
    if m:
        posture["screen_lock_timeout_seconds"] = int(m.group(1))


def _linux_posture(ctx, posture):
    # Firewall: try ufw without sudo, then fall back to its config file.
    ufw = ctx.run(["ufw", "status"])
    if "Status:" in ufw:
        posture["firewall_enabled"] = "Status: active" in ufw
    else:
        try:
            conf = Path("/etc/ufw/ufw.conf")
            if conf.exists():
                txt = conf.read_text(errors="ignore")
                posture["firewall_enabled"] = "ENABLED=yes" in txt
            else:
                ctx.note_uncollected(
                    "firewall (ufw not found; firewalld/nftables not assessed)")
        except Exception:
            ctx.note_uncollected("firewall (unreadable configuration)")

    # LUKS full-disk encryption (lsblk, no elevation needed)
    lsblk = ctx.run(["lsblk", "-o", "FSTYPE"])
    if lsblk.strip():
        posture["disk_encryption_enabled"] = "crypto_LUKS" in lsblk
    else:
        ctx.note_uncollected("disk_encryption (lsblk unavailable)")

    # GNOME idle delay (proxy for screen lock; heuristic)
    lock = ctx.run(["gsettings", "get",
                    "org.gnome.desktop.session", "idle-delay"])
    m = re.search(r"uint32\s+(\d+)", lock)
    if m:
        posture["screen_lock_timeout_seconds"] = int(m.group(1))
