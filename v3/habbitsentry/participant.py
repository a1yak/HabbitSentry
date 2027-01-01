"""
The random participant ID that links repeated scans from one computer.

It is written to the user's own profile only when the participant saves a data
file, and holds nothing but the ID. Each user account of a computer has its own.
"""

import os
import re
import sys
import uuid
from pathlib import Path

from . import config

_VALID = re.compile(r"P-[0-9A-F]{8}")


def id_file(home_override=None):
    if home_override:                                  # tests must not touch the real profile
        base = Path(home_override) / ".config"
    elif os.name == "nt":
        base = Path(os.environ.get("APPDATA") or Path.home() / "AppData" / "Roaming")
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support"
    else:
        base = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    return base / config.APP_NAME / "participant_id.txt"


def new_id():
    return "P-" + uuid.uuid4().hex[:8].upper()


def load_id(home_override=None):
    """The ID kept from an earlier scan, or None."""
    try:
        text = id_file(home_override).read_text(encoding="utf-8").strip()
    except (OSError, UnicodeDecodeError):
        return None
    return text if _VALID.fullmatch(text) else None


def keep_id(participant_id, home_override=None):
    """Store the ID; False when the profile cannot be written."""
    path = id_file(home_override)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(participant_id + "\n", encoding="utf-8")
        return True
    except OSError:
        return False


def forget_id(home_override=None):
    """Delete the stored ID; False when it is still there."""
    path = id_file(home_override)
    try:
        path.unlink(missing_ok=True)
    except OSError:
        return False
    try:
        path.parent.rmdir()
    except OSError:
        pass
    return True
