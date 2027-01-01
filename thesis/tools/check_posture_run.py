"""T17b: compare the four Windows posture reports of H02 with the findings expected in Table A1.

Counts only the findings of the "OS & Device Posture" domain, as v3/validation/run_validation.py does for
the domain of each scenario; findings of other domains are printed but not counted.
Usage: python3 thesis/tools/check_posture_run.py   (from the repository root)
"""
import json
from pathlib import Path

DOMAIN = "OS & Device Posture"
FW, DISK, LOCK = "ERR_OS_FW_DISABLED", "ERR_OS_DISK_UNENCRYPTED", "WARN_OS_SCREEN_TIMEOUT"
# environment: (expected findings, firewall state and lock timeout that were configured)
EXPECTED = {
    "os_fw_off": ({FW, DISK}, False, 900),
    "os_lock_off": ({DISK, LOCK}, True, 0),
    "os_lock_900": ({DISK}, True, 900),
    "os_lock_901": ({DISK, LOCK}, True, 901),
}

folder = Path(__file__).resolve().parents[1] / "notes" / "h02_windows_run"
total = [0, 0, 0]
for name, (expected, firewall, timeout) in EXPECTED.items():
    r = json.loads((folder / (name + ".json")).read_text(encoding="utf-8-sig"))
    meta, feats = r["meta"], r["features"]
    assert feats["firewall_enabled"] is firewall and feats["screen_lock_timeout_seconds"] == timeout, name
    produced = {a["id"] for a in r["anomalies"] if a["domain"] == DOMAIN}
    other = sorted(a["id"] for a in r["anomalies"] if a["domain"] != DOMAIN)
    counts = [len(produced & expected), len(produced - expected), len(expected - produced)]
    total = [a + b for a, b in zip(total, counts)]
    print("%-12s v%s %s %s elevated=%s  TP/FP/FN %d/%d/%d  uncollected: %s  other domains: %s" % (
        name, meta["engine_version"], meta["target_os"], meta["os_release"], meta["elevated_privileges"], *counts,
        meta["uncollected_checks"] or "none", ", ".join(other) or "none"))
tp, fp, fn = total
print("Total TP/FP/FN %d/%d/%d  precision %.2f  recall %.2f" % (tp, fp, fn, tp / (tp + fp), tp / (tp + fn)))
