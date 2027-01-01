#!/usr/bin/env python3
"""Evaluate the result file of the real-files test.

    python3 thesis/exp1/real_files/analyse_real.py HabbitSentry_real_files_result.json --out thesis/exp1/outputs/real

Writes real_files.csv (per detector: counts in the labelled sample; precision, recall, F1 and the share of
harmless files flagged, estimated for all files read, with 95% bootstrap intervals) and summary.md, which
also has the exact McNemar test for the pairs D5b-D3f, D5-D3f, D5-D3 and D5b-D5 on the labelled files and
the results for files the app can read today (without PDF and code).
"""

import argparse
import csv
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core  # noqa: E402

BOOT = 5000


def mcnemar(b, c):
    n, k = b + c, min(b, c)
    return 1.0 if n == 0 else min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)


def num(x):
    return "-" if x is None or x != x else "%.2f" % x


def block(result, title, keep=lambda c: True):
    s = core.summary(result, BOOT, keep=keep)
    md = ["## " + title, "", "| Detector | TP | FP | FN | TN | Precision | Recall | F1 | False-alarm share |", "|---|---|---|---|---|---|---|---|---|"]
    for d, x in s.items():
        cells = ["%s [%s, %s]" % ((num(x[k]),) + tuple(num(v) for v in (x["ci"][i] or (None, None))))
                 for i, k in enumerate(("precision", "recall", "F1", "false_alarms"))]
        md.append("| %s %s | %d | %d | %d | %d | %s |" % (d, core.NAMES[d], x["TP"], x["FP"], x["FN"], x["TN"], " | ".join(cells)))
    return md + [""], s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("result")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    r = json.load(open(a.result, encoding="utf-8"))
    if r.get("schema") != core.SCHEMA:
        raise SystemExit("not a result file of the real-files test")
    n = sum(c["files"] for c in r["counts"])
    pos = sum(c["files"] for c in r["counts"] if c["label"] != core.NO)
    md = ["# Detectors on real files", "", "One person's files: %d read, %d labelled (%d with a password or personal number), %d skipped." % (
        r["files_read"], n, pos, r["skipped"]), "",
        "TP, FP, FN and TN are counts in the labelled sample. The other columns are estimates for all files read: every labelled file is "
        "weighted by the size of its sampling group. Intervals: bootstrap within the groups, %d resamples." % BOOT, ""]
    t, s = block(r, "All formats")
    md += t
    md += block(r, "Without PDF, data and code files", lambda c: c["format"] in ("office", "text"))[0]
    md += ["## Paired comparison on the labelled files", "", "| A vs B | only A correct | only B correct | McNemar p |", "|---|---|---|---|"]
    for d1, d2 in (("D5b", "D3f"), ("D5", "D3f"), ("D5", "D3"), ("D5b", "D5")):
        i, j = r["detectors"].index(d1), r["detectors"].index(d2)
        b = c = 0
        for x in r["counts"]:
            y = "0" if x["label"] == core.NO else "1"
            ca, cb = x["flags"][i] == y, x["flags"][j] == y
            b += x["files"] * (ca and not cb)
            c += x["files"] * (cb and not ca)
        md.append("| %s vs %s | %d | %d | %.4f |" % (d1, d2, b, c, mcnemar(b, c)))
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "summary.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")
    with open(os.path.join(a.out, "real_files.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["detector", "TP", "FP", "FN", "TN"] + [k + s_ for k in ("precision", "recall", "F1", "false_alarms") for s_ in ("", "_CI_low", "_CI_high")])
        for d, x in s.items():
            w.writerow([d, x["TP"], x["FP"], x["FN"], x["TN"]] + [num(v) for i, k in enumerate(("precision", "recall", "F1", "false_alarms"))
                                                                for v in (x[k],) + tuple(x["ci"][i] or (None, None))])
    print("\n".join(md))


if __name__ == "__main__":
    main()
