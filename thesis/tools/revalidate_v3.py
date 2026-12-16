"""T06b1: re-run the controlled-environment validation of HabbitSentry v3.

Copies v3/ to a temporary folder (the repository is not changed) and runs
  1. the full validation (11 original + v3 regression environments, file-name cases),
     and the 11 original environments alone;
  2. the 11 original environments with the v2.0 whole-token matching restored
     (MIN_AFFIX_KEYWORD_LEN set to 999, which disables the prefix/suffix match).
Usage: python3 thesis/tools/revalidate_v3.py   (from the repository root)
"""
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

repo = Path(__file__).resolve().parents[2]
work = Path(tempfile.mkdtemp(prefix="hs_reval_")) / "v3"
shutil.copytree(repo / "v3", work, ignore=shutil.ignore_patterns("build", "dist", "output"))

def run(*args):
    out = subprocess.run([sys.executable, "validation/run_validation.py", *args],
                         cwd=work, capture_output=True, text=True).stdout
    print(out)

print("=== v3, all environments ===")
run()
print("=== v3, original environments only ===")
run("--only-original")
core = work / "habbitsentry" / "core.py"
text = core.read_text(encoding="utf-8")
text, n = re.subn(r"^MIN_AFFIX_KEYWORD_LEN = \d+", "MIN_AFFIX_KEYWORD_LEN = 999", text, flags=re.M)
assert n == 1
core.write_text(text, encoding="utf-8")
print("=== v3 with v2.0 whole-token matching, original environments ===")
run("--only-original")
