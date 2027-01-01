#!/usr/bin/env python3
"""Evaluate Experiment 1 detector outputs against the manifest (thesis Sections 2.3 and 2.6).

    python3 thesis/exp1/evaluate.py --corpus thesis/exp1/corpus/pilot

Reads <corpus>/manifest.json and every outputs/<corpus name>/D*.csv, and writes to
outputs/<corpus name>/results/:

  table9_overall.csv      per detector: TP, FP, FN, TN, precision, recall, F1 with 95% bootstrap CI,
                          F1 per language (EN, LT, RU) with CI, median and mean seconds per file
  table10_per_class.csv   per detector and class: files, flagged, recall (C1-C3) or false-positive
                          rate (C4-C6) with 95% bootstrap CI
  table11_paired.csv      paired comparisons: H1a (D3 vs D1, recall on C2), H1b (D3 vs D1, D2a and D2b,
                          false-positive rate on C4-C5), H1c (D4 vs D3, F1) and every other pair of
                          detectors on F1 over all files; files where the two detectors are correct or
                          wrong differently (b, c), exact two-sided McNemar p-value, difference with
                          95% paired bootstrap CI
  summary.md              the three tables in Markdown

Statistics (Section 2.6): percentile bootstrap with 10,000 resamples of files (seed fixed below),
resampling the same files for both detectors of a pair; McNemar's test in its exact binomial form,
which is the appropriate form when few files are discordant. Standard library only.
"""

import argparse
import csv
import glob
import json
import math
import os
import random
import statistics

HERE = os.path.dirname(os.path.abspath(__file__))
BOOT = 10000
SEED = 20261219
LANGS = ["en", "lt", "ru"]


# ------------------------------------------------------------------ metrics
def confusion(y, p):
    tp = sum(1 for a, b in zip(y, p) if a == 1 and b == 1)
    fp = sum(1 for a, b in zip(y, p) if a == 0 and b == 1)
    fn = sum(1 for a, b in zip(y, p) if a == 1 and b == 0)
    tn = sum(1 for a, b in zip(y, p) if a == 0 and b == 0)
    return tp, fp, fn, tn


def prf(y, p):
    tp, fp, fn, _ = confusion(y, p)
    prec = tp / (tp + fp) if tp + fp else 0.0
    rec = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
    return prec, rec, f1


def rate(p):
    return sum(p) / len(p) if p else float("nan")


def percentile(xs, q):
    xs = sorted(xs)
    k = (len(xs) - 1) * q
    lo, hi = math.floor(k), math.ceil(k)
    return xs[lo] + (xs[hi] - xs[lo]) * (k - lo)


def boot_ci(idx, stat, r):
    """Percentile bootstrap CI of stat(indices) over resamples of the given file indices."""
    vals = []
    n = len(idx)
    for _ in range(BOOT):
        s = [idx[r.randrange(n)] for _ in range(n)]
        vals.append(stat(s))
    vals = [v for v in vals if not math.isnan(v)]
    return percentile(vals, 0.025), percentile(vals, 0.975)


def mcnemar_exact(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * tail)


# ------------------------------------------------------------------ main
def load(corpus):
    rows = json.load(open(os.path.join(corpus, "manifest.json"), encoding="utf-8"))
    rows.sort(key=lambda x: x["id"])
    out_dir = os.path.join(HERE, "outputs", os.path.basename(os.path.normpath(corpus)))
    preds, secs = {}, {}
    for f in sorted(glob.glob(os.path.join(out_dir, "D*.csv"))):
        d = os.path.splitext(os.path.basename(f))[0]
        rr = {x["id"]: x for x in csv.DictReader(open(f, encoding="utf-8"))}
        if set(rr) != {x["id"] for x in rows}:
            raise SystemExit("%s does not cover exactly the manifest files" % f)
        preds[d] = [int(rr[x["id"]]["prediction"]) for x in rows]
        secs[d] = [float(rr[x["id"]]["seconds"]) for x in rows]
    return rows, preds, secs, out_dir


def fmt(x, nd=2):
    return "" if x is None or (isinstance(x, float) and math.isnan(x)) else ("%.*f" % (nd, x))


def fmt_p(p):
    return "<0.0001" if p < 0.0001 else "%.4f" % p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", required=True)
    a = ap.parse_args()
    rows, preds, secs, out_dir = load(a.corpus)
    res_dir = os.path.join(out_dir, "results")
    os.makedirs(res_dir, exist_ok=True)
    y = [x["label"] for x in rows]
    cls = [x["class"] for x in rows]
    lang = [x["language"] for x in rows]
    all_idx = list(range(len(rows)))
    dets = sorted(preds)

    # ---------------------------------------------------------------- Table 9
    t9 = []
    for d in dets:
        r = random.Random(SEED)
        p = preds[d]
        tp, fp, fn, tn = confusion(y, p)
        prec, rec, f1 = prf(y, p)
        f1_of = lambda s, p=p: prf([y[i] for i in s], [p[i] for i in s])[2]  # noqa: E731
        lo, hi = boot_ci(all_idx, f1_of, r)
        row = {"detector": d, "files": len(rows), "TP": tp, "FP": fp, "FN": fn, "TN": tn,
               "precision": fmt(prec), "recall": fmt(rec), "F1": fmt(f1), "F1_CI_low": fmt(lo),
               "F1_CI_high": fmt(hi)}
        for L in LANGS:
            li = [i for i in all_idx if lang[i] == L]
            lf1 = prf([y[i] for i in li], [p[i] for i in li])[2]
            llo, lhi = boot_ci(li, f1_of, r)
            row.update({"F1_%s" % L: fmt(lf1), "F1_%s_CI_low" % L: fmt(llo), "F1_%s_CI_high" % L: fmt(lhi)})
        row["seconds_median"] = "%.5f" % statistics.median(secs[d])
        row["seconds_mean"] = "%.5f" % statistics.mean(secs[d])
        t9.append(row)

    # ---------------------------------------------------------------- Table 10
    t10 = []
    for d in dets:
        r = random.Random(SEED)
        p = preds[d]
        for c in ["C1", "C2", "C3", "C4", "C5", "C6"]:
            ci = [i for i in all_idx if cls[i] == c]
            flagged = sum(p[i] for i in ci)
            v = flagged / len(ci)
            lo, hi = boot_ci(ci, lambda s, p=p: rate([p[i] for i in s]), r)
            t10.append({"detector": d, "class": c, "files": len(ci), "flagged": flagged,
                        "metric": "recall" if c in ("C1", "C2", "C3") else "false-positive rate",
                        "value": fmt(v), "CI_low": fmt(lo), "CI_high": fmt(hi)})

    # ---------------------------------------------------------------- Table 11
    def paired(label, d1, d2, subset, metric):
        """Difference metric(d1) - metric(d2) on the subset, McNemar on per-file correctness."""
        if d1 not in preds or d2 not in preds:
            return {"comparison": label, "detector_a": d1, "detector_b": d2, "files": len(subset),
                    "metric": metric, "a": "", "b_value": "", "difference": "", "CI_low": "",
                    "CI_high": "", "a_only_correct": "", "b_only_correct": "", "mcnemar_p": "",
                    "note": "not run (%s missing)" % (d1 if d1 not in preds else d2)}
        pa, pb = preds[d1], preds[d2]
        ca = [int(pa[i] == y[i]) for i in all_idx]
        cb = [int(pb[i] == y[i]) for i in all_idx]
        b = sum(1 for i in subset if ca[i] == 1 and cb[i] == 0)
        c = sum(1 for i in subset if ca[i] == 0 and cb[i] == 1)
        if metric == "F1":
            m = lambda s, pp: prf([y[i] for i in s], [pp[i] for i in s])[2]  # noqa: E731
        else:  # recall on positives or false-positive rate on negatives: share flagged
            m = lambda s, pp: rate([pp[i] for i in s])  # noqa: E731
        va, vb = m(subset, pa), m(subset, pb)
        r = random.Random(SEED)
        lo, hi = boot_ci(subset, lambda s: m(s, pa) - m(s, pb), r)
        return {"comparison": label, "detector_a": d1, "detector_b": d2, "files": len(subset),
                "metric": metric, "a": fmt(va), "b_value": fmt(vb), "difference": fmt(va - vb),
                "CI_low": fmt(lo), "CI_high": fmt(hi), "a_only_correct": b, "b_only_correct": c,
                "mcnemar_p": fmt_p(mcnemar_exact(b, c)), "note": ""}

    c2 = [i for i in all_idx if cls[i] == "C2"]
    c45 = [i for i in all_idx if cls[i] in ("C4", "C5")]
    t11 = [paired("H1a", "D3", "D1", c2, "recall"),
           paired("H1b", "D3", "D1", c45, "false-positive rate"),
           paired("H1b", "D3", "D2a", c45, "false-positive rate"),
           paired("H1b", "D3", "D2b", c45, "false-positive rate"),
           paired("H1c", "D4", "D3", all_idx, "F1")]
    for i, d1 in enumerate(dets):
        for d2 in dets[i + 1:]:
            t11.append(paired("all files", d2, d1, all_idx, "F1"))

    def write(name, rows_):
        with open(os.path.join(res_dir, name), "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows_[0]))
            w.writeheader()
            w.writerows(rows_)

    write("table9_overall.csv", t9)
    write("table10_per_class.csv", t10)
    write("table11_paired.csv", t11)

    md = ["# Experiment 1 results: %s (%d files)" % (os.path.basename(os.path.normpath(a.corpus)), len(rows)),
          "", "Generated by `evaluate.py`; bootstrap %d resamples, seed %d. Detectors: %s." % (BOOT, SEED, ", ".join(dets)),
          "", "## Table 9: overall", "",
          "| Detector | P | R | F1 [95% CI] | F1 EN | F1 LT | F1 RU | s/file (median) |", "|---|---|---|---|---|---|---|---|"]
    for r_ in t9:
        md.append("| %s | %s | %s | %s [%s, %s] | %s | %s | %s | %s |" % (
            r_["detector"], r_["precision"], r_["recall"], r_["F1"], r_["F1_CI_low"], r_["F1_CI_high"],
            r_["F1_en"], r_["F1_lt"], r_["F1_ru"], r_["seconds_median"]))
    md += ["", "## Table 10: recall on C1–C3, false-positive rate on C4–C6", "",
           "| Detector | C1 | C2 | C3 | C4 | C5 | C6 |", "|---|---|---|---|---|---|---|"]
    for d in dets:
        cells = ["%s (%d/%d)" % (x["value"], x["flagged"], x["files"]) for x in t10 if x["detector"] == d]
        md.append("| %s | %s |" % (d, " | ".join(cells)))
    md += ["", "## Table 11: paired comparisons", "",
           "| Comparison | A vs B | Metric (files) | A | B | A − B [95% CI] | A only correct / B only correct | McNemar p |",
           "|---|---|---|---|---|---|---|---|"]
    for x in t11:
        if x["note"]:
            md.append("| %s | %s vs %s | %s (%d) | %s |  |  |  |  |" % (x["comparison"], x["detector_a"], x["detector_b"],
                                                                     x["metric"], x["files"], x["note"]))
        else:
            md.append("| %s | %s vs %s | %s (%d) | %s | %s | %s [%s, %s] | %s / %s | %s |" % (
                x["comparison"], x["detector_a"], x["detector_b"], x["metric"], x["files"], x["a"], x["b_value"],
                x["difference"], x["CI_low"], x["CI_high"], x["a_only_correct"], x["b_only_correct"], x["mcnemar_p"]))
    with open(os.path.join(res_dir, "summary.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
