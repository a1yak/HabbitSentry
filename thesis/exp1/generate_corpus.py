#!/usr/bin/env python3
"""Generate a labelled synthetic corpus for Experiment 1 (thesis Section 2.3, Table 2).

Usage (from the repository root):
    python3 thesis/exp1/generate_corpus.py --seed 20261216 --out thesis/exp1/corpus/pilot
    python3 thesis/exp1/generate_corpus.py --seed 7 --out thesis/exp1/corpus/dev

Output:
    <out>/files/<NNN>/<file name>   one file per directory, so names can repeat as on real disks;
                                    NNN is an opaque number that does not reveal the class
    <out>/manifest.csv              one row per file: language, class, label, format, template,
                                    file name, SHA-256 and the number of marked sensitive values
    <out>/manifest.json             the same rows plus the marked values and their positions
    <out>/corpus_info.json          seed, counts and generator settings

Only the Python standard library and the HabbitSentry v3 source in this repository are needed.
The v3 keyword lists are used here only for the self-checks of the class definitions (C1 must
contain a credential keyword on the line of a secret or in its column header, C2 must contain none, C4 must discuss
passwords). The same seed always gives the same corpus.
"""

import argparse
import csv
import hashlib
import json
import os
import random
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, "v3"))

import fakes  # noqa: E402
import lang_data  # noqa: E402
import templates_negative  # noqa: E402
import templates_sensitive  # noqa: E402
import templates_unseen  # noqa: E402
import writers  # noqa: E402
from habbitsentry import core as v3  # noqa: E402
from tpl_common import Ctx  # noqa: E402

GENERATOR_VERSION = "1.0"
LANGS = ["en", "lt", "ru"]
CLASSES = ["C1", "C2", "C3", "C4", "C5", "C6"]
LABEL = {"C1": 1, "C2": 1, "C3": 1, "C4": 0, "C5": 0, "C6": 0}
# Table 2 of the thesis: files per class and language in the pilot (50 per language).
PILOT_COUNTS = {"C1": 8, "C2": 10, "C3": 7, "C4": 8, "C5": 5, "C6": 12}

TEMPLATES = {}
TEMPLATES.update(templates_sensitive.TEMPLATES)
TEMPLATES.update(templates_negative.TEMPLATES)
# "base" is the generator described in Section 2.3; "unseen" has other file kinds and is only for testing (D5).
TEMPLATE_SETS = {"base": (TEMPLATES, Ctx), "unseen": (templates_unseen.TEMPLATES, templates_unseen.UnseenCtx)}

IDENTIFIER_KINDS = {"personal_code", "id_document", "tax_id", "iban", "bank_account", "card_number"}


# ------------------------------------------------------------------ class self-checks
def _content_tokens(line):
    """Tokenize a line of content the way v3 tokenizes file names (camelCase, digits, accents)."""
    return v3.tokenize_filename(line)


def _has_credential_keyword(line):
    return any(v3._is_credential_token(t) for t in _content_tokens(line))


def _check_identifier(m):
    v = m["value"]
    if m["kind"] == "card_number":
        return fakes.luhn_valid(v)
    if m["kind"] == "iban":
        return fakes.iban_valid(v)
    if m["kind"] == "personal_code" and v.isdigit() and len(v) == 11:
        return fakes.lt_personal_code_valid(v)
    if m["kind"] == "personal_code" and re.fullmatch(r"\d{3}-\d{3}-\d{3} \d{2}", v):
        return fakes.snils_valid(v)
    if m["kind"] == "tax_id":
        return fakes.inn_person_valid(v)
    if m["kind"] == "bank_account":
        return True  # checked with its BIK in check_generator.py
    return True


def check_class(cls, lines, marks, fmt):
    """Return None if the file does what its class promises, else a reason string."""
    sens = [m for m in marks if m["role"] == "sensitive"]
    if LABEL[cls] == 0 and sens:
        return "negative class with a marked sensitive value"
    if LABEL[cls] == 1 and not sens:
        return "positive class without a marked sensitive value"
    if cls == "C1":
        ok = any(any(m["value"] in l for m in sens) and _has_credential_keyword(l) for l in lines)
        # in a table the keyword is the column header of the secret
        ok = ok or (fmt == "csv" and _has_credential_keyword(lines[0]))
        if not ok:
            return "C1: no credential keyword on the line of a secret"
    if cls == "C2":
        bad = [l for l in lines if _has_credential_keyword(l)]
        if bad:
            return "C2: credential keyword found: %r" % bad[0]
    if cls == "C3":
        if not any(m["kind"] in IDENTIFIER_KINDS for m in sens):
            return "C3: no personal identifier"
        if not all(_check_identifier(m) for m in sens):
            return "C3: identifier with an invalid check digit"
    if cls == "C4" and not any(_has_credential_keyword(l) for l in lines):
        return "C4: the document does not discuss passwords"
    return None


# ------------------------------------------------------------------ positions of marked values
def locate(lines, marks):
    """Line (1-based) and character offsets of every marked value in the final file text."""
    out = []
    for m in marks:
        pos = None
        for i, l in enumerate(lines):
            j = l.find(m["value"])
            if j >= 0:
                pos = (i + 1, j, j + len(m["value"]))
                break
        if pos is None:
            raise RuntimeError("marked value not found in file: %r" % m["value"])
        out.append({"kind": m["kind"], "role": m["role"], "value": m["value"],
                    "line": pos[0], "start": pos[1], "end": pos[2]})
    return out


# ------------------------------------------------------------------ file names
def file_name(r, lang, fmt):
    pool = lang_data.FILENAME_STEMS[lang] + lang_data.FILENAME_STEMS_SHARED
    stem = r.choice(pool)
    v = r.random()
    if v < 0.15:
        stem += " (%d)" % r.randint(1, 3)
    elif v < 0.25:
        stem += "_%d" % r.randint(2019, 2026)
    elif v < 0.30:
        stem += "_old"
    if fmt == "env" and r.random() < 0.7:
        return ".env" if r.random() < 0.5 else "%s.env" % stem.replace(" ", "_")
    return stem + writers.EXTENSIONS[fmt]


# ------------------------------------------------------------------ generation
def generate(seed, out, counts, langs, max_retries=50, template_set="base"):
    templates, ctx = TEMPLATE_SETS[template_set]
    r = random.Random(seed)
    plan = []
    for lang in langs:
        for cls in CLASSES:
            tpls = templates[cls]
            order = []
            while len(order) < counts[cls]:
                block = list(tpls)
                r.shuffle(block)
                order += block
            for name, fn, formats in order[:counts[cls]]:
                plan.append((lang, cls, name, fn, formats))
    r.shuffle(plan)  # opaque file numbers: the number does not reveal the class

    if os.path.exists(out):
        shutil.rmtree(out)
    os.makedirs(os.path.join(out, "files"))
    rows = []
    for n, (lang, cls, name, fn, formats) in enumerate(plan, start=1):
        fid = "%03d" % n
        for attempt in range(max_retries):
            fmt = r.choice(formats)
            c = ctx(r, lang, fmt)
            lines = fn(c)
            reason = check_class(cls, lines, c.marks, fmt)
            if reason is None:
                break
        else:
            raise RuntimeError("%s %s %s: %s" % (lang, cls, name, reason))
        fname = file_name(r, lang, fmt)
        d = os.path.join(out, "files", fid)
        os.makedirs(d)
        path = os.path.join(d, fname)
        final_lines = writers.write(path, fmt, lines)
        spans = locate(final_lines, c.marks)
        with open(path, "rb") as f:
            sha = hashlib.sha256(f.read()).hexdigest()
        rows.append({
            "id": fid, "path": os.path.relpath(path, out).replace(os.sep, "/"), "file_name": fname,
            "language": lang, "class": cls, "label": LABEL[cls], "format": fmt, "template": name,
            "retries": attempt, "sha256": sha,
            "n_sensitive": sum(1 for s in spans if s["role"] == "sensitive"),
            "sensitive_kinds": ";".join(sorted({s["kind"] for s in spans if s["role"] == "sensitive"})),
            "spans": spans,
        })

    cols = ["id", "path", "file_name", "language", "class", "label", "format", "template", "sha256",
            "n_sensitive", "sensitive_kinds"]
    with open(os.path.join(out, "manifest.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    with open(os.path.join(out, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=1)
    info = {"generator_version": GENERATOR_VERSION, "seed": seed, "languages": langs,
            "counts_per_language": counts, "total_files": len(rows),
            "labels": LABEL, "templates": {k: [t[0] for t in v] for k, v in templates.items()}}
    with open(os.path.join(out, "corpus_info.json"), "w", encoding="utf-8") as f:
        json.dump(info, f, ensure_ascii=False, indent=1)
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--scale", type=float, default=1.0,
                    help="multiply the Table 2 counts (e.g. 0.4 for a smaller development set)")
    ap.add_argument("--langs", default=",".join(LANGS))
    ap.add_argument("--templates", default="base", choices=sorted(TEMPLATE_SETS),
                    help="base: the file kinds of Section 2.3; unseen: other file kinds, for testing only")
    a = ap.parse_args()
    counts = {k: max(1, round(v * a.scale)) for k, v in PILOT_COUNTS.items()}
    rows = generate(a.seed, a.out, counts, a.langs.split(","), template_set=a.templates)
    by = {}
    for row in rows:
        by[(row["language"], row["class"])] = by.get((row["language"], row["class"]), 0) + 1
    print("%d files written to %s" % (len(rows), a.out))
    for lang in a.langs.split(","):
        print("  %s: %s" % (lang, ", ".join("%s=%d" % (c, by.get((lang, c), 0)) for c in CLASSES)))


if __name__ == "__main__":
    main()
