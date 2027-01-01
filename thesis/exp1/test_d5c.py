#!/usr/bin/env python3
"""Compare the trained detectors D5b and D5c (the same model with more kinds of passwords in training).

    python3 thesis/exp1/test_d5c.py [--background /tmp/background] [--emails /tmp/emails] [--documents LIST.txt]

1. Notes: 500 made-up notes for each of 7 layouts and 5 password styles. The password makers are those of D5c's
   training or close to them, so the styles are known to D5c; the layouts are not made from a training template.
2. The corpora pilot and unseen (fold models, from outputs/).
3. Real text: the part "test" of fetch_background.py, the labelled Enron e-mails (the work folder of
   real_emails/emails.py with both label files) and the documents named in LIST.txt, one path per line. All of it had
   been seen with D5b before D5c was made, so this compares the versions and is not an independent test of D5c.
Writes outputs/d5c/comparison.csv (counts only). Options that are not given keep their old rows.
"""

import argparse
import csv
import json
import os
import random
import string
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "v3")]
import trained_detector as td  # noqa: E402

N, SEED = 500, 20270108
VERSIONS = ("D5b", "D5c")
LOWER, UPPER, DIGIT, SYMBOL = string.ascii_lowercase, string.ascii_uppercase, string.digits, "!@#$%^&*?-_+"
WORDS = ["saule", "vasara", "namas", "katinas", "winter", "garden", "monkey", "coffee", "silver", "rudens", "berzas", "tiger", "summer", "river"]
HOSTS = ["karambola.example.lt", "web12.hosting.example.com", "mail.imone.example", "cp.example.net", "vps3.example.org", "192.0.2.40", "db.svetaine.test"]
LOGINS = ["simona_web", "admin", "jonas", "mantas.k", "info", "root", "petras84", "r.kazlauskas"]
SERVICES = ["gmail", "mano bankas", "router", "работа", "steam", "vpn", "darbas", "forum"]
STYLES = {"random, no capital": (LOWER, DIGIT, SYMBOL), "random, no symbol": (LOWER, UPPER, DIGIT), "random, all kinds": (LOWER, UPPER, DIGIT, SYMBOL),
          "word, digits": None, "Word, digits, symbol": None}
LAYOUTS = {
    "host, login, password on three lines": "{h}\n{l}\n{p}\n",
    "the same with blank lines": "{h}\n\n{l}\n\n{p}\n",
    "the same in a longer note": "Buy milk\ncall Petras on Friday\n\n{h}\n{l}\n{p}\n\nrent due on the 5th\n",
    "service name, login, password on three lines": "{s}\n{l}\n{p}\n",
    "login and password on two lines": "{l}\n{p}\n",
    "one line with spaces": "{h} {l} {p}\n",
    "one line with slashes": "{h} / {l} / {p}\n",
}


def password(style, r):
    sets = STYLES[style]
    if sets is None:
        w, n = r.choice(WORDS), str(r.randint(10, 2026))
        return w.capitalize() + n + r.choice("!?*#") if style.startswith("W") else w + n
    c = [r.choice(s) for s in sets] + [r.choice("".join(sets)) for _ in range(r.randint(10, 20) - len(sets))]
    r.shuffle(c)
    return "".join(c)


def emails(work):
    """(rows for harmless e-mails, weighted to all 20,000; rows for the secrets of the second sample)"""
    lab = [{int(x["n"]): x["label"] for x in csv.DictReader(open(os.path.join(work, f), encoding="utf-8"))} for f in ("labels.csv", "second_labels.csv")]
    a, b = (json.load(open(os.path.join(work, f), encoding="utf-8")) for f in ("sample.json", "second.json"))
    size = {}
    for x in a["sample"]:
        size[x["group"]] = size.get(x["group"], 0) + 1
    harmless = [(x["text"], a["groups"][x["group"]] / size[x["group"]]) for x in a["sample"] if lab[0][x["n"]] == "no"]
    return harmless, {k: [x["text"] for x in b["sample"] if lab[1][x["n"]] == k] for k in ("credential", "personal")}


def main():
    ap = argparse.ArgumentParser()
    for o in ("background", "emails", "documents"):
        ap.add_argument("--" + o)
    a = ap.parse_args()
    models = {v: td.load(os.path.join(HERE, "%s_model.json" % v.lower())) for v in VERSIONS}
    path = os.path.join(HERE, "outputs", "d5c", "comparison.csv")
    rows = {}
    if os.path.exists(path):
        rows = {(x["test"], x["part"]): x for x in csv.DictReader(open(path, encoding="utf-8"))}

    def add(test, part, texts, weights=None):
        flags = {v: [td.detect(t, m) for t in texts] for v, m in models.items()}
        w = weights or [1] * len(texts)
        rows[(test, part)] = dict({"test": test, "part": part, "texts": len(texts)},
                                  **{k: x for v in VERSIONS for k, x in ((v + "_flagged", sum(flags[v])), (v + "_share", "%.3f" % (sum(f * y for f, y in zip(flags[v], w)) / sum(w))))})
        print(*rows[(test, part)].values(), sep=" | ", flush=True)

    for layout, form in LAYOUTS.items():
        for style in STYLES:
            r = random.Random(SEED)
            add("notes: " + layout, style, [form.format(h=r.choice(HOSTS), l=r.choice(LOGINS), s=r.choice(SERVICES), p=password(style, r)) for _ in range(N)])
    for corpus in ("pilot", "unseen"):
        y = {x["id"]: int(x["label"]) for x in csv.DictReader(open(os.path.join(HERE, "corpus", corpus, "manifest.csv"), encoding="utf-8"))}
        files = {"D5b": os.path.join(HERE, "outputs", corpus, "D5b.csv"), "D5c": os.path.join(HERE, "outputs", "d5c", corpus + ".csv")}
        p = {v: {x["id"]: int(x["prediction"]) for x in csv.DictReader(open(f, encoding="utf-8"))} for v, f in files.items()}
        for part, want in (("sensitive files", 1), ("harmless files", 0)):
            ids = [i for i in y if y[i] == want]
            rows[("corpus " + corpus, part)] = dict({"test": "corpus " + corpus, "part": part, "texts": len(ids)}, **{k: z for v in VERSIONS for k, z in (
                (v + "_flagged", sum(p[v][i] for i in ids)), (v + "_share", "%.3f" % (sum(p[v][i] for i in ids) / len(ids))))})
            print(*rows[("corpus " + corpus, part)].values(), sep=" | ")
    if a.background:
        docs = json.load(open(os.path.join(a.background, "test.json"), encoding="utf-8"))
        add("public documents", "held out", [open(os.path.join(a.background, "test", x["file"]), encoding="utf-8").read() for x in docs])
    if a.documents:
        from habbitsentry import contents
        texts = [contents.read_text(p) for p in open(a.documents, encoding="utf-8").read().split("\n") if p]
        add("technical documents", os.path.splitext(os.path.basename(a.documents))[0], [t for t in texts if t])
    if a.emails:
        harmless, secrets = emails(a.emails)
        add("real e-mails", "harmless (share weighted)", [t for t, _ in harmless], [w for _, w in harmless])
        for k, t in secrets.items():
            add("real e-mails", "secrets: " + k, t)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(next(iter(rows.values()))), lineterminator="\n")
        w.writeheader()
        w.writerows(rows.values())


if __name__ == "__main__":
    main()
