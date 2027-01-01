"""
Detectors for the optional content check: does a text hold login details or personal numbers?

A detector is a function detect(text) -> set of kinds: CREDENTIAL, PERSONAL, both or
neither. To replace a detector, write such a function, add it to DETECTORS and name
it in config.py. Measurements: thesis/notes/content_check_method.md.

"d5c-trained-v1" is the quick check of the app: the model D5c trained in Experiment 1. It is
part of the program.

"gliner-d5c-v1" is the thorough check: the ready-made language model GLiNER, D2b of Experiment 1
(gliner_detector.py), together with D5c. GLiNER finds most passwords in ordinary sentences, half of
which D5c misses; D5c finds notes without any keyword, nearly all of which GLiNER misses. It needs a large
download and is much slower. With both checks, the user confirms each file before it counts (gui.py).

"d3-filtered-v1" is D3 of Experiment 1 with filters for tokens that are common in real
documents but are not secrets (web addresses, paths, dates, versions, code). Without them
D3 flags most technical documents.

"d3-cooccurrence-v1" is detector D3 of Experiment 1 (thesis/exp1/detectors.py) with the
parameters chosen there on the development set. validation/content_cases.py checks that
both give the same decision for every file of the two corpora, so change them together.
"""

import datetime
import math
import re

from . import gliner_detector, trained_detector
from .gliner_detector import CREDENTIAL, PERSONAL

PARAMS = {"min_len": 10, "min_classes": 3, "entropy": 4.0, "window": 2, "label_value": True}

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
_SERVICE_LABEL = re.compile(r"^\s*(?:[-*]\s+)?([^\s:=\t][^:=\t]{0,40}?)\s*(?::|=|\t| - | — )\s*\S")
_LOGIN_LINE = re.compile(r"^\s*([a-z][a-z0-9._-]{2,31})\s*$")
_LOGIN_OPTION = re.compile(r"(?:^|\s)(?:-u|-l|--user)\s*=?\s*([A-Za-z][\w.-]{1,31})")
_DIGIT_RUN = re.compile(r"(?<![\w-])\d[\d -]{8,30}\d(?![\w-])")
_IBAN = re.compile(r"\b[A-Z]{2}\d{2}(?: ?[A-Z0-9]{4}){3,7}(?: ?[A-Z0-9]{1,4})?\b")
_NOT_SYMBOL = set("-.'’_")
# Embedded pictures and minified code: one "word" of hundreds of characters is never a
# password, and some of the patterns above need quadratic time on it.
_LONG_RUN = re.compile(r"[\w.+/=-]{257,}")


def _classes(tok):
    return [any(c.islower() for c in tok), any(c.isupper() for c in tok),
            any(c.isdigit() for c in tok), any(not c.isalnum() and c not in _NOT_SYMBOL for c in tok)]


def _entropy(tok):
    n = len(tok)
    return -sum((tok.count(c) / n) * math.log2(tok.count(c) / n) for c in set(tok))


def _clean(tok):
    return tok.strip(".,;:\"'")


def _tokens(line):
    return [_clean(t) for t in _SPLIT.split(line) if t and _clean(t)]


def _is_secret(tok, p, allow_hex=True):
    """Secret-like token: ASCII, long enough, not a known other format, and either mixed
    character classes or a long high-entropy string. Pure hex strings look like file
    hashes, so they count only when a host and an identifier are nearby (allow_hex)."""
    if len(tok) < p["min_len"] or len(tok) > 128 or not tok.isascii():
        return False
    if _UUID.match(tok) or "://" in tok or _EMAIL.fullmatch(tok) or _HOST.fullmatch(tok) or _IPV4.fullmatch(tok):
        return False
    if re.fullmatch(r"[\d./:-]+", tok) or not any(c.isalpha() for c in tok):
        return False
    if "." in tok and tok.rsplit(".", 1)[1].lower() in _FILE_EXT_TLDS:
        return False
    if _HEX.match(tok):
        return allow_hex and len(tok) >= 16 and _entropy(tok) >= p["entropy"]
    lower, upper, digit, sym = _classes(tok)
    if (digit or sym) and sum([lower, upper, digit, sym]) >= p["min_classes"]:
        return True
    return len(tok) >= 16 and _entropy(tok) >= p["entropy"]


def _has_identifier(line, toks, secrets):
    """A user-name shape, an e-mail address, the argument of -u/-l/--user, or a line that
    holds a single lower-case name."""
    found = [t for t in toks if _ID_SHAPE.match(t) and any(c.islower() for c in t) and
             any(c.isdigit() or c in "._-" for c in t) and not _HOST.fullmatch(t) and not _HEX.match(t)]
    found += _EMAIL.findall(line)
    found += _LOGIN_OPTION.findall(line)
    found += _LOGIN_LINE.findall(line)
    return any(t not in secrets for t in found)


def _has_context(line):
    """A host name, an IP address, an e-mail address or a short label that names a service."""
    for m in _HOST.finditer(line):
        if m.group(2).lower() not in _FILE_EXT_TLDS and not m.group(1)[0].isdigit():
            return True
    if _IPV4.search(line) or _EMAIL.search(line):
        return True
    m = _SERVICE_LABEL.match(line)
    return bool(m) and len(m.group(1).split()) <= 4


def _weighted(digits, weights):
    return sum(a * b for a, b in zip(digits, weights))


def has_personal_number(text):
    """A payment card, IBAN, Lithuanian personal code, SNILS or 12-digit INN with valid check digits."""
    for m in _IBAN.finditer(text):
        v = m.group(0).replace(" ", "")
        if 15 <= len(v) <= 34 and int("".join(str(int(c, 36)) for c in v[4:] + v[:4])) % 97 == 1:
            return True
    for m in _DIGIT_RUN.finditer(text):
        raw = m.group(0)
        d = re.sub(r"\D", "", raw)
        if 13 <= len(d) <= 19 and re.fullmatch(r"\d{4}([ -]?)\d{4}(\1\d{4}){1,2}(\1?\d{1,3})?", raw.strip()):
            doubled = (int(ch) * (2 if i % 2 else 1) for i, ch in enumerate(reversed(d)))
            if sum(n - 9 if n > 9 else n for n in doubled) % 10 == 0:
                return True
    for m in re.finditer(r"(?<!\d)[1-6]\d{10}(?!\d)", text):
        v = m.group(0)
        d = [int(c) for c in v]
        try:
            datetime.date(1800 + 100 * ((d[0] - 1) // 2) + int(v[1:3]), int(v[3:5]), int(v[5:7]))
        except ValueError:
            continue
        s = _weighted(d, [1, 2, 3, 4, 5, 6, 7, 8, 9, 1]) % 11
        if s == 10:
            s = _weighted(d, [3, 4, 5, 6, 7, 8, 9, 1, 2, 3]) % 11 % 10
        if s == d[10]:
            return True
    for m in re.finditer(r"(?<!\d)(\d{3})-(\d{3})-(\d{3})[ -](\d{2})(?!\d)", text):
        s = _weighted([int(c) for c in m.group(1) + m.group(2) + m.group(3)], range(9, 0, -1))
        if "%02d" % (s % 101 % 100) == m.group(4):
            return True
    for m in re.finditer(r"(?<!\d)\d{12}(?!\d)", text):
        d = [int(c) for c in m.group(0)]
        if _weighted(d, [7, 2, 4, 10, 3, 5, 9, 4, 6, 8]) % 11 % 10 == d[10] and \
                _weighted(d, [3, 7, 2, 4, 10, 3, 5, 9, 4, 6, 8]) % 11 % 10 == d[11]:
            return True
    return False


def _has_credential(text, p, is_secret=_is_secret):
    secret, context, identifier = [], [], []
    for line in text.split("\n"):
        toks = _tokens(line)
        secrets = [t for t in toks if is_secret(t, p)]
        if p["label_value"]:                           # "label: secret"
            m = _LABEL_VALUE.match(line)
            if m and is_secret(_clean(m.group(2)), p, allow_hex=False) and not is_secret(_clean(m.group(1)), p):
                return True
        secret.append(bool(secrets))
        context.append(_has_context(line))
        identifier.append(_has_identifier(line, toks, secrets))
    for i, here in enumerate(secret):                  # service, user name and secret close together
        near = slice(max(0, i - p["window"]), i + p["window"] + 1)
        if here and any(context[near]) and any(identifier[near]):
            return True
    return False


def d3_cooccurrence(text, params=PARAMS):
    text = _LONG_RUN.sub(" ", text)
    kinds = set()
    if _URL_USERINFO.search(text) or _has_credential(text, params):   # scheme://user:secret@host
        kinds.add(CREDENTIAL)
    if has_personal_number(text):
        kinds.add(PERSONAL)
    return kinds


# --------------------------------------------------------------------------
# D3 with filters for real documents
# --------------------------------------------------------------------------
_URL = re.compile(r"\b[a-z][a-z0-9+.-]*://([^\s/?#\"'<>()\[\],;|]*)[^\s\"'<>()\[\],;|]*", re.I)
_PLACEHOLDER = re.compile(r"[<>{}$%*]|^(?:your|my|the)?[-_]?(?:pass(?:word|wd)?|pwd|secret|token|key|x+|\.+)\d*$", re.I)
_KEY_VALUE = re.compile(r"-{0,2}[A-Za-z_][\w.-]*=(.+)")
_DATE_TIME = re.compile(r"\d{4}-\d\d-\d\d")
_UUID_INSIDE = re.compile(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}", re.I)
_CHECKSUM = re.compile(r"(?:sha\d+|md5)[-:]", re.I)
_WORD = re.compile(r"[A-Za-z]*\d*[A-Za-z]*|v\d+(?:alpha|beta)\d+")     # a word, a number, or both with one group of digits
# Package versions (name@1.2), function calls, lists of settings, memory addresses, encoded web text.
_CODE = re.compile(r"@[~^v]?\d+(?:\.|$)|\w\(.*\)|=.*[:,].*=|0x[0-9a-f]{6}|(?:%[0-9a-f]{2}.*){2}", re.I)
_IPV6 = re.compile(r"[0-9a-f]{0,4}(?::[0-9a-f]{0,4}){2,7}(?:/\d+)?", re.I)
# Digits that are not a card or a personal code: UUIDs, decimal fractions, zeros, and long
# numbers that start with a digit no payment card starts with (for example timestamps).
_OTHER_NUMBER = re.compile(r"(?<!\w)[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}(?!\w)|\d+\.\d{9,}|(?<!\d)0{9,}(?!\d)"
                           r"|(?<![\d-])[01789]\d{12,18}(?!\d)", re.I)


def _is_secret_filtered(tok, p, allow_hex=True):
    """_is_secret without the tokens that are common in real documents but are not secrets."""
    raw = tok
    tok = tok.strip("*[](){}<>`^~")                    # Markdown bold, brackets
    while m := _KEY_VALUE.fullmatch(tok):
        tok = _clean(m.group(1))
    if not any(c.isdigit() for c in tok) or not _is_secret(tok, p, allow_hex):
        return False
    if tok[0] in "$@-/\\" or _DATE_TIME.match(tok) or _CHECKSUM.match(tok) or _UUID_INSIDE.search(tok) or \
            _IPV6.fullmatch(tok) or _CODE.search(raw):
        return False
    if re.search(r"[/\\]", tok) and re.search(r"[A-Za-z]{4}", tok):          # a path
        return False
    parts = [x for x in re.split(r"[.,:/_-]+", tok) if x]
    if all(_WORD.fullmatch(x) for x in parts):         # 'command_lib.v1alpha_resources', 'sha512Hash'
        return len(parts) == 1 and not allow_hex       # a single one counts only as "label: value"
    return True


def d3_filtered(text, params=PARAMS):
    text = _LONG_RUN.sub(" ", text)
    kinds = set()
    if any(not _PLACEHOLDER.search(secret) for _, secret in _URL_USERINFO.findall(text)) or \
            _has_credential(_URL.sub(r" \1 ", text), params, _is_secret_filtered):
        kinds.add(CREDENTIAL)
    if has_personal_number(_OTHER_NUMBER.sub(" ", text)):
        kinds.add(PERSONAL)
    return kinds


# --------------------------------------------------------------------------
# D5c: trained model
# --------------------------------------------------------------------------
_model = None
# The model needs quadratic time on a line, so a very long line (a data dump) is checked in parts.
_LONG_LINE = re.compile(r"([^\n]{5000}\S*)[ \t]")


def _is_number(candidate):
    """A number with few letters, such as an IBAN or a personal code. The model does not tell
    the kinds apart, so this rule does."""
    digits = sum(c.isdigit() for c in candidate)
    letters = sum(c.isalpha() for c in candidate)
    return trained_detector.check_digits_valid(candidate) or \
        (letters <= 4 and digits >= (6 if " " in candidate else 9) and
         all(c.isalnum() or c in " -/" for c in candidate))


def d5c_trained(text):
    global _model
    if _model is None:
        _model = trained_detector.load()
    text = _LONG_LINE.sub(r"\1\n", text[:trained_detector.MAX_CHARS])
    return {PERSONAL if _is_number(candidate) else CREDENTIAL
            for _, candidate, shape, context in trained_detector.describe(text)
            if trained_detector.probability(_model, shape, context) >= _model["threshold"]}


def thorough(text, stop=lambda: False):
    """Found by D5c or by GLiNER; None if stop() became true before anything was found."""
    kinds = d5c_trained(text)
    more = gliner_detector.detect(text, stop)
    return kinds or None if more is None else kinds | more


DETECTORS = {"d3-cooccurrence-v1": d3_cooccurrence, "d3-filtered-v1": d3_filtered, "d5c-trained-v1": d5c_trained,
             "gliner-d5c-v1": thorough}
