"""
Run the controlled-environment validation.

    python validation/run_validation.py            # all automated scenarios
    python validation/run_validation.py --keep     # keep seeded folders for inspection

Writes validation/output/results.csv (rewritten on every run, so no duplicate
rows), one result_<scenario>.json per scenario and a per-domain summary.
"""

import argparse
import csv
import json
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "validation"))

from habbitsentry.core import Scanner  # noqa: E402
from scenarios import SCENARIOS  # noqa: E402
import filename_cases  # noqa: E402
import level_cases  # noqa: E402
import content_cases  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--keep", action="store_true", help="keep the seeded home folders")
    ap.add_argument("--only-original", action="store_true", help="skip v3 regression scenarios")
    args = ap.parse_args()

    out_dir = ROOT / "validation" / "output"
    out_dir.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix="hs_envs_"))

    rows, per_domain = [], {}
    for name, seed, domains, expected, v3 in SCENARIOS:
        if v3 and args.only_original:
            continue
        home = work / name
        home.mkdir()
        seed(home)
        report = Scanner(home_override=home).scan()
        (out_dir / ("result_%s.json" % name)).write_text(
            json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

        produced = {f["id"] for f in report["anomalies"] if f["domain"] in domains}
        exp = set(expected)
        tp, fp, fn = len(produced & exp), len(produced - exp), len(exp - produced)
        precision = tp / (tp + fp) if tp + fp else 1.0
        recall = tp / (tp + fn) if tp + fn else 1.0
        status = "MATCH" if fp == 0 and fn == 0 else "REVIEW"
        rows.append([name, ";".join(domains), tp, fp, fn, "%.2f" % precision, "%.2f" % recall,
                     status, "v3" if v3 else "original",
                     ";".join(sorted(produced - exp)), ";".join(sorted(exp - produced))])
        # attribute counts to the domain of each finding id
        from habbitsentry.core import RULES
        for fid in produced | exp:
            d = RULES[fid][0]
            acc = per_domain.setdefault(d, [0, 0, 0])
            if fid in produced and fid in exp:
                acc[0] += 1
            elif fid in produced:
                acc[1] += 1
            else:
                acc[2] += 1

    with open(out_dir / "results.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["scenario", "domains", "TP", "FP", "FN", "precision", "recall", "status",
                    "set", "unexpected_ids", "missed_ids"])
        w.writerows(rows)

    tot = [sum(r[i] for r in rows) for i in (2, 3, 4)]
    width = max(len(r[0]) for r in rows)
    print("%-*s  TP FP FN  status" % (width, "scenario"))
    for r in rows:
        print("%-*s  %2d %2d %2d  %s%s" % (width, r[0], r[2], r[3], r[4], r[7],
                                            "  (v3)" if r[8] == "v3" else ""))
    print("\nPer domain (TP / FP / FN, precision, recall):")
    for d, (tp, fp, fn) in sorted(per_domain.items()):
        p = tp / (tp + fp) if tp + fp else 1.0
        rc = tp / (tp + fn) if tp + fn else 1.0
        print("  %-22s %2d / %d / %d   P=%.2f  R=%.2f" % (d, tp, fp, fn, p, rc))
    p = tot[0] / (tot[0] + tot[1]) if sum(tot[:2]) else 1.0
    rc = tot[0] / (tot[0] + tot[2]) if tot[0] + tot[2] else 1.0
    print("\nOverall: TP=%d FP=%d FN=%d  precision=%.2f recall=%.2f" % (tot[0], tot[1], tot[2], p, rc))
    print("Results written to", out_dir)

    print()
    name_errors = filename_cases.run()
    level_errors = level_cases.run()
    content_errors = content_cases.run()

    if args.keep:
        print("Seeded environments kept in", work)
    else:
        shutil.rmtree(work, ignore_errors=True)
    return 0 if tot[1] == 0 and tot[2] == 0 and not name_errors and not level_errors \
        and not content_errors else 1


if __name__ == "__main__":
    sys.exit(main())
