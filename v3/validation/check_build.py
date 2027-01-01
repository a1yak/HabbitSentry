"""
Check that the built program contains the trained model and that it works there.

    python v3/validation/check_build.py            # after the PyInstaller steps, from the folder with dist/
"""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

# The window program has no text output on Windows, so the diagnostics program is checked there.
PROGRAM = Path("dist") / ("HabbitSentry-diagnose.exe" if os.name == "nt" else "HabbitSentry")


def main():
    with tempfile.TemporaryDirectory() as home:
        desktop = Path(home) / "Desktop"
        desktop.mkdir()
        (desktop / "notes.txt").write_text("DB_PASSWORD=Gk7#pQz2!mWx\n", encoding="utf-8")
        (desktop / "shopping.txt").write_text("milk\nbread\n", encoding="utf-8")
        out = subprocess.run([str(PROGRAM.resolve()), "--diagnose", "--check-contents", "--home", home],
                             capture_output=True, timeout=120).stdout
    features = json.loads(out)["features"]
    found = (features.get("content_files_checked_count"), features.get("content_flagged_files_count"))
    print("%s: %s file(s) checked, %s found" % ((PROGRAM,) + found))
    return 0 if found == (2, 1) else 1


if __name__ == "__main__":
    sys.exit(main())
