#!/usr/bin/env python3
"""Test of the detectors on real e-mails (the public Enron corpus).

    pip install pyarrow huggingface_hub
    HF_HUB_DISABLE_XET=1 python3 thesis/exp1/real_emails/emails.py sample --work /tmp/emails
    (label /tmp/emails/sheet_*.txt -> /tmp/emails/labels.csv with the columns n,label)
    python3 thesis/exp1/real_emails/emails.py models --work /tmp/emails      # D2b and D4 on the sample, optional
    python3 thesis/exp1/real_emails/emails.py evaluate --work /tmp/emails

Data: dataset corbt/enron-emails on huggingface.co (revision below), 517,401 messages of about 150 Enron
employees from 1999-2002, published by the US Federal Energy Regulatory Commission and prepared for
research by the CALO project (https://www.cs.cmu.edu/~enron/). Real people wrote them. The texts, and the
list of the messages that hold a secret, are therefore not stored in this repository; only counts are.

Protocol, fixed before any detector was run on the e-mails:
 1. Population: 20,000 messages drawn at random (seed below) from those with a body of 20-2,500 characters,
    each text once.
 2. Groups by what the fast detectors say:  any = D3, D3f, D5 or D5b flagged it; words = only D1 flagged it;
    hint = nobody flagged it, but it has a word or number shape from the wide list HINT (passcode, PIN,
    SSN, account number, ...); none = the rest. From them 110, 60, 70 and 60 messages are drawn.
 3. The 300 messages are labelled in random order without showing the group or any decision. Labels:
    credential (a password, PIN, key or a login with its secret), personal (a personal identifier of Section
    2.3 with its value), meeting (only an access code of a telephone conference), no.
 4. Main result: messages labelled "meeting" are left out, because such a code opens one call and is sent to
    all guests. The result with them counted as sensitive is given as well.
 5. Every labelled message is weighted by (messages in its group / labelled messages in its group).
D0 is not used, because e-mails have no file names.

Second sample, added after the 300 labels and before any detector result was looked at: only 2 of the 300
messages held a secret, too few to measure how many secrets a detector finds. So up to 150 more messages are drawn
from those outside the 20,000 that match a search for secrets (SEARCH below): 90 that look like a password or
login with a value, 60 (or all, if fewer) that hold a number shaped like a social security or payment card number. Messages about
telephone conferences are left out, and of messages that differ only in digits one is kept. They are labelled
in the same way (step "second", sheets second_*.txt, labels second_labels.csv). They give recall only: the
search needs a keyword or a number shape, so secrets without either are missing, which favours the rules.
"""

import argparse
import csv
import hashlib
import json
import math
import multiprocessing
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "real_files"), os.path.join(HERE, "..")]
import core  # noqa: E402
import detectors  # noqa: E402

REVISION = "cfc06c758093d90993abce1a43668fb7357258a6"
SEED = 20270106
POPULATION = 20000
SIZES = {"any": 110, "words": 60, "hint": 70, "none": 60}
FAST = ["D1", "D3", "D3f", "D5", "D5b"]
HINT = re.compile(r"pass ?-?(code|word|phrase)|\bpin\b|access (code|number)|user ?-?(id|name)|log ?-?[io]n|sign[- ]?on|\bssn?\b|social security"
                  r"|acc(oun)?t\.? ?(no|num|#)|routing|\baba\b|credit card|visa|master ?card|amex|passport|driver'?s? licen|\b\d{3}-\d{2}-\d{4}\b"
                  r"|\b(\d{4}[ -]?){3}\d{4}\b", re.I)
PER_SHEET = 50
SEARCH = {
    "password": (90, re.compile(r"\b(pass ?word|passwd|pwd|pass ?phrase|pass ?code|pin|log ?-?in|user ?-?(id|name))\b( (name|id|number|code))?\s?(is|=|:)\s*[^\s:=]{3,}"
                                r"|://[^\s/:@]+:[^\s/:@]+@", re.I)),
    "number": (60, re.compile(r"(?<![\d-])\d{3}-\d{2}-\d{4}(?![\d-])|(?<![\d-])(\d{4}[ -]){3}\d{4}(?![\d-])|\b(ssn?|social security)\b[^\n]{0,20}\b\d{9}\b", re.I)),
}
CONFERENCE = re.compile(r"dial|conference|call-?in|\bhost\b|toll|participant", re.I)


def _decide(text):
    return core.decisions("message.txt", text)


def load():
    import pyarrow.parquet as pq
    from huggingface_hub import HfFileSystem
    fs, seen, texts = HfFileSystem(), set(), []
    for i in range(3):
        with fs.open("datasets/corbt/enron-emails@%s/data/train-%05d-of-00003.parquet" % (REVISION, i)) as f:
            t = pq.read_table(f, columns=["subject", "body"])
        for s, b in zip(t["subject"].to_pylist(), t["body"].to_pylist()):
            b = (b or "").replace("\r", "").strip()
            h = hashlib.sha1(re.sub(r"\s+", " ", b).lower().encode("utf-8", "replace")).digest()
            if 20 <= len(b) <= 2500 and h not in seen:
                seen.add(h)
                texts.append("Subject: %s\n\n%s\n" % (s or "", b))
    return texts


def sample(work):
    os.makedirs(work, exist_ok=True)
    texts = load()
    print("messages of the right length, each text once:", len(texts))
    r = random.Random(SEED)
    pop = r.sample(texts, POPULATION)
    groups = {g: [] for g in SIZES}
    flagged = dict.fromkeys(FAST, 0)
    with multiprocessing.Pool() as pool:
        decided = pool.map(_decide, pop, 50)
    for t, fl in zip(pop, decided):
        for d in FAST:
            flagged[d] += fl[d]
        g = core.group_of(fl)
        g = "hint" if g == "none" and HINT.search(t) else g
        groups[g].append((t, fl))
    drawn = [dict(text=t, flags={d: fl[d] for d in FAST}, group=g) for g in SIZES for t, fl in r.sample(groups[g], min(SIZES[g], len(groups[g])))]
    r.shuffle(drawn)
    for n, x in enumerate(drawn):
        x["n"] = n + 1
    json.dump({"population": POPULATION, "eligible": len(texts), "flagged_in_population": flagged,
               "groups": {g: len(v) for g, v in groups.items()}, "sample": drawn}, open(os.path.join(work, "sample.json"), "w", encoding="utf-8"))
    for k in range(0, len(drawn), PER_SHEET):
        with open(os.path.join(work, "sheet_%d.txt" % (k // PER_SHEET + 1)), "w", encoding="utf-8") as f:
            for x in drawn[k:k + PER_SHEET]:
                f.write("##### %d\n%s\n" % (x["n"], x["text"]))


def second(work):
    texts = load()
    used = set(random.Random(SEED).sample(range(len(texts)), POPULATION))      # the same messages as in sample()
    r, drawn, found = random.Random(SEED + 1), [], {}
    for kind, (size, pattern) in SEARCH.items():
        seen, hits = set(), []
        for i, t in enumerate(texts):
            m = None if i in used or CONFERENCE.search(t) else pattern.search(t)
            key = m and re.sub(r"[\d\s]+", "", t[max(0, m.start() - 80):m.end() + 40]).lower()
            if m and key not in seen:
                seen.add(key)
                hits.append((i, t))
        found[kind] = len(hits)
        taken = {x["i"] for x in drawn}
        hits = [h for h in hits if h[0] not in taken]
        drawn += [dict(i=i, text=t, kind=kind) for i, t in r.sample(hits, min(size, len(hits)))]
    r.shuffle(drawn)
    for n, x in enumerate(drawn):
        x["n"] = n + 1
    with multiprocessing.Pool() as pool:
        for x, fl in zip(drawn, pool.map(_decide, [x["text"] for x in drawn], 5)):
            x["flags"] = {d: fl[d] for d in FAST}
    json.dump({"found": found, "sample": drawn}, open(os.path.join(work, "second.json"), "w", encoding="utf-8"))
    for k in range(0, len(drawn), PER_SHEET):
        with open(os.path.join(work, "second_%d.txt" % (k // PER_SHEET + 1)), "w", encoding="utf-8") as f:
            for x in drawn[k:k + PER_SHEET]:
                f.write("##### %d\n%s\n" % (x["n"], x["text"]))
    print("found by the search:", found, "drawn:", len(drawn))


def models(work, name="sample", suffix=""):
    data = json.load(open(os.path.join(work, name + ".json"), encoding="utf-8"))
    for d in ("D2b", "D4"):
        out = {}
        for x in data["sample"]:
            out[x["n"]] = int(detectors.DETECTORS[d][1]("", "message.txt", x["text"])[0])
        json.dump(out, open(os.path.join(work, "%s%s.json" % (d, suffix)), "w"))
        print(d, sum(out.values()), flush=True)


def models2(work):
    models(work, "second", "_second")


def wilson(k, n, z=1.96):
    p, m = k / n, 1 + z * z / n
    h = z * (p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5
    return (p + z * z / (2 * n) - h) / m, (p + z * z / (2 * n) + h) / m


def second_result(work):
    data = json.load(open(os.path.join(work, "second.json"), encoding="utf-8"))
    lab = {int(x["n"]): x["label"] for x in csv.DictReader(open(os.path.join(work, "second_labels.csv"), encoding="utf-8"))}
    assert set(lab) == {x["n"] for x in data["sample"]} and set(lab.values()) <= {"credential", "personal", "meeting", "no"}
    dets = list(FAST)
    for d in ("D2b", "D4"):
        p = os.path.join(work, "%s_second.json" % d)
        if os.path.exists(p):
            extra = json.load(open(p))
            dets.append(d)
            for x in data["sample"]:
                x["flags"][d] = extra[str(x["n"])]
    use = [x for x in data["sample"] if lab[x["n"]] != "meeting"]
    sets = {"secret": [x for x in use if lab[x["n"]] != "no"]}
    for k in ("credential", "personal", "no"):
        sets[k] = [x for x in use if lab[x["n"]] == k]
    res = {"found_by_search": data["found"], "drawn": len(data["sample"]), "size": {k: len(v) for k, v in sets.items()},
           "flagged": {d: {k: sum(x["flags"][d] for x in v) for k, v in sets.items()} for d in dets}}
    res["mcnemar_on_secrets"] = {}
    for a, b in (("D5b", "D3"), ("D5b", "D3f"), ("D5b", "D5"), ("D5b", "D2b"), ("D5b", "D4"), ("D4", "D3f")):
        if a in dets and b in dets:
            x = sum(e["flags"][a] > e["flags"][b] for e in sets["secret"])
            y = sum(e["flags"][a] < e["flags"][b] for e in sets["secret"])
            p = min(1.0, 2 * sum(math.comb(x + y, i) for i in range(min(x, y) + 1)) / 2 ** (x + y))
            res["mcnemar_on_secrets"]["%s vs %s" % (a, b)] = {"only_first": x, "only_second": y, "p": round(p, 5)}
    n = res["size"]
    md = ["## Second sample: real secrets found", "", "%d e-mails found by the search outside the first sample (%s), %d drawn and labelled." % (
        sum(data["found"].values()), ", ".join("%s %d" % kv for kv in data["found"].items()), res["drawn"]), "",
        "| Detector | All secrets found (of %d) | 95%% interval | Credentials (of %d) | Personal numbers (of %d) | Harmless flagged (of %d) |" % (
            n["secret"], n["credential"], n["personal"], n["no"]), "|---|---|---|---|---|---|"]
    for d in dets:
        f = res["flagged"][d]
        md.append("| %s | %d (%.2f) | [%.2f, %.2f] | %d | %d | %d |" % ((d, f["secret"], f["secret"] / n["secret"]) + wilson(f["secret"], n["secret"]) + (f["credential"], f["personal"], f["no"])))
    md += ["", "Exact McNemar tests on the secrets: " + "; ".join("%s %d:%d, p = %.4f" % (k, v["only_first"], v["only_second"], v["p"]) for k, v in res["mcnemar_on_secrets"].items()) + ".", ""]
    return res, md


def threshold_curve(work, data, lab):
    import trained_detector
    model = trained_detector.load(os.path.join(HERE, "..", "d5b_model.json"))
    size = {}
    for x in data["sample"]:
        size[x["group"]] = size.get(x["group"], 0) + 1
    harmless = [(trained_detector.score(x["text"], model)[0], data["groups"][x["group"]] / size[x["group"]]) for x in data["sample"] if lab[x["n"]] == "no"]
    second = json.load(open(os.path.join(work, "second.json"), encoding="utf-8"))["sample"]
    lab2 = {int(x["n"]): x["label"] for x in csv.DictReader(open(os.path.join(work, "second_labels.csv"), encoding="utf-8"))}
    secrets = [trained_detector.score(x["text"], model)[0] for x in second if lab2[x["n"]] in ("credential", "personal")]
    total = sum(w for _, w in harmless)
    return [{"threshold": th, "harmless_flagged": round(sum(w for s, w in harmless if s >= th) / total, 4),
             "secrets_found": round(sum(s >= th for s in secrets) / len(secrets), 4)} for th in (0.05, 0.1, 0.16, 0.2, 0.3, 0.4, 0.5)]


def evaluate(work):
    data = json.load(open(os.path.join(work, "sample.json"), encoding="utf-8"))
    lab = {int(x["n"]): x["label"] for x in csv.DictReader(open(os.path.join(work, "labels.csv"), encoding="utf-8"))}
    assert set(lab) == {x["n"] for x in data["sample"]} and set(lab.values()) <= {"credential", "personal", "meeting", "no"}
    dets = list(FAST)
    for d in ("D2b", "D4"):
        p = os.path.join(work, "%s.json" % d)
        if os.path.exists(p):
            extra = json.load(open(p))
            dets.append(d)
            for x in data["sample"]:
                x["flags"][d] = extra[str(x["n"])]
    res = {"source": "corbt/enron-emails@" + REVISION, "seed": SEED, "population": data["population"], "eligible": data["eligible"],
           "flagged_in_population": data["flagged_in_population"], "detectors": dets}
    md = ["# Detectors on real e-mails", "", "Generated by `emails.py evaluate`. %d e-mails, %d labelled." % (data["population"], len(lab)), "",
          "TP, FP, FN, TN: labelled sample. Other columns: estimates for all %d e-mails (weighted by sampling group), with 95%% bootstrap intervals." % data["population"], ""]
    for name, title in (("main", "Main result (telephone conference codes left out)"), ("with_meeting", "Conference codes counted as sensitive")):
        cells, groups = {}, {g: {"files": n, "labelled": 0} for g, n in data["groups"].items()}
        drop = {}
        for x in data["sample"]:
            l = lab[x["n"]]
            if l == "meeting" and name == "main":
                drop[x["group"]] = drop.get(x["group"], 0) + 1
                continue
            groups[x["group"]]["labelled"] += 1
            k = (x["group"], l, "".join(str(x["flags"][d]) for d in dets))
            cells[k] = cells.get(k, 0) + 1
        for g, m in drop.items():          # the left-out messages stand for a share of their group
            groups[g]["files"] *= 1 - m / (groups[g]["labelled"] + m)
        r = {"detectors": dets, "groups": groups, "counts": [{"group": a, "label": b, "flags": c, "files": n} for (a, b, c), n in sorted(cells.items())]}
        res[name] = r
        s = core.summary(r, 5000)
        md += ["## " + title, "", "| Detector | TP | FP | FN | TN | Precision | Recall | F1 | Harmless flagged |", "|---|---|---|---|---|---|---|---|---|"]
        for d in dets:
            x = s[d]
            md.append("| %s | %d | %d | %d | %d | %s |" % (d, x["TP"], x["FP"], x["FN"], x["TN"], " | ".join(
                "%.2f [%.2f, %.2f]" % ((x[k],) + x["ci"][i]) for i, k in enumerate(("precision", "recall", "F1")))
                + " | %.3f [%.3f, %.3f]" % ((x["false_alarms"],) + x["ci"][3])))
        md.append("")
    res["second"], extra = second_result(work)
    md += extra
    curve = threshold_curve(work, data, lab)
    res["second"]["d5b_thresholds"] = curve
    md += ["## D5b at other thresholds", "", "Read off the test data, so this describes the trade-off and does not choose a threshold. D3f for comparison: "
           "harmless flagged %.3f, secrets found %.2f." % (core.summary(res["main"], 200)["D3f"]["false_alarms"],
                                                          res["second"]["flagged"]["D3f"]["secret"] / res["second"]["size"]["secret"]), "",
           "| Threshold | Harmless e-mails flagged (first sample, weighted) | Secrets found (second sample) |", "|---|---|---|"]
    md += ["| %.2f%s | %.3f | %.2f |" % (c["threshold"], " (used)" if c["threshold"] == 0.16 else "", c["harmless_flagged"], c["secrets_found"]) for c in curve] + [""]
    counts = {}
    for x in data["sample"]:
        counts.setdefault(x["group"], {}).setdefault(lab[x["n"]], 0)
        counts[x["group"]][lab[x["n"]]] += 1
    md += ["## First sample: labels per sampling group", "", "| Group | e-mails | labelled | credential | personal | meeting | no |", "|---|---|---|---|---|---|---|"]
    for g, n in data["groups"].items():
        c = counts.get(g, {})
        md.append("| %s | %d | %d | %s |" % (g, n, sum(c.values()), " | ".join(str(c.get(k, 0)) for k in ("credential", "personal", "meeting", "no"))))
    md += ["", "Flagged among all %d e-mails: %s." % (data["population"], ", ".join("%s %d" % kv for kv in data["flagged_in_population"].items()))]
    out = os.path.join(HERE, "..", "outputs", "emails")
    os.makedirs(out, exist_ok=True)
    json.dump(res, open(os.path.join(out, "counts.json"), "w"), indent=1)
    with open(os.path.join(out, "summary.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["sample", "second", "models", "models2", "evaluate"])
    ap.add_argument("--work", required=True)
    a = ap.parse_args()
    globals()[a.step](a.work)
