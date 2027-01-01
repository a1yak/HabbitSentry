#!/usr/bin/env python3
"""Train the detectors D5 and D5b (Experiment 1). Needs requirements-train.txt; takes about a minute.

    python3 thesis/exp1/fetch_background.py --out /tmp/background
    python3 thesis/exp1/train_d5.py --background /tmp/background

Training data
  D5   1,500 synthetic files of the base file kinds (corpus generator, seed 20270102, --scale 10) and
       1,400 public documents (fetch_background.py, part "train") as ordinary text without secrets.
       corpus/unseen was not used in any way, so it is an independent test of D5.
  D5b  the same plus 1,500 files of the file kinds of templates_unseen.py (seed 20270104) and 2,000 more
       public technical documents (part "train2"). It was made after D5 had been tested, with the same
       settings as D5, to see what more kinds of files change and to have a better model for real files.
  Every candidate string is labelled from the marked values of the manifest.

Choices (model family, its settings, threshold) are made by cross-validation in which the held-out
part always consists of *file kinds* (templates) and public documents that the model has not seen:
fold k leaves out the k-th template of every class. A random split would put files made from one
template on both sides and give a score that is too high; that score is also computed, for comparison.

Written: d5_model.json and d5b_model.json (trained on all files), outputs/d5/cv.csv (every model
tried), outputs/d5/training_info.json, and the decisions on the test corpora for which a model has
seen other files of the same kind; there each file is judged by the fold model that has not seen its
kind: outputs/pilot/D5.csv, outputs/pilot/D5b.csv and outputs/unseen/D5b.csv. The decisions of D5 on
corpus/unseen come from run_detectors.py.
"""

import argparse
import collections
import csv
import json
import math
import os
import random
import shutil
import statistics
import sys
import tempfile
import time

import lightgbm as lgb
import numpy as np
import sklearn
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import detectors  # noqa: E402
import generate_corpus as g  # noqa: E402
import trained_detector as td  # noqa: E402

SEED = 20270102      # base file kinds
SEED_B = 20270104    # unseen file kinds, D5b only (other files than corpus/unseen)
SCALE = 10
FOLDS = 5
PER_DOC = 60        # random candidates per document in the first training round
N_WORDS = 300       # context words kept
OUT = os.path.join(HERE, "outputs", "d5")


# ------------------------------------------------------------------ data
def template_fold(template_set):
    return {t[0]: i % FOLDS for ts in g.TEMPLATE_SETS[template_set][0].values() for i, t in enumerate(ts)}


def label(tok, values):
    return int(any(tok in v or (v in tok and len(v) >= 4) for v in values))


def load_corpus(folder):
    """[(id, label, template, candidates, candidate labels)]"""
    out = []
    for x in json.load(open(os.path.join(folder, "manifest.json"), encoding="utf-8")):
        vals = [s["value"] for s in x["spans"] if s["role"] == "sensitive"]
        c = td.describe(detectors.extract_text(os.path.join(folder, x["path"])))
        out.append({"id": x["id"], "y": x["label"], "template": x["template"], "c": c, "cy": [label(t[1], vals) for t in c]})
    return out


def load_background(folder):
    """Public documents; in every fold another fifth of them is left out."""
    out = []
    for i, x in enumerate(json.load(open(folder + ".json", encoding="utf-8"))):
        c = td.describe(open(os.path.join(folder, x["file"]), encoding="utf-8").read())
        out.append({"id": x["file"], "y": 0, "template": "background", "fold": i % FOLDS, "c": c, "cy": [0] * len(c)})
    return out


# ------------------------------------------------------------------ models
def vocabulary(rows):
    """Context words that separate the two labels best (chi-square on presence per candidate)."""
    pos, neg, np_, nn = collections.Counter(), collections.Counter(), 0, 0
    for c, y in rows:
        (pos if y else neg).update(c[3])
        np_, nn = np_ + y, nn + 1 - y
    s = {}
    for w in set(pos) | set(neg):
        a, b = pos[w], neg[w]
        if a + b >= 10:
            n, k = np_ + nn, a + b
            s[w] = n * (a * (nn - b) - b * (np_ - a)) ** 2 / (k * (n - k) * np_ * nn + 1e-9)
    return sorted(sorted(s), key=lambda w: -s[w])[:N_WORDS]


def matrix(cands, vocab):
    idx = {w: j for j, w in enumerate(vocab)}
    X = np.zeros((len(cands), len(td.SHAPE) + len(vocab)), dtype=np.float32)
    for i, c in enumerate(cands):
        X[i, :len(td.SHAPE)] = c[2]
        for w in c[3]:
            j = idx.get(w)
            if j is not None:
                X[i, len(td.SHAPE) + j] = 1
    return X


class Scaled:
    def __init__(self, m):
        self.m, self.s = m, StandardScaler()

    def fit(self, X, y):
        self.m.fit(self.s.fit_transform(X), y)
        return self

    def predict_proba(self, X):
        return self.m.predict_proba(self.s.transform(X))


def gbdt(trees, leaves):
    return lgb.LGBMClassifier(n_estimators=trees, num_leaves=leaves, learning_rate=0.08, min_child_samples=30, reg_lambda=5.0,
                              subsample=0.8, subsample_freq=1, colsample_bytree=0.5, random_state=SEED, n_jobs=4, verbose=-1,
                              deterministic=True, force_row_wise=True)


MODELS = {
    "logistic regression (C=0.01)": lambda: Scaled(LogisticRegression(C=0.01, max_iter=2000)),
    "logistic regression (C=1)": lambda: Scaled(LogisticRegression(C=1.0, max_iter=2000)),
    "neural network (32)": lambda: Scaled(MLPClassifier((32,), alpha=1.0, early_stopping=True, random_state=SEED)),
    "decision trees (100 x 8)": lambda: gbdt(100, 8),
    "decision trees (200 x 16)": lambda: gbdt(200, 16),
}


def fit(make, docs, r):
    """Two rounds: a random sample of candidates per document, then the worst false alarms are added."""
    first, rest = [], []
    for d in docs:
        rows = list(zip(d["c"], d["cy"]))
        pos = [x for x in rows if x[1]]
        neg = [x for x in rows if not x[1]]
        r.shuffle(neg)
        first += pos + neg[:PER_DOC]
        rest += neg[PER_DOC:]
    vocab = vocabulary(first)
    y = np.array([x[1] for x in first])
    X = matrix([x[0] for x in first], vocab)
    m = make().fit(X, y)
    if rest:
        p = np.concatenate([m.predict_proba(matrix([x[0] for x in rest[i:i + 50000]], vocab))[:, 1] for i in range(0, len(rest), 50000)])
        hard = [rest[i] for i in np.argsort(-p, kind="stable")[:len(first) // 4]]
        X = np.vstack([X, matrix([x[0] for x in hard], vocab)])
        y = np.concatenate([y, np.zeros(len(hard), dtype=int)])
        m = make().fit(X, y)
    return m, vocab


def doc_scores(m, vocab, docs):
    flat = [c for d in docs for c in d["c"]]
    p = np.concatenate([m.predict_proba(matrix(flat[i:i + 50000], vocab))[:, 1] for i in range(0, len(flat), 50000)]) if flat else []
    out, k = [], 0
    for d in docs:
        n = len(d["c"])
        out.append(float(max(p[k:k + n])) if n else 0.0)
        k += n
    return out


def f1(y, p):
    tp = sum(a and b for a, b in zip(y, p))
    return 2 * tp / (sum(y) + sum(p)) if tp else 0.0


def best_threshold(y, s):
    ts = [i / 100 for i in range(5, 100)]
    fs = [f1(y, [v >= t for v in s]) for t in ts]
    top = max(fs)
    good = [t for t, f in zip(ts, fs) if f >= top - 1e-9]
    return good[len(good) // 2], top


# ------------------------------------------------------------------ export
def export(name, m, vocab, threshold, path):
    d = m.booster_.dump_model()

    def node(n):
        if "leaf_value" in n:
            return round(n["leaf_value"], 5)
        return [n["split_feature"], float("%.6g" % n["threshold"]), node(n["left_child"]), node(n["right_child"])]
    data = {"name": name, "threshold": threshold, "features": td.SHAPE, "context_words": vocab, "bias": 0.0,
            "trees": [node(t["tree_structure"]) for t in d["tree_info"]]}
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    return data


def model_file(name):
    return os.path.join(HERE, "%s_model.json" % name.lower())


def synthetic(template_set, seed, tmp):
    """Training files of one template set, with the fold that leaves out their kind."""
    folder = os.path.join(tmp, template_set)
    g.generate(seed, folder, {k: v * SCALE for k, v in g.PILOT_COUNTS.items()}, g.LANGS, template_set=template_set)
    docs = load_corpus(folder)
    tf = template_fold(template_set)
    for d in docs:
        d["fold"] = tf[d["template"]]
    return docs


class Run:
    """Cross-validation over one training set."""

    def __init__(self, name, syn, bg):
        self.name, self.syn, self.bg, self.docs = name, syn, bg, syn + bg
        self.y = [d["y"] for d in self.docs]
        self.rows = []
        self.missed = sum(1 for d in syn if d["y"] and not any(d["cy"]))
        print("%s: %d synthetic files, %d public documents, %d candidates (%d positive), %d sensitive files without a candidate" % (
            name, len(syn), len(bg), sum(len(d["c"]) for d in self.docs), sum(sum(d["cy"]) for d in self.docs), self.missed), flush=True)

    def cv(self, make, folds_of=lambda d: d["fold"], train_bg=True):
        s, models = {}, []
        for k in range(FOLDS):
            tr = [d for d in self.docs if folds_of(d) != k and (train_bg or d["template"] != "background")]
            m, v = fit(make, tr, random.Random(SEED + k))
            models.append((m, v))
            te = [d for d in self.docs if folds_of(d) == k]
            s.update({id(d): x for d, x in zip(te, doc_scores(m, v, te))})
        return [s[id(d)] for d in self.docs], models

    def record(self, model, split, s):
        y, n = self.y, len(self.syn)
        t, f = best_threshold(y, s)
        p = [int(v >= t) for v in s]
        tp = sum(1 for i in range(n) if y[i] and p[i])
        self.rows.append({
            "detector": self.name, "model": model, "split": split, "threshold": t, "F1_all": "%.3f" % f,
            "F1_synthetic": "%.3f" % f1(y[:n], p[:n]), "recall_synthetic": "%.3f" % (tp / sum(y)),
            "false_alarms_synthetic": "%.3f" % (sum(p[i] for i in range(n) if not y[i]) / (n - sum(y))),
            "false_alarms_public": "%.3f" % (sum(p[n:]) / len(self.bg)), "chosen": ""})
        print(self.rows[-1], flush=True)
        return f, t


def judge(corpus, name, template_set, exported, thr, out=None):
    """Each file of a test corpus is judged by the fold model that has not seen its template."""
    folder = os.path.join(HERE, "corpus", corpus)
    tf = template_fold(template_set)
    out = out or os.path.join(HERE, "outputs", corpus, "%s.csv" % name)
    with open(out, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["id", "prediction", "seconds", "evidence"])
        w.writeheader()
        for x in json.load(open(os.path.join(folder, "manifest.json"), encoding="utf-8")):
            k, times = tf[x["template"]], []
            for _ in range(3):
                t1 = time.perf_counter()
                sc = td.score(detectors.extract_text(os.path.join(folder, x["path"])), exported[k])
                times.append(time.perf_counter() - t1)
            w.writerow({"id": x["id"], "prediction": int(sc[0] >= thr), "seconds": "%.6f" % statistics.median(times),
                        "evidence": "p=%.2f line %d (fold model %d)" % (sc[0], sc[1], k)})


def finish(run, chosen, f, thr, fold_models, tmp):
    """Export the fold models and the final model (trained on everything) and check the export."""
    exported = [export(run.name, m, v, thr, os.path.join(tmp, "fold%d.json" % k)) for k, (m, v) in enumerate(fold_models)]
    m, v = fit(MODELS[chosen], run.docs, random.Random(SEED))
    data = export(run.name, m, v, thr, model_file(run.name))
    some = random.Random(1).sample([c for d in run.docs for c in d["c"]], 2000)
    ref = m.predict_proba(matrix(some, v))[:, 1]
    diff = max(abs(td.probability(data, c[2], c[3]) - p) for c, p in zip(some, ref))
    assert diff < 0.01, "exported model differs from LightGBM by %.4f" % diff
    names, gain = td.SHAPE + v, m.booster_.feature_importance("gain")
    info = {"synthetic_files": len(run.syn), "file_kinds": len({d["template"] for d in run.syn}), "public_documents": len(run.bg),
            "candidates": sum(len(d["c"]) for d in run.docs), "positive_candidates": sum(sum(d["cy"]) for d in run.docs),
            "model": chosen, "threshold": thr, "cv_F1_all": round(f, 3),
            "model_file_kb": round(os.path.getsize(model_file(run.name)) / 1024, 1), "sensitive_files_without_candidate": run.missed,
            "most_used_features": [names[i] for i in np.argsort(-gain)[:20]]}
    return exported, info


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--background", required=True)
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="d5train_")
    bg = load_background(os.path.join(a.background, "train"))

    # ---------------------------------------------------------------- D5: the base file kinds only
    run = Run("D5", synthetic("base", SEED, tmp), bg)
    tried = {}
    for name, make in MODELS.items():
        s, ms = run.cv(make)
        tried[name] = run.record(name, "held-out file kinds", s) + (ms,)
    chosen = max(tried, key=lambda k: tried[k][0])
    if not chosen.startswith("decision"):
        raise SystemExit("the best model is not a tree model: add its export to trained_detector.py first")
    for x in run.rows:
        x["chosen"] = "yes" if x["model"] == chosen else ""
    rr = random.Random(SEED)
    rnd = {id(d): rr.randrange(FOLDS) for d in run.docs}
    run.record(chosen, "random files (kinds seen in training)", run.cv(MODELS[chosen], lambda d: rnd[id(d)])[0])
    run.record(chosen + ", no public documents in training", "held-out file kinds", run.cv(MODELS[chosen], train_bg=False)[0])
    exported, info = finish(run, chosen, *tried[chosen], tmp)
    judge("pilot", "D5", "base", exported, tried[chosen][1])

    # ---------------------------------------------------------------- D5b: both sets of file kinds, same settings
    run2 = Run("D5b", run.syn + synthetic("unseen", SEED_B, tmp), bg + load_background(os.path.join(a.background, "train2")))
    s, ms = run2.cv(MODELS[chosen])
    f, thr = run2.record(chosen, "held-out file kinds", s)
    run2.rows[-1]["chosen"] = "yes"
    exported, info2 = finish(run2, chosen, f, thr, ms, tmp)
    judge("pilot", "D5b", "base", exported, thr)
    judge("unseen", "D5b", "unseen", exported, thr)

    rows = run.rows + run2.rows
    with open(os.path.join(OUT, "cv.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    info = {"seeds": [SEED, SEED_B], "D5": info, "D5b": info2, "versions": {
        "python": sys.version.split()[0], "lightgbm": lgb.__version__, "scikit-learn": sklearn.__version__, "numpy": np.__version__}}
    with open(os.path.join(OUT, "training_info.json"), "w", encoding="utf-8") as fh:
        json.dump(info, fh, ensure_ascii=False, indent=1)
    shutil.rmtree(tmp)
    print(json.dumps(info, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
