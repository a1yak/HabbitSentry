#!/usr/bin/env python3
"""Choose the D3 parameters on the development set only (thesis Section 2.3).

    python3 thesis/exp1/tune_d3.py --corpus thesis/exp1/corpus/dev

Runs D3 with every combination of the parameter grid on the development corpus, scores each with
F1 of the sensitive label, and writes:
    outputs/dev/d3_tuning.csv   every combination with TP, FP, FN, TN, precision, recall, F1
    d3_params.json              the chosen combination (read by detectors.d3_cooccurrence)
Ties in F1 are broken in favour of higher precision, then the smaller window, then the longer
minimum secret length, then the first combination in grid order. The pilot corpus is never read.
"""

import argparse
import csv
import itertools
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import detectors  # noqa: E402

GRID = {
    "min_len": [8, 10, 12],
    "min_classes": [2, 3, 4],
    "entropy": [3.0, 3.5, 4.0],
    "window": [0, 1, 2, 3],
    "label_value": [True, False],
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", required=True)
    a = ap.parse_args()
    if os.path.basename(os.path.normpath(a.corpus)) == "pilot":
        sys.exit("refusing to tune on the pilot corpus")
    rows = json.load(open(os.path.join(a.corpus, "manifest.json"), encoding="utf-8"))
    docs = []
    for x in rows:
        p = os.path.join(a.corpus, x["path"])
        docs.append((x["file_name"], p, detectors.extract_text(p), x["label"]))
    results = []
    keys = list(GRID)
    for combo in itertools.product(*(GRID[k] for k in keys)):
        params = dict(zip(keys, combo))
        tp = fp = fn = tn = 0
        for name, p, text, label in docs:
            flag, _ = detectors.d3_cooccurrence(p, name, text, params)
            tp += flag and label == 1
            fp += flag and label == 0
            fn += (not flag) and label == 1
            tn += (not flag) and label == 0
        prec = tp / (tp + fp) if tp + fp else 0.0
        rec = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
        results.append(dict(params, tp=tp, fp=fp, fn=fn, tn=tn, precision=round(prec, 4),
                            recall=round(rec, 4), f1=round(f1, 4)))
    best = max(enumerate(results),
               key=lambda ir: (ir[1]["f1"], ir[1]["precision"], -ir[1]["window"], ir[1]["min_len"], -ir[0]))[1]
    out = os.path.join(HERE, "outputs", "dev")
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "d3_tuning.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(results[0]))
        w.writeheader()
        w.writerows(results)
    chosen = {k: best[k] for k in keys}
    with open(os.path.join(HERE, "d3_params.json"), "w", encoding="utf-8") as f:
        json.dump({"params": chosen, "selected_on": os.path.relpath(a.corpus, os.path.join(HERE, "..", "..")),
                   "dev_scores": {k: best[k] for k in ("tp", "fp", "fn", "tn", "precision", "recall", "f1")},
                   "combinations": len(results)}, f, indent=1)
    print("%d combinations; chosen %s; dev P=%.3f R=%.3f F1=%.3f" % (
        len(results), chosen, best["precision"], best["recall"], best["f1"]))


if __name__ == "__main__":
    main()
