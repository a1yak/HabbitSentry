"""D5: the trained detector of Experiment 1 (inference part, Python standard library only).

In the app this is an unchanged copy of thesis/exp1/trained_detector.py, apart from this paragraph and
the name of the model file, d5c_model.json. validation/content_cases.py compares the two.

D5 finds candidate strings in the text of a file, describes every candidate by numbers (its shape and
the words around it) and lets a trained model give each candidate the probability that it is a secret
or a personal identifier. The file is flagged when the highest probability reaches the threshold.
What makes a candidate suspicious is learned from labelled examples by train_d5.py; no keyword list
and no decision rule is written here. Two things are fixed by hand: which strings are looked at
(candidates) and which properties are measured (features), among them whether the check digits of
a number are valid.

    import trained_detector
    trained_detector.detect(text)            -> True / False
    trained_detector.score(text)             -> (probability, line number, candidate)

Needs only this file and d5_model.json.
"""

import json
import math
import os
import re
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL_FILE = os.path.join(HERE, "d5c_model.json")
MAX_CHARS = 200000

# ------------------------------------------------------------------ candidates
_CHUNK = re.compile(r"[^\s,;|\"'`<>()\[\]{}„“”«»]+")
_KEY_VALUE = re.compile(r"^(-{0,2}[A-Za-z_][\w.-]*)=(.+)$")
_RUN = re.compile(r"(?<![\w.+/-])(?:[A-Z]{1,2}\d{0,2}|\d{1,6})(?:[ -](?:[A-Z]{1,4}|[A-Z]{0,2}\d{1,7}[A-Z]?)){1,8}(?![\w./])")
_WORD = re.compile(r"[^\W\d_]+")
_CAMEL = re.compile(r"(?<=[a-z])(?=[A-Z])")
_UUID = re.compile(r"^[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}$", re.I)
_HEX = re.compile(r"^(0x|#)?[0-9a-f]+$", re.I)
_EMAIL = re.compile(r"^[\w.+-]+@[\w-]+(\.[\w-]+)+$")
_HOST = re.compile(r"^(?:[A-Za-z0-9-]+\.)+[A-Za-z]{2,24}(:\d{1,5})?$")
_IPV4 = re.compile(r"^(\d{1,3}\.){3}\d{1,3}(:\d{1,5})?$")
_USERINFO = re.compile(r"^[a-z][a-z0-9+.-]*://[^\s/@]*:[^\s/@]+@", re.I)
_DATE = re.compile(r"^(\d{1,4}[./-]\d{1,2}([./-]\d{1,4})?|\d{1,2}:\d{2}(:\d{2})?)$")
_HOST_ANY = re.compile(r"(?<![\w@.-])(?:[A-Za-z0-9-]+\.)+[A-Za-z]{2,24}(?![\w-])|(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?![\d.])")
_VOWELS = set("aeiouy")


def _interesting(tok):
    """A candidate has 4-400 characters and a digit, an unusual symbol or a capital inside the word."""
    if not 4 <= len(tok) <= 400:
        return False
    if any(c.isdigit() for c in tok):
        return True
    if any(not c.isalnum() and c not in "-.'’_/:" for c in tok[:-1]):
        return True
    return any(c.isupper() for c in tok[1:]) and any(c.islower() for c in tok)


def candidates(line):
    """Candidate strings of a line as (start, text, key); grouped numbers ("4111 1111 ...") are one
    candidate, and in name=value the value is the candidate and the name its key."""
    out, taken = [], []
    for m in _RUN.finditer(line):
        if sum(c.isdigit() for c in m.group(0)) >= 6 and not _DATE.match(m.group(0)):
            out.append((m.start(), m.group(0), ""))
            taken.append((m.start(), m.end()))
    for m in _CHUNK.finditer(line):
        if any(a <= m.start() < b for a, b in taken):
            continue
        tok, pos, key = m.group(0), m.start(), ""
        kv = _KEY_VALUE.match(tok)
        if kv and "://" not in kv.group(1):
            key, tok, pos = kv.group(1), kv.group(2), pos + kv.start(2)
        tok = tok.rstrip(".:?…").lstrip("(:")
        if _interesting(tok):
            out.append((pos, tok, key))
    return out


# ------------------------------------------------------------------ check digits
def _luhn(d):
    s = 0
    for i, ch in enumerate(reversed(d)):
        n = int(ch) * (2 if i % 2 else 1)
        s += n - 9 if n > 9 else n
    return s % 10 == 0


def check_digits_valid(tok):
    """True when the candidate is a well-formed payment card number, IBAN, Lithuanian personal code,
    SNILS or 12-digit INN with valid check digits."""
    v = re.sub(r"[ -]", "", tok)
    if re.match(r"^[A-Z]{2}\d{2}[A-Z0-9]{11,30}$", v):
        return int("".join(str(int(c, 36)) for c in v[4:] + v[:4])) % 97 == 1
    if not (v.isascii() and v.isdigit()):
        return False
    d = [int(c) for c in v]
    if len(d) == 16:
        return _luhn(v)
    if len(d) == 11:
        if "-" in tok:
            s = sum(a * b for a, b in zip(d, range(9, 0, -1)))
            return (s if s < 100 else (0 if s in (100, 101) else s % 101 % 100)) == d[9] * 10 + d[10]
        if not (1 <= d[0] <= 6 and 1 <= d[3] * 10 + d[4] <= 12 and 1 <= d[5] * 10 + d[6] <= 31):
            return False
        s = sum(a * b for a, b in zip(d, [1, 2, 3, 4, 5, 6, 7, 8, 9, 1])) % 11
        if s == 10:
            s = sum(a * b for a, b in zip(d, [3, 4, 5, 6, 7, 8, 9, 1, 2, 3])) % 11 % 10
        return s == d[10]
    if len(d) == 12:
        return sum(a * b for a, b in zip(d, [7, 2, 4, 10, 3, 5, 9, 4, 6, 8])) % 11 % 10 == d[10] and \
            sum(a * b for a, b in zip(d, [3, 7, 2, 4, 10, 3, 5, 9, 4, 6, 8])) % 11 % 10 == d[11]
    return False


# ------------------------------------------------------------------ features
SHAPE = ["len", "lower", "upper", "digit", "symbol", "classes", "entropy", "transitions", "vowels", "longest_letters",
         "longest_digits", "non_ascii", "hex", "uuid", "url", "url_userinfo", "email", "host", "ip", "number", "date",
         "check_digits", "grouped", "slash", "dot", "dash", "underscore", "first_upper", "ends_digit",
         "alone", "first", "last", "tokens", "line_len", "has_label", "has_key", "after_sign",
         "host_near", "email_near", "prev_blank", "prev_short", "in_table"]


def words(text):
    """Word stems of a context: accents removed, camelCase split, lower case, first 6 letters."""
    t = unicodedata.normalize("NFKD", _CAMEL.sub(" ", text))
    t = "".join(c for c in t if not unicodedata.combining(c)).lower()
    return [w[:6] for w in _WORD.findall(t) if len(w) > 1]


def _shape(tok):
    n = len(tok)
    lo, up, dg = sum(c.islower() for c in tok), sum(c.isupper() for c in tok), sum(c.isdigit() for c in tok)
    sy = n - lo - up - dg
    kinds = ["l" if c.isalpha() else "d" if c.isdigit() else "s" for c in tok]
    trans = sum(1 for a, b in zip(kinds, kinds[1:]) if a != b)
    runs = {"l": 0, "d": 0, "s": 0}
    k = 0
    for i, c in enumerate(kinds):
        k = k + 1 if i and kinds[i - 1] == c else 1
        runs[c] = max(runs[c], k)
    ent = -sum((tok.count(c) / n) * math.log2(tok.count(c) / n) for c in set(tok))
    let = lo + up
    return [n, lo / n, up / n, dg / n, sy / n, (lo > 0) + (up > 0) + (dg > 0) + (sy > 0), ent, trans / n,
            sum(c in _VOWELS for c in tok.lower()) / let if let else 0.0, runs["l"], runs["d"],
            float(not tok.isascii()), float(bool(_HEX.match(tok)) and dg > 0), float(bool(_UUID.match(tok))),
            float("://" in tok), float(bool(_USERINFO.match(tok))), float(bool(_EMAIL.match(tok))),
            float(bool(_HOST.match(tok))), float(bool(_IPV4.match(tok))), float(dg > 0 and let == 0),
            float(bool(_DATE.match(tok))), float(check_digits_valid(tok)), float(" " in tok),
            tok.count("/"), tok.count("."), tok.count("-"), tok.count("_"), float(tok[0].isupper()), float(tok[-1].isdigit())]


_LABEL = re.compile(r"^\s*(?:[-*]\s+)?\"?([^:=\t\"]{1,40}?)\"?\s*(?::|=|\t| - | — )")


def describe(text):
    """All candidates of a text: a list of (line number, candidate, shape vector, context words).
    Context words: "L:" in the same line before the candidate, in its label or its column header;
    "R:" the next word in the line; "P:" the previous line that is not empty."""
    lines = text[:MAX_CHARS].replace("\r", "").split("\n")
    near = [bool(_HOST_ANY.search(l)) for l in lines]
    mail = ["@" in l for l in lines]
    head, delim = None, None
    for l in lines[:3]:
        for d in ";,\t|":
            if l.count(d) >= 2:
                head, delim = l.split(d), d
                break
        if head:
            break
    out = []
    prev = ""
    for i, line in enumerate(lines):
        cands = candidates(line) if line.strip() else []
        if cands:
            table = head is not None and i > 0 and line.count(delim) == len(head) - 1
            pw = words(prev)[-4:]
            ntok = len(line.split())
            lab = _LABEL.match(line)
            blank = i == 0 or not lines[i - 1].strip()
            a, b = max(0, i - 2), i + 3
            start, stop = len(line) - len(line.lstrip()), len(line.rstrip(" ,;\"'"))
            col, done = 0, 0
            for pos, tok, key in sorted(cands):
                end = pos + len(tok)
                left = line[max(0, pos - 200):pos]     # long lines: only the nearest text counts
                ctx = words(left)[-4:] + words(key)
                if lab and lab.end() <= pos:
                    ctx += words(lab.group(1))[-3:]
                if table:
                    col, done = col + line.count(delim, done, pos), pos
                    ctx += words(head[col])
                right = words(line[end:end + 100])[:1]
                ctxs = sorted({"L:" + w for w in ctx} | {"R:" + w for w in right} | {"P:" + w for w in pw})
                sh = _shape(tok) + [
                    float(line.strip() == tok), float(pos <= start), float(end >= stop),
                    min(ntok, 40), min(len(line), 400), float(bool(lab) and lab.end() <= pos), float(bool(key)),
                    float(left[-1:] in "+#№$€£" and left != ""), float(any(near[a:b])), float(any(mail[a:b])),
                    float(blank), float(0 < len(prev.split()) <= 3), float(table)]
                out.append((i + 1, tok, sh, ctxs))
        if line.strip():
            prev = line
    return out


# ------------------------------------------------------------------ model
_model = None


def load(path=MODEL_FILE):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _vector(sh, ctx, vocab):
    x = dict(enumerate(sh))
    n = len(sh)
    for w in ctx:
        j = vocab.get(w)
        if j is not None:
            x[n + j] = 1.0
    return x


def probability(model, sh, ctx):
    """Sum of the decision trees through the logistic function. A node is [feature, limit, left, right]
    (go left when the value is at most the limit); a leaf is a number."""
    if "_vocab" not in model:
        model["_vocab"] = {w: j for j, w in enumerate(model["context_words"])}
    x = _vector(sh, ctx, model["_vocab"])
    s = model["bias"]
    for t in model["trees"]:
        while isinstance(t, list):
            t = t[2] if x.get(t[0], 0.0) <= t[1] else t[3]
        s += t
    return 1 / (1 + math.exp(-s))


def score(text, model=None):
    """Highest candidate probability in the text, with its line number and the candidate itself."""
    global _model
    if model is None:
        model = _model = _model or load()
    best = (0.0, 0, "")
    for ln, tok, sh, ctx in describe(text):
        p = probability(model, sh, ctx)
        if p > best[0]:
            best = (p, ln, tok)
    return best


def detect(text, model=None):
    return score(text, model)[0] >= (model or _model)["threshold"]
