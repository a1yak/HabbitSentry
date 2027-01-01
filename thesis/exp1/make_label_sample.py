#!/usr/bin/env python3
"""Draw the stratified 20% label-check sample of a corpus (thesis Section 2.3; task H04).

    python3 thesis/exp1/make_label_sample.py --corpus thesis/exp1/corpus/pilot --seed 20261218

The sample is stratified by language and class: within each language, 20% of the files are
allocated to the classes by largest remainder (10 of 50 files per language, 30 of 150 in total),
and the files of each stratum are drawn at random with the given seed.

Output in <corpus>/label_check/:
    sample.csv  one row per sampled file with the generator's label and marked values, and empty
                columns for the reviewer: reviewer_label (1 sensitive / 0 not), class_ok (yes/no),
                values_ok (yes/no), comment
    sample.md   the same files with their full text, for reading without opening each file
"""

import argparse
import csv
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import writers  # noqa: E402

CLASS_TEXT = {
    "C1": "credentials introduced by a keyword",
    "C2": "credentials without keywords",
    "C3": "personal identifiers",
    "C4": "document about passwords, no secret (hard negative)",
    "C5": "look-alike strings, no secret (hard negative)",
    "C6": "ordinary document",
}


def allocate(counts, share):
    """Largest-remainder allocation of round(total * share) over the strata."""
    total = round(sum(counts.values()) * share)
    raw = {k: v * share for k, v in counts.items()}
    alloc = {k: math.floor(x) for k, x in raw.items()}
    rest = total - sum(alloc.values())
    for k in sorted(raw, key=lambda k: (-(raw[k] - alloc[k]), k))[:rest]:
        alloc[k] += 1
    return alloc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", required=True)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--share", type=float, default=0.2)
    a = ap.parse_args()
    rows = json.load(open(os.path.join(a.corpus, "manifest.json"), encoding="utf-8"))
    r = random.Random(a.seed)
    sample = []
    for lang in sorted({x["language"] for x in rows}):
        lr = [x for x in rows if x["language"] == lang]
        counts = {}
        for x in lr:
            counts[x["class"]] = counts.get(x["class"], 0) + 1
        alloc = allocate(counts, a.share)
        for cls in sorted(alloc):
            pool = sorted((x for x in lr if x["class"] == cls), key=lambda x: x["id"])
            sample += r.sample(pool, alloc[cls])
    sample.sort(key=lambda x: x["id"])

    out = os.path.join(a.corpus, "label_check")
    os.makedirs(out, exist_ok=True)
    cols = ["id", "path", "language", "class", "label", "template", "sensitive_values",
            "reviewer_label", "class_ok", "values_ok", "comment"]
    with open(os.path.join(out, "sample.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for x in sample:
            vals = "; ".join("%s=%s (line %d)" % (s["kind"], s["value"], s["line"])
                             for s in x["spans"] if s["role"] == "sensitive")
            w.writerow({"id": x["id"], "path": x["path"], "language": x["language"], "class": x["class"],
                        "label": x["label"], "template": x["template"], "sensitive_values": vals,
                        "reviewer_label": "", "class_ok": "", "values_ok": "", "comment": ""})

    md = ["# Label check sample (%d of %d files, seed %d)" % (len(sample), len(rows), a.seed), "",
          "For each file: does the content match the class and label, and are the marked values the "
          "sensitive strings of the file? Record the answers in `sample.csv`.", ""]
    for x in sample:
        p = os.path.join(a.corpus, x["path"])
        lines = writers.read_docx_text(p) if x["format"] == "docx" else \
            open(p, encoding="utf-8").read().rstrip("\n").split("\n")
        md.append("## %s — %s, %s (%s), label %d" % (x["id"], x["language"].upper(), x["class"],
                                                    CLASS_TEXT[x["class"]], x["label"]))
        md.append("")
        md.append("File: `%s` (template `%s`)" % (x["path"], x["template"]))
        sens = [s for s in x["spans"] if s["role"] == "sensitive"]
        if sens:
            md.append("")
            md.append("Marked sensitive values: " + "; ".join(
                "`%s` %s (line %d)" % (s["value"], s["kind"], s["line"]) for s in sens))
        fence = "````" if any(ln.startswith("```") for ln in lines) else "```"  # file with its own fence
        md += ["", fence + "text"] + lines + [fence, ""]
    with open(os.path.join(out, "sample.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    by = {}
    for x in sample:
        by[(x["language"], x["class"])] = by.get((x["language"], x["class"]), 0) + 1
    print("%d files sampled -> %s" % (len(sample), out))
    for lang in sorted({k[0] for k in by}):
        print("  %s: %s" % (lang, ", ".join("%s=%d" % (c, by.get((lang, c), 0))
                                            for c in sorted({k[1] for k in by}))))


if __name__ == "__main__":
    main()
