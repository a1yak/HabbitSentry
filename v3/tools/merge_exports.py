"""
Merge participant data files into one table for the modelling step.

    python tools/merge_exports.py <folder with HabbitSentry_P-*.json> [-o dataset.csv] [--all-scans]

One row per participant: features, normalised features, experience proxies,
self-assessment answers, domain scores, user levels and one 0/1 column per rule id.
Duplicate participant IDs keep the latest scan; --all-scans keeps every scan of a
participant, numbered by date in the column scan_number, for repeated-scan analysis.
User levels are calculated here from the features, so files saved before the app
had levels get them too, and all rows use the same fuzzy model. The levels do not use the
optional content check, so they mean the same for every participant; the level_with_contents_
columns add it and are empty for participants who did not agree to it.
"""

import argparse
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from habbitsentry.core import CONTENT_RULES, RULES  # noqa: E402
from habbitsentry.levels import infer_levels  # noqa: E402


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
    features = d.get("features") or {}
    content_done = bool((d.get("content_check") or {}).get("done"))
    row["content_detector"] = (d.get("content_check") or {}).get("detector")
    levels = infer_levels({k: v for k, v in features.items() if not k.startswith("content_")})
    for name, res in list(levels["domains"].items()) + [("overall", levels["overall"])]:
        key = name.replace(" & ", "_").replace(" ", "_").lower()
        row["level_" + key] = res["level"]
        row["fuzzy_" + key] = res["fuzzy_score"]
    levels = infer_levels(features)
    for key, res in (("file_organization", levels["domains"]["File Organization"]), ("overall", levels["overall"])):
        row["level_with_contents_" + key] = res["level"] if content_done else None
        row["fuzzy_with_contents_" + key] = res["fuzzy_score"] if content_done else None
    fired = {f["id"] for f in d.get("findings", [])}
    for rid in RULES:
        row["rule_" + rid] = int(rid in fired)
    for rid in CONTENT_RULES:
        row["rule_" + rid] = int(rid in fired) if content_done else None
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("-o", "--out", default="dataset.csv")
    ap.add_argument("--all-scans", action="store_true", help="keep every scan, not only the latest")
    args = ap.parse_args()

    scans = {}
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
        scans.setdefault(d["participant_id"], []).append(d)

    rows = []
    for files in scans.values():
        files.sort(key=lambda d: d.get("scan_date") or "")     # stable: same-day files keep name order
        numbered = [dict(flatten(d), scan_number=i) for i, d in enumerate(files, 1)]
        rows += numbered if args.all_scans else numbered[-1:]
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
    print("Wrote %d rows from %d participants, %d columns -> %s" % (len(rows), len(scans), len(cols), args.out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
