#!/usr/bin/env python3
"""Run Experiment 1 detectors on a corpus and write one CSV of decisions per detector.

    python3 thesis/exp1/run_detectors.py --corpus thesis/exp1/corpus/pilot --detectors D0,D1

Output: <out>/<detector>.csv (default <out> = thesis/exp1/outputs/<corpus folder name>/) with the
columns id, prediction (1 = flagged as sensitive), seconds (median of --repeats timed runs of the
detector on the file, including reading the file when the detector reads content) and evidence.
The detectors see only the file path, name and content; the manifest labels are not passed to them.
"""

import argparse
import csv
import json
import os
import platform
import statistics
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import detectors  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", required=True)
    ap.add_argument("--detectors", default="D0,D1,D3")
    ap.add_argument("--out")
    ap.add_argument("--repeats", type=int, default=3)
    a = ap.parse_args()
    out = a.out or os.path.join(HERE, "outputs", os.path.basename(os.path.normpath(a.corpus)))
    os.makedirs(out, exist_ok=True)
    rows = json.load(open(os.path.join(a.corpus, "manifest.json"), encoding="utf-8"))
    files = [(x["id"], os.path.join(a.corpus, x["path"]), x["file_name"]) for x in rows]

    seen = {"D5": ("pilot", "dev"), "D5b": ("pilot", "dev", "unseen"), "D5c": ("pilot", "dev", "unseen")}
    for d in a.detectors.split(","):
        if os.path.basename(os.path.normpath(a.corpus)) in seen.get(d, ()):
            raise SystemExit("%s was trained on the file kinds of this corpus; train_d5.py writes its decisions" % d)
        title, fn, reads = detectors.DETECTORS[d]
        res = []
        if d in ("D2b", "D4"):
            fn("", "", "warm-up")  # load the model before timing
        for fid, path, name in files:
            times = []
            for _ in range(a.repeats):
                t0 = time.perf_counter()
                text = detectors.extract_text(path) if reads else None
                flag, ev = fn(path, name, text)
                times.append(time.perf_counter() - t0)
            res.append({"id": fid, "prediction": int(flag), "seconds": "%.6f" % statistics.median(times),
                        "evidence": ev})
        with open(os.path.join(out, "%s.csv" % d), "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["id", "prediction", "seconds", "evidence"])
            w.writeheader()
            w.writerows(res)
        print("%s (%s): %d of %d files flagged" % (d, title, sum(r["prediction"] for r in res), len(res)))
    info_path = os.path.join(out, "run_info.json")
    info = {}
    if os.path.exists(info_path):
        with open(info_path, encoding="utf-8") as f:
            info = json.load(f)
        if "python" in info:  # older single-entry format
            info = {}
    for d in a.detectors.split(","):
        info[d] = {"python": platform.python_version(), "machine": platform.machine(),
                   "system": platform.system(), "cpus": os.cpu_count(), "repeats": a.repeats}
    with open(info_path, "w", encoding="utf-8") as f:
        json.dump(dict(sorted(info.items())), f, indent=1)


if __name__ == "__main__":
    main()
