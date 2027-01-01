#!/usr/bin/env python3
"""Choose the GLiNER checkpoint (D2b) and the prompt (D4) on the development set only.

    EXP1_LLM_PATH=... python3 thesis/exp1/select_models.py {gliner|llm}

Writes outputs/dev/model_selection.csv and models_params.json. The pilot corpus is never read.
"""
import csv
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import detectors  # noqa: E402
import detectors_models as dm  # noqa: E402
from evaluate import prf  # noqa: E402

DEV = os.path.join(HERE, "corpus", "dev")
rows = json.load(open(os.path.join(DEV, "manifest.json"), encoding="utf-8"))
texts = [detectors.extract_text(os.path.join(DEV, r["path"])) for r in rows]
y = [r["label"] for r in rows]
which = sys.argv[1]
cand = list(dm.GLINER_MODELS) if which == "gliner" else list(dm.D4_PROMPTS)
fn = dm.d2b_gliner if which == "gliner" else dm.d4_llm
res = []
for c in cand:
    t0 = time.perf_counter()
    pred = [fn("", "", t, c) for t in texts]
    p = [int(a) for a, _ in pred]
    by = {k: "%d/%d" % (sum(a for a, r in zip(p, rows) if r["class"] == k), sum(r["class"] == k for r in rows))
          for k in ("C1", "C2", "C3", "C4", "C5", "C6")}
    P, R, F = prf(y, p)
    res.append(dict(detector="D2b" if which == "gliner" else "D4", candidate=c, precision="%.3f" % P,
                    recall="%.3f" % R, F1="%.3f" % F, seconds_per_file="%.3f" % ((time.perf_counter() - t0) / len(rows)),
                    unparsed=sum(e.startswith("unparsed") for _, e in pred), **by))
    print(res[-1], flush=True)
out = os.path.join(HERE, "outputs", "dev", "model_selection.csv")
old = [r for r in csv.DictReader(open(out, encoding="utf-8")) if r["detector"] != res[0]["detector"]] if os.path.exists(out) else []
with open(out, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(res[0]))
    w.writeheader()
    w.writerows(sorted(old + res, key=lambda r: r["detector"]))
best = max(res, key=lambda r: (float(r["F1"]), float(r["precision"])))["candidate"]
par = dm.params() if os.path.exists(dm.PARAMS_FILE) else {}
par["gliner_model" if which == "gliner" else "d4_prompt"] = best
json.dump(par, open(dm.PARAMS_FILE, "w", encoding="utf-8"), indent=1)
print("chosen:", best)
