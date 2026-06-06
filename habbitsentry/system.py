"""Shared system context and safe OS helpers.

A single ``SystemContext`` instance is created once per scan and passed to
every collector. It captures the facts the collectors need (OS type, home
directory, whether we are elevated) and provides the two side-effecting
helpers they share -- running external commands safely and recording checks
that could not be collected.
"""

import os
import re
import platform
import subprocess
from pathlib import Path


class SystemContext:
    """Read-only-ish view of the host plus safe helpers.

    ``uncollected_checks`` is the one mutable field: collectors append a
    human-readable note whenever a value cannot be determined, so the report
    can distinguish "unknown" from "insecure" (avoids false positives that
    would distort the detection-reliability evaluation).
    """

    def __init__(self):
        self.os_type = platform.system()          # 'Windows' or 'Linux'
        self.home_dir = Path.home()
        self.elevated = self._detect_elevation()
        self.uncollected_checks = []

    @property
    def is_windows(self):
        return self.os_type == "Windows"

    @property
    def is_linux(self):
        return self.os_type == "Linux"

    def note_uncollected(self, message):
        """Record a check that could not be collected (e.g. needs elevation)."""
        self.uncollected_checks.append(message)

    @staticmethod
    def _detect_elevation():
        """Best-effort admin/root detection so we can mark privileged checks
        as 'unknown' instead of falsely flagging them as insecure."""
        try:
            if platform.system() == "Windows":
                import ctypes
                return bool(ctypes.windll.shell32.IsUserAnAdmin())
            return os.geteuid() == 0
        except Exception:
            return False

    @staticmethod
    def run(cmd):
        """Run a command safely. Returns stdout (str) or '' on any failure
        (missing binary, permission error, timeout). Never raises, never
        blocks on an interactive prompt."""
        try:
            r = subprocess.run(
                cmd, capture_output=True, text=True,
                errors="ignore", timeout=15,
            )
            return r.stdout or ""
        except Exception:
            return ""

    @staticmethod
    def tokenize(filename):
        """Lower-case, strip the final extension, split into alphanumeric
        tokens. Returns a set for fast keyword intersection."""
        name = filename.lower()
        dot = name.rfind(".")
        if dot > 0:
            name = name[:dot]
        return {t for t in re.split(r"[^a-z0-9]+", name) if t}
