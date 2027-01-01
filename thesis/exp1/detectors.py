"""Detectors of Experiment 1 (thesis Section 2.3). Each makes a binary decision per file.

D0  file-name rules: the file-name rule of HabbitSentry v3 (Section 3.3.3), unchanged. A file is
    flagged when v3's classify_filename() marks its name as a sensitive document or as a plaintext
    credential file (the two v3 rules that look at file names: WARN_FILE_SENSITIVE_* and
    ERR_FILE_PLAINTEXT_CRED). Only the name is used; the content is never read.
D1  content keywords: the same v3 keyword lists (sensitive and credential; English whole words and
    4+-letter prefixes/suffixes, LT/RU stems and short whole forms) applied to the text of the file.
    The text is tokenized line by line with v3's own tokenizer (camelCase and digit boundaries,
    accents removed). A file is flagged when any token matches.

Both detectors use the v3 lists exactly as they are in `v3/habbitsentry/core.py`; nothing is tuned
on the pilot corpus. D3 (candidates and co-occurrence) is added in task T11.

Every detector is a function detect(path, name, text) -> (flag, evidence), where evidence is a short
string explaining the decision (the matched keywords).
"""

import os
import sys
import zipfile
import re
from xml.sax.saxutils import unescape

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "v3"))

from habbitsentry import core as v3  # noqa: E402


# ------------------------------------------------------------------ text extraction
def extract_text(path):
    """Plain text of a corpus file: UTF-8 text files as they are; .docx paragraph by paragraph."""
    if path.lower().endswith(".docx"):
        with zipfile.ZipFile(path) as z:
            xml = z.read("word/document.xml").decode("utf-8")
        paras = re.findall(r"<w:p(?:/>|>.*?</w:p>)", xml, flags=re.S)
        return "\n".join(unescape("".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", p))) for p in paras)
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


# ------------------------------------------------------------------ D0
def d0_filename(path, name, text):
    sensitive, credential, _archive = v3.classify_filename(name)
    why = [w for w, f in (("sensitive-document name", sensitive), ("credential-file name", credential)) if f]
    return bool(why), "; ".join(why)


# ------------------------------------------------------------------ D1
def _keyword_hits(text):
    hits = []
    for line in text.split("\n"):
        for t in v3.tokenize_filename(line):
            if v3._is_credential_token(t):
                hits.append("cred:" + t)
            elif v3._is_sensitive_token(t):
                hits.append("sens:" + t)
    return hits


def d1_content_keywords(path, name, text):
    hits = _keyword_hits(text)
    uniq = sorted(set(hits))
    return bool(hits), " ".join(uniq[:8])


DETECTORS = {
    "D0": ("file-name rules (v3)", d0_filename, False),
    "D1": ("content keywords (v3 lists)", d1_content_keywords, True),
}
# third field: whether the detector reads the file content


# ------------------------------------------------------------------ D3: candidates and co-occurrence
# Section 2.3: high-recall candidates from patterns and token entropy (host names, e-mail addresses,
# identifier-like and high-entropy tokens), then a file is flagged when a host or service, an
# identifier-like token and a secret-like token occur within a few lines of each other (secret-asset
# pairing, Basak et al., 2025), or when a structured identifier with valid check digits is found.
# The parameters are chosen on the development set only (tune_d3.py writes d3_params.json, which
# overrides the starting values in D3_DEFAULTS).
import math  # noqa: E402

D3_DEFAULTS = {"min_len": 8, "min_classes": 3, "entropy": 3.5, "window": 2, "label_value": True}
_D3_PARAMS_FILE = os.path.join(HERE, "d3_params.json")
if os.path.exists(_D3_PARAMS_FILE):
    with open(_D3_PARAMS_FILE, encoding="utf-8") as _f:
        D3_DEFAULTS.update(__import__("json").load(_f)["params"])

_FILE_EXT_TLDS = {"exe", "zip", "iso", "pdf", "gz", "msi", "txt", "docx", "doc", "md", "csv", "json",
                  "yml", "yaml", "jpg", "jpeg", "png", "tar", "rar", "xlsx", "ini", "conf", "env", "py",
                  "js", "html", "xml", "log", "bak", "dmg", "deb", "rpm", "apk", "mp3", "mp4"}
_HOST = re.compile(r"(?<![\w@.-])((?:[A-Za-z0-9-]+\.)+([A-Za-z]{2,24}))(?::\d{1,5})?(?![\w-])")
_IPV4 = re.compile(r"(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?![\d.])")
_URL_USERINFO = re.compile(r"[a-z][a-z0-9+.-]*://([^\s:/@]+):([^\s/@]+)@[^\s/]+", re.I)
_EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
_UUID = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", re.I)
_HEX = re.compile(r"^[0-9a-f]+$", re.I)
_ID_SHAPE = re.compile(r"^[A-Za-z][A-Za-z0-9._-]{2,31}$")
_SPLIT = re.compile(r"[\s,;\"'`()\[\]{}<>|]+|(?<=\S)[:=](?=\s)|^[-*]\s|\t")
_LABEL_VALUE = re.compile(r"^\s*(?:[-*]\s+)?\"?([^\s:=\t\"][^:=\t\"]{0,40}?)\"?\s*(?::|=|\t| - | — )\s*(\S+?),?\s*$")
_DIGIT_RUN = re.compile(r"(?<![\w-])\d[\d -]{8,30}\d(?![\w-])")


_NOT_SYMBOL = set("-.'’_")


def _classes(tok):
    """Character classes of a token; hyphens, dots, apostrophes and underscores do not count as
    symbols, so hyphenated words and user names are not mistaken for passwords."""
    return [any(c.islower() for c in tok), any(c.isupper() for c in tok),
            any(c.isdigit() for c in tok), any(not c.isalnum() and c not in _NOT_SYMBOL for c in tok)]


def _entropy(tok):
    n = len(tok)
    return -sum((tok.count(c) / n) * math.log2(tok.count(c) / n) for c in set(tok))


def _clean(tok):
    return tok.strip(".,;:\"'")


def _tokens(line):
    return [_clean(t) for t in _SPLIT.split(line) if t and _clean(t)]


def _is_hexlike(tok):
    return bool(_HEX.match(tok))


def _is_secret(tok, p, allow_hex=True):
    """Secret-like token: ASCII, long enough, not a known non-secret format (UUID, URL, e-mail, host,
    IP, number, date, file name), and either mixed character classes with a digit or symbol, or a
    long high-entropy string. Pure hex strings (hashes, commit ids, some API keys) are accepted only
    when allow_hex is true, i.e. in the co-occurrence rule, which needs a host and an identifier."""
    if len(tok) < p["min_len"] or len(tok) > 128 or not tok.isascii():
        return False
    if _UUID.match(tok) or "://" in tok or _EMAIL.fullmatch(tok) or _HOST.fullmatch(tok) or \
            _IPV4.fullmatch(tok):
        return False
    if re.fullmatch(r"[\d./:-]+", tok) or not any(c.isalpha() for c in tok):
        return False
    if "." in tok and tok.rsplit(".", 1)[1].lower() in _FILE_EXT_TLDS:
        return False
    if _is_hexlike(tok):
        return allow_hex and len(tok) >= 16 and _entropy(tok) >= p["entropy"]
    lower, upper, digit, sym = _classes(tok)
    if (digit or sym) and sum([lower, upper, digit, sym]) >= p["min_classes"]:
        return True
    return len(tok) >= 16 and _entropy(tok) >= p["entropy"]


_LOGIN_LINE = re.compile(r"^\s*([a-z][a-z0-9._-]{2,31})\s*$")


def _identifiers(line, toks):
    """Identifier-like tokens: user-name shapes with a digit, dot, underscore or hyphen, e-mail
    addresses, the argument of -u/-l/--user, or a line that holds a single lower-case name."""
    out = [t for t in toks if _ID_SHAPE.match(t) and any(c.islower() for c in t) and
           any(c.isdigit() or c in "._-" for c in t) and not _HOST.fullmatch(t) and
           not _is_hexlike(t)]
    out += _EMAIL.findall(line)
    out += re.findall(r"(?:^|\s)(?:-u|-l|--user)\s*=?\s*([A-Za-z][\w.-]{1,31})", line)
    m = _LOGIN_LINE.match(line)
    if m:
        out.append(m.group(1))
    return out


def _hosts(line):
    out = []
    for m in _HOST.finditer(line):
        if m.group(2).lower() not in _FILE_EXT_TLDS and not m.group(1)[0].isdigit():
            out.append(m.group(1))
    out += _IPV4.findall(line)
    return out


def _check_digit_ids(text):
    """Structured identifiers with valid check digits: payment card (Luhn), IBAN, Lithuanian personal
    code, SNILS, 12-digit INN."""
    found = []
    for m in re.finditer(r"\b[A-Z]{2}\d{2}(?: ?[A-Z0-9]{4}){3,7}(?: ?[A-Z0-9]{1,4})?\b", text):
        v = m.group(0).replace(" ", "")
        if 15 <= len(v) <= 34:
            num = "".join(str(int(c, 36)) for c in v[4:] + v[:4])
            if int(num) % 97 == 1:
                found.append("iban")
    for m in _DIGIT_RUN.finditer(text):
        raw = m.group(0)
        d = re.sub(r"\D", "", raw)
        if 13 <= len(d) <= 19 and re.fullmatch(r"\d{4}([ -]?)\d{4}(\1\d{4}){1,2}(\1?\d{1,3})?", raw.strip()):
            total = 0
            for i, ch in enumerate(reversed(d)):
                n = int(ch) * (2 if i % 2 else 1)
                total += n - 9 if n > 9 else n
            if total % 10 == 0:
                found.append("card")
    for m in re.finditer(r"(?<!\d)[1-6]\d{10}(?!\d)", text):
        v = m.group(0)
        try:
            import datetime
            cent = {1: 1800, 2: 1800, 3: 1900, 4: 1900, 5: 2000, 6: 2000}[int(v[0])]
            datetime.date(cent + int(v[1:3]), int(v[3:5]), int(v[5:7]))
        except ValueError:
            continue
        d = [int(c) for c in v]
        s = sum(a * b for a, b in zip(d, [1, 2, 3, 4, 5, 6, 7, 8, 9, 1])) % 11
        if s == 10:
            s = sum(a * b for a, b in zip(d, [3, 4, 5, 6, 7, 8, 9, 1, 2, 3])) % 11
            s = 0 if s == 10 else s
        if s == d[10]:
            found.append("lt_personal_code")
    for m in re.finditer(r"(?<!\d)(\d{3})-(\d{3})-(\d{3})[ -](\d{2})(?!\d)", text):
        d9 = "".join(m.group(i) for i in (1, 2, 3))
        s = sum(int(c) * w for c, w in zip(d9, range(9, 0, -1)))
        cs = s if s < 100 else (0 if s in (100, 101) else (s % 101) % 100)
        if "%02d" % cs == m.group(4):
            found.append("snils")
    for m in re.finditer(r"(?<!\d)\d{12}(?!\d)", text):
        d = [int(c) for c in m.group(0)]
        w11 = [7, 2, 4, 10, 3, 5, 9, 4, 6, 8]
        w12 = [3, 7, 2, 4, 10, 3, 5, 9, 4, 6, 8]
        if sum(a * b for a, b in zip(d, w11)) % 11 % 10 == d[10] and \
                sum(a * b for a, b in zip(d, w12)) % 11 % 10 == d[11]:
            found.append("inn")
    return found


def _service_label(line):
    """A line that starts with a short label followed by ':', '-', '=' or a tab (for example
    'Gmail: ...' or 'WeatherNow - ...'): the label names a service or asset."""
    m = re.match(r"^\s*(?:[-*]\s+)?([^\s:=\t][^:=\t]{0,40}?)\s*(?::|=|\t| - | — )\s*\S", line)
    return bool(m) and len(m.group(1).split()) <= 4


def d3_cooccurrence(path, name, text, params=None):
    p = dict(D3_DEFAULTS, **(params or {}))
    lines = text.split("\n")
    ev = []
    # R1: credentials embedded in a URL (scheme://user:secret@host)
    if _URL_USERINFO.search(text):
        ev.append("url-credentials")
    # R2: structured identifiers with valid check digits
    ids = _check_digit_ids(text)
    if ids:
        ev.append("check-digit:" + ",".join(sorted(set(ids))))
    # candidates per line
    sec, ctx, ident = [], [], []
    for i, line in enumerate(lines):
        toks = _tokens(line)
        s = [t for t in toks if _is_secret(t, p)]
        idt = [t for t in _identifiers(line, toks) if t not in s]
        sec.append(s)
        ctx.append(bool(_hosts(line) or _EMAIL.search(line) or _service_label(line)))
        ident.append(idt)
        # R4: a non-hex secret as the value of a "label: value" line
        if p["label_value"]:
            m = _LABEL_VALUE.match(line)
            if m:
                v = _clean(m.group(2))
                if _is_secret(v, p, allow_hex=False) and not _is_secret(_clean(m.group(1)), p):
                    ev.append("label-value@%d" % (i + 1))
    # R3: host/service + identifier + secret within a window of lines
    w = p["window"]
    for i in range(len(lines)):
        if not sec[i]:
            continue
        lo, hi = max(0, i - w), min(len(lines), i + w + 1)
        if any(ctx[j] for j in range(lo, hi)) and any(ident[j] for j in range(lo, hi)):
            ev.append("cooccurrence@%d" % (i + 1))
    return bool(ev), " ".join(ev[:6])


DETECTORS["D3"] = ("candidates and co-occurrence", d3_cooccurrence, True)


# D2a needs Presidio (requirements-d2.txt); it is registered only when Presidio can be imported.
try:
    import detectors_d2  # noqa: E402

    DETECTORS["D2a"] = ("off-the-shelf PII detection (Presidio)", detectors_d2.d2_presidio, True)
except ImportError:
    pass

# D2b (GLiNER) and D4 (local language model) import their libraries on first use (requirements-models.txt).
import detectors_models  # noqa: E402

DETECTORS["D2b"] = ("off-the-shelf PII detection (GLiNER)", detectors_models.d2b_gliner, True)
DETECTORS["D4"] = ("local language model", detectors_models.d4_llm, True)

# D3f: D3 with the filters of the app's content check (v3/habbitsentry/detectors.py), which were tuned on
# real technical documents after the results of D3 were known.
try:
    from habbitsentry import detectors as v3_detectors  # noqa: E402

    DETECTORS["D3f"] = ("candidates and co-occurrence, filtered",
                        lambda path, name, text: ((lambda k: (bool(k), " ".join(sorted(k))))(v3_detectors.d3_filtered(text))), True)
except ImportError:
    pass

# D5, D5b and D5c: the trained detectors (train_d5.py, train_d5c.py). Inference needs only the standard library.
import trained_detector  # noqa: E402

_trained = {}


def _run_trained(name, text):
    if name not in _trained:
        _trained[name] = trained_detector.load(os.path.join(HERE, "%s_model.json" % name.lower()))
    p, line, _tok = trained_detector.score(text, _trained[name])
    return p >= _trained[name]["threshold"], "p=%.2f line %d" % (p, line)


DETECTORS["D5"] = ("trained detector", lambda path, name, text: _run_trained("D5", text), True)
DETECTORS["D5b"] = ("trained detector, more file kinds", lambda path, name, text: _run_trained("D5b", text), True)
DETECTORS["D5c"] = ("trained detector, more kinds of passwords", lambda path, name, text: _run_trained("D5c", text), True)
