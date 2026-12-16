#!/usr/bin/env python3
"""Self-checks of the Experiment 1 generator (run before generating the pilot corpus).

    python3 thesis/exp1/check_generator.py

Checks:
 1. the check-digit functions accept published example values and reject altered ones;
 2. two runs with the same seed give byte-identical corpora, and another seed gives a different one;
 3. the corpus has the Table 2 counts per language and class (50 files per language, 150 in total);
 4. every marked value is found at the recorded line and offsets of the file as a reader sees it
    (text files line by line, .docx files paragraph by paragraph);
 5. class rules hold for every file (the same rules the generator enforces, re-checked from disk):
    negatives have no marked value; C2 contains no v3 credential keyword; identifiers have valid
    check digits;
 6. every .docx file is a valid ZIP package with a parseable word/document.xml;
 7. host names use only reserved domains and IP addresses only documentation ranges.
Exit code 0 if every check passes.
"""

import collections
import hashlib
import json
import os
import random
import re
import sys
import tempfile
import zipfile
import xml.dom.minidom

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import fakes  # noqa: E402
import generate_corpus as g  # noqa: E402
import writers  # noqa: E402

FAILS = []


def check(cond, msg):
    if not cond:
        FAILS.append(msg)


def read_lines(path, fmt):
    if fmt == "docx":
        return writers.read_docx_text(path)
    with open(path, encoding="utf-8") as f:
        return f.read().split("\n")


def tree_hash(root):
    h = hashlib.sha256()
    for dp, _, fs in sorted(os.walk(root)):
        for f in sorted(fs):
            p = os.path.join(dp, f)
            h.update(os.path.relpath(p, root).encode())
            with open(p, "rb") as fh:
                h.update(fh.read())
    return h.hexdigest()


def main():
    # 1. check digits on published examples
    check(fakes.luhn_valid("4111 1111 1111 1111"), "Luhn: documented test card rejected")
    check(not fakes.luhn_valid("4111 1111 1111 1112"), "Luhn: altered number accepted")
    check(fakes.iban_valid("GB82 WEST 1234 5698 7654 32"), "IBAN: ECBS example rejected")
    check(fakes.iban_valid("LT12 1000 0111 0100 1000"), "IBAN: LT example rejected")
    check(not fakes.iban_valid("LT12 1000 0111 0100 1001"), "IBAN: altered LT accepted")
    # Lithuanian personal code: published example 33309240064
    check(fakes.lt_personal_code_valid("33309240064"), "LT personal code: example rejected")
    check(not fakes.lt_personal_code_valid("33309240065"), "LT personal code: altered accepted")
    # SNILS: published example 112-233-445 95
    check(fakes.snils_valid("112-233-445 95"), "SNILS: example rejected")
    check(not fakes.snils_valid("112-233-445 96"), "SNILS: altered accepted")
    # 12-digit INN: example 500100732259
    check(fakes.inn_person_valid("500100732259"), "INN: example rejected")
    check(not fakes.inn_person_valid("500100732258"), "INN: altered accepted")
    # Russian account key: generated accounts verify against their BIK
    rr = random.Random(0)
    for _ in range(200):
        bik = fakes.ru_bik(rr)
        check(fakes.ru_account_valid(bik, fakes.ru_account(rr, bik)), "RU account key invalid")

    tmp = tempfile.mkdtemp(prefix="exp1check_")
    a, b, c = (os.path.join(tmp, x) for x in "abc")
    g.generate(11, a, g.PILOT_COUNTS, g.LANGS)
    g.generate(11, b, g.PILOT_COUNTS, g.LANGS)
    g.generate(12, c, g.PILOT_COUNTS, g.LANGS)
    # 2. reproducibility
    check(tree_hash(a) == tree_hash(b), "same seed gave different corpora")
    check(tree_hash(a) != tree_hash(c), "different seeds gave the same corpus")

    rows = json.load(open(os.path.join(a, "manifest.json"), encoding="utf-8"))
    # 3. counts
    cnt = collections.Counter((x["language"], x["class"]) for x in rows)
    for lang in g.LANGS:
        for cls, n in g.PILOT_COUNTS.items():
            check(cnt[(lang, cls)] == n, "count %s %s = %d, expected %d" % (lang, cls, cnt[(lang, cls)], n))
    check(len(rows) == 150, "total %d files" % len(rows))

    reserved = re.compile(r"^((?:[\w-]+\.)*(example\.(com|org|net)|[\w-]+\.test)|"
                          r"(192\.0\.2|198\.51\.100|203\.0\.113)\.\d+)(:\d+)?$")
    for x in rows:
        p = os.path.join(a, x["path"])
        lines = read_lines(p, x["format"])
        # 4. positions
        for s in x["spans"]:
            ok = s["line"] - 1 < len(lines) and lines[s["line"] - 1][s["start"]:s["end"]] == s["value"]
            check(ok, "%s: span %s not at line %d" % (x["id"], s["kind"], s["line"]))
        # 5. class rules
        marks = [{"kind": s["kind"], "role": s["role"], "value": s["value"]} for s in x["spans"]]
        reason = g.check_class(x["class"], lines, marks, x["format"])
        check(reason is None, "%s: %s" % (x["id"], reason))
        check(x["label"] == g.LABEL[x["class"]], "%s: wrong label" % x["id"])
        # 6. docx validity
        if x["format"] == "docx":
            try:
                with zipfile.ZipFile(p) as z:
                    check(z.testzip() is None, "%s: corrupt zip" % x["id"])
                    xml.dom.minidom.parseString(z.read("word/document.xml"))
            except Exception as e:  # noqa: BLE001
                check(False, "%s: docx error %s" % (x["id"], e))
        # 7. reserved hosts
        for s in x["spans"]:
            if s["kind"] == "host":
                check(bool(reserved.match(s["value"])), "%s: non-reserved host %s" % (x["id"], s["value"]))
        for s in x["spans"]:
            if s["kind"] == "connection_string":
                h = re.search(r"@([^:/]+)", s["value"]).group(1)
                check(bool(reserved.match(h)), "%s: non-reserved host in %s" % (x["id"], s["value"]))

    kinds = collections.Counter(s["kind"] for x in rows for s in x["spans"] if s["role"] == "sensitive")
    fmts = collections.Counter(x["format"] for x in rows)
    print("files: %d; formats: %s" % (len(rows), dict(fmts)))
    print("marked sensitive values by kind: %s" % dict(kinds))
    if FAILS:
        print("FAILED (%d):" % len(FAILS))
        for f in FAILS[:50]:
            print("  -", f)
        return 1
    print("all generator checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
