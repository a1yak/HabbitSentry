"""
Check that the content checks work in the built program.

    python v3/validation/check_build.py              # quick check; from the folder with dist/, after PyInstaller
    python v3/validation/check_build.py thorough     # also the thorough one; downloads its model (about 410 MB)
"""

import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

# The window program has no text output on Windows, so the diagnostics program is checked there.
PROGRAM = Path("dist") / ("HabbitSentry-diagnose.exe" if os.name == "nt" else "HabbitSentry")
FILES = {
    "notes.txt": "DB_PASSWORD=Gk7#pQz2!mWx\n",
    "shopping.txt": "milk\nbread\n",
    "servers.txt": "karambola.serveriai.lt\nsimona_web\nkskgs98d7&^%asfdlsdkjf\n",
    "advice.txt": "Do not use weak passwords: a password should have at least 12 characters.\n",
}


def check(kind):
    with tempfile.TemporaryDirectory() as home:
        desktop = Path(home) / "Desktop"
        desktop.mkdir()
        for name, text in FILES.items():
            (desktop / name).write_text(text, encoding="utf-8")
        start = time.monotonic()
        run = subprocess.run([str(PROGRAM.resolve()), "--diagnose", "--check-contents", kind, "--home", home],
                             capture_output=True, timeout=900)
    if run.returncode:
        print(run.stderr.decode(errors="replace"))
        return False
    report = json.loads(run.stdout)
    features = report["features"]
    found = (features.get("content_files_checked_count"), features.get("content_flagged_files_count"))
    print("%s, %s check (%s): %s file(s) checked, %s found, %.0f s"
          % ((PROGRAM, kind, report["meta"]["content_check"]["detector"]) + found + (time.monotonic() - start,)))
    if found != (4, 2):
        print(report["diagnostics"])
    return found == (4, 2)


def has_runtime():
    """onnxruntime needs the Microsoft C++ runtime, which a user's computer may lack, so it must be in the program."""
    from PyInstaller.archive.readers import CArchiveReader
    names = {name.replace("\\", "/").rpartition("/")[2].lower() for name in CArchiveReader(str(PROGRAM)).toc}
    missing = {"msvcp140.dll", "msvcp140_1.dll", "vcruntime140.dll", "vcruntime140_1.dll"} - names
    print("Microsoft C++ runtime: %s" % ("missing " + ", ".join(sorted(missing)) if missing else "included"))
    return not missing


if __name__ == "__main__":
    results = [check(kind) for kind in ["quick"] + sys.argv[1:]]
    if os.name == "nt":
        results.append(has_runtime())
    sys.exit(0 if all(results) else 1)
