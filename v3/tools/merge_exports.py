"""
Merge participant data files into one table for the modelling step.

    python tools/merge_exports.py <folder with HabbitSentry_P-*.json> [-o dataset.csv]

One row per participant: features, normalised features, experience proxies,
self-assessment answers, domain scores and one 0/1 column per rule id.
Duplicate participant IDs keep the latest scan.
"""

import argparse
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from habbitsentry.core import RULES  # noqa: E402


def flatten(d):
    row = {
        "participant_id": d["participant_id"],
        "scan_date": d.get("scan_date"),
        "engine_version": d.get("engine_version"),
        "os_family": d.get("os", {}).get("family"),
        "os_build": d.get("os", {}).get("build"),
        "elevated": d.get("elevated_privileges"),
        "overall_score": d.get("overall_score"),
        "browsers_detected": ";".join(d.get("browsers_detected", [])),
        "uncollected_checks": ";".join(d.get("uncollected_checks", [])),
    }
    for prefix, block in (("f_", "features"), ("n_", "normalised_features"),
                          ("x_", "experience_proxies"), ("q_", "self_assessment"),
                          ("score_", "domain_scores")):
        for k, v in (d.get(block) or {}).items():
            row[prefix + k.replace(" & ", "_").replace(" ", "_").lower()] = v
    fired = {f["id"] for f in d.get("findings", [])}
    for rid in RULES:
        row["rule_" + rid] = int(rid in fired)
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("-o", "--out", default="dataset.csv")
    args = ap.parse_args()

    latest = {}
    for path in sorted(Path(args.folder).glob("*.json")):
        try:
            d = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            print("skipped (not JSON):", path.name)
            continue
        if not str(d.get("schema", "")).startswith("habbitsentry.participant"):
            print("skipped (not a participant file):", path.name)
            continue
        if not d.get("consent", {}).get("given"):
            print("skipped (no consent):", path.name)
            continue
        pid = d["participant_id"]
        if pid not in latest or d.get("scan_date", "") >= latest[pid].get("scan_date", ""):
            latest[pid] = d

    rows = [flatten(d) for d in latest.values()]
    if not rows:
        print("No participant files found.")
        return 1
    cols = []
    for r in rows:
        for k in r:
            if k not in cols:
                cols.append(k)
    with open(args.out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    print("Wrote %d participant rows, %d columns -> %s" % (len(rows), len(cols), args.out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
