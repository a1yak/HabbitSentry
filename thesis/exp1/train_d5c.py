#!/usr/bin/env python3
"""Train D5c: the detector D5b with more kinds of passwords in its training files. Needs requirements-train.txt.

    python3 thesis/exp1/fetch_background.py --out /tmp/background
    python3 thesis/exp1/train_d5c.py --background /tmp/background      # about a minute

Why: D5b misses most notes with a host, a login and a random password without a capital letter on three lines
(three_line_notes.py). In the training files of D5b every random password had capitals, so the model had learned
that a secret has them. D5c gets random passwords of five styles (STYLES) and of 8-20 instead of 10-18
characters. Everything else is as for D5b: file kinds, seeds, public documents, model settings and the way the
threshold is chosen. This was the only variant that was trained.

D5b is not changed by this script, and the corpora in corpus/ still use the old passwords.
Written: d5c_model.json; outputs/d5c/training_info.json, pilot.csv and unseen.csv (each file judged by the fold
model that has not seen its kind). test_d5c.py compares the two versions.
"""

import argparse
import json
import os
import random
import shutil
import string
import tempfile

import fakes
import train_d5 as t

LOWER, UPPER, DIGIT = string.ascii_lowercase, string.ascii_uppercase, string.digits
STYLES = [(LOWER, DIGIT, fakes.SYMBOLS), (LOWER, DIGIT), (UPPER, DIGIT), (LOWER, UPPER, DIGIT), (LOWER, UPPER, DIGIT, fakes.SYMBOLS)]
OUT = os.path.join(t.HERE, "outputs", "d5c")
MODEL = "decision trees (100 x 8)"      # chosen for D5


def random_password(r):
    """8-20 characters; each character set of the style occurs at least once."""
    sets, n = r.choice(STYLES), r.randint(8, 20)
    chars = [r.choice(s) for s in sets] + [r.choice("".join(sets)) for _ in range(n - len(sets))]
    r.shuffle(chars)
    return "".join(chars)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--background", required=True)
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    fakes.random_password = random_password
    tmp = tempfile.mkdtemp(prefix="d5ctrain_")
    bg = [d for part in ("train", "train2") for d in t.load_background(os.path.join(a.background, part))]
    run = t.Run("D5c", t.synthetic("base", t.SEED, tmp) + t.synthetic("unseen", t.SEED_B, tmp), bg)
    s, fold_models = run.cv(t.MODELS[MODEL])
    f, thr = run.record(MODEL, "held-out file kinds", s)
    exported, info = t.finish(run, MODEL, f, thr, fold_models, tmp)
    for corpus, kinds in (("pilot", "base"), ("unseen", "unseen")):
        t.judge(corpus, "D5c", kinds, exported, thr, os.path.join(OUT, corpus + ".csv"))
    info["cross_validation"] = {k: v for k, v in run.rows[0].items() if k not in ("detector", "chosen")}
    with open(os.path.join(OUT, "training_info.json"), "w", encoding="utf-8") as fh:
        json.dump(info, fh, ensure_ascii=False, indent=1)
    shutil.rmtree(tmp)
    print(json.dumps(info, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
