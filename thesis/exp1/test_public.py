#!/usr/bin/env python3
"""False alarms on real public documents that no detector was trained or tuned on.

    python3 thesis/exp1/test_public.py --background /tmp/background --detectors D1,D3,D3f,D5,D5b

Runs the detectors on the part "test" of fetch_background.py (150 Wikipedia articles and 100 files of
Python packages) and adds one row per detector to outputs/d5/public_documents.csv. The documents were
not labelled by hand, so a flagged file is counted as a false alarm although a few may be correct.
D0 is left out because these files have no real names. --part 0/4 runs every fourth file (for D2b, D4).
"""

import argparse
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import detectors  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--background", required=True)
    ap.add_argument("--detectors", required=True)
    ap.add_argument("--part", default="0/1")
    ap.add_argument("--list", action="store_true", help="print the flagged files")
    a = ap.parse_args()
    k, n = (int(x) for x in a.part.split("/"))
    docs = json.load(open(os.path.join(a.background, "test.json"), encoding="utf-8"))[k::n]
    path = os.path.join(HERE, "outputs", "d5", "public_documents.csv")
    rows = {}
    if os.path.exists(path):
        rows = {x["detector"]: x for x in csv.DictReader(open(path, encoding="utf-8"))}
    for d in a.detectors.split(","):
        fn = detectors.DETECTORS[d][1]
        c = {"wikipedia": [0, 0], "code": [0, 0]}
        for x in docs:
            text = open(os.path.join(a.background, "test", x["file"]), encoding="utf-8").read()
            flag, ev = fn("", x["file"], text)
            g = "code" if x["kind"] == "code" else "wikipedia"
            c[g][0] += 1
            c[g][1] += int(flag)
            if flag and a.list:
                print(d, x["file"], x["source"], ev)
        tot, fl = c["wikipedia"][0] + c["code"][0], c["wikipedia"][1] + c["code"][1]
        rows[d] = {"detector": d, "files": tot, "flagged": fl, "share": "%.3f" % (fl / tot), "wikipedia_files": c["wikipedia"][0],
                   "wikipedia_flagged": c["wikipedia"][1], "code_files": c["code"][0], "code_flagged": c["code"][1]}
        print(rows[d], flush=True)
        with open(path, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[d]))
            w.writeheader()
            w.writerows(rows[x] for x in sorted(rows))


if __name__ == "__main__":
    main()
