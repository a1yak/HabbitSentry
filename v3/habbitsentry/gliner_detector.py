"""
The large model of the thorough content check: GLiNER, a ready-made language model, on this computer.

Model: urchade/gliner_multi_pii-v1, detector D2b of Experiment 1, with the same labels, threshold
and division of the text as in thesis/exp1/detectors_models.py. Two things differ:

  * the weights are stored in 8 bits instead of 32 (394 MB instead of 1.2 GB) and the model runs in
    onnxruntime, without PyTorch and the gliner package;
  * a passage counts only if it looks like a value (_is_value). GLiNER also marks the word "password"
    itself, so without this rule it flags nearly every text that only talks about passwords.

Measurements of both: thesis/notes/content_check_method.md.

The model is too large to be part of the program. download() gets it once, only after the user asked
for it, from the fixed addresses below; every file must have the recorded checksum. Nothing about the
user or the computer is sent, and detect() does not use the network.
"""

import hashlib
import importlib.util
import os
import re
import shutil
import sys
import urllib.request
from pathlib import Path

from . import config

CREDENTIAL = "credential"
PERSONAL = "personal"

SOURCE = "https://huggingface.co/blinzl/gliner_multi_pii-v1-q8w/resolve/5698ced67406d94ab35c047bac2b81676b1a01c3/"
FILES = {   # address after SOURCE: (size in bytes, SHA-256)
    "tokenizer.json": (16331948, "914bd3c8fb7b525af9e23b60d0ec7b1248ddb2b99014efd9c02ebeb022f8cab7"),
    "onnx/model_q8w.onnx": (1366882, "44f585d75056da592e5d1f56219653aea3afa05da1d54805d79f53551e062072"),
    "onnx/model_q8w.onnx_data": (393742264, "4efe2f617e9694e83ada50ebb027b59f55394323de8315987a924176fb3fe1aa"),
}
TOTAL_BYTES = sum(size for size, _ in FILES.values())
_BLOCK = 1 << 18

LABELS = {"password": CREDENTIAL, "API key": CREDENTIAL, "access token": CREDENTIAL,
          "personal identification number": PERSONAL, "passport number": PERSONAL,
          "identity card number": PERSONAL, "social security number": PERSONAL,
          "tax identification number": PERSONAL, "bank account number": PERSONAL,
          "IBAN": PERSONAL, "credit card number": PERSONAL}
THRESHOLD = 0.5
CHUNK_WORDS = 150        # longer texts are divided at line ends
MAX_WORDS = 384          # the model's own limits: words in one part, and words in one passage
MAX_WIDTH = 12
MAX_PIECES = 1024        # word pieces in one part: only data dumps have more, and the time grows with the square
MAX_CHUNKS = 40          # of a long text only the first parts are read: about 6,000 words
_WORD = re.compile(r"\w+(?:[-_]\w+)*|\S")
_PROMPT = [word for label in LABELS for word in ("<<ENT>>", label)] + ["<<SEP>>"]


class Cancelled(Exception):
    """The user stopped the download."""


# --------------------------------------------------------------------------
# Model files
# --------------------------------------------------------------------------
def available():
    """Whether this copy of the program has the libraries that the model needs."""
    return all(importlib.util.find_spec(name) for name in ("numpy", "onnxruntime", "tokenizers"))


def model_dir():
    if os.name == "nt":              # the local profile: the roaming one may be copied to a server
        base = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local")
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Caches"
    else:
        base = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache")
    return base / config.APP_NAME / "gliner-q8w"


def _path(name):
    return model_dir() / name.rpartition("/")[2]


def downloaded():
    """Whether all files are here with the right size. load() also compares the checksums."""
    try:
        return all(_path(name).stat().st_size == size for name, (size, _) in FILES.items())
    except OSError:
        return False


def _checksum(path):
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        while block := fh.read(_BLOCK):
            digest.update(block)
    return digest.hexdigest()


def download(progress=lambda done, total: None, cancelled=lambda: False, source=SOURCE):
    """Get the missing files. A download that was interrupted continues where it stopped."""
    model_dir().mkdir(parents=True, exist_ok=True)
    before = 0
    for name, (size, checksum) in FILES.items():
        path = _path(name)
        part = path.with_name(path.name + ".part")
        if not (path.exists() and path.stat().st_size == size and _checksum(path) == checksum):
            have = part.stat().st_size if part.exists() else 0
            if have > size:
                part.unlink()
                have = 0
            if have < size:
                request = urllib.request.Request(source + name, headers={"Range": "bytes=%d-" % have} if have else {})
                with urllib.request.urlopen(request, timeout=30) as reply:
                    if have and reply.status != 206:      # the server sends the whole file again
                        have = 0
                    with open(part, "ab" if have else "wb") as fh:
                        while block := reply.read(_BLOCK):
                            if cancelled():
                                raise Cancelled
                            fh.write(block)
                            have += len(block)
                            progress(before + have, TOTAL_BYTES)
                            if have > size:
                                break
            if have < size:
                raise OSError("the connection was interrupted")
            if _checksum(part) != checksum:
                part.unlink()
                raise OSError("the downloaded file is damaged")
            os.replace(part, path)
        before += size
        progress(before, TOTAL_BYTES)


def delete():
    """Remove the model from this computer; False when something is still there."""
    unload()
    shutil.rmtree(model_dir(), ignore_errors=True)
    return not model_dir().exists()


# --------------------------------------------------------------------------
# Detection
# --------------------------------------------------------------------------
_loaded = None


def load():
    global _loaded
    if _loaded is None:
        import onnxruntime
        from tokenizers import Tokenizer
        for name, (_, checksum) in FILES.items():
            if _checksum(_path(name)) != checksum:
                _path(name).unlink()           # so that the next download replaces it
                raise OSError("%s is damaged" % _path(name))
        session = onnxruntime.InferenceSession(str(_path("onnx/model_q8w.onnx")), providers=["CPUExecutionProvider"])
        _loaded = session, Tokenizer.from_file(str(_path("tokenizer.json")))
    return _loaded


def unload():
    """Free the memory (about 600 MB)."""
    global _loaded
    _loaded = None


def _chunks(text):
    chunks, lines, count = [], [], 0
    for line in text.split("\n"):
        words = len(line.split())
        if lines and count + words > CHUNK_WORDS:
            chunks.append("\n".join(lines))
            lines, count = [], 0
        lines.append(line)
        count += words
    return chunks + ["\n".join(lines)]


_SYMBOL = re.compile(r"[^\w\s.,;:'\"’()/-]")
# A plain word counts only where the text assigns it: "password: garden", "the password is garden".
_ASSIGNED = re.compile(r"(?:[:=]|\b(?:is|are|to|yra))\s*[\"'“(]?$", re.I)
_NAMES_A_SECRET = re.compile(r"pass|pwd|slapta|парол|token|secret|credential|log ?-?in|user|\b(?:keys?|pin|id|kod\w*|rakt\w*|код\w*|ключ\w*)\b", re.I)


# GLiNER takes many names in technical texts for keys: 'v8-compile-cache-lib', 'EventEmitter2', '[eslint]'. Each part of
# such a name is a word, a number, or both with one group of digits. Real keys are seldom like that.
_PARTS = re.compile(r"[\s.,:/_@()\[\]-]+")
_PLAIN_PART = re.compile(r"[A-Za-z]*\d*[A-Za-z]*")
_KEY_LABELS = ("API key", "access token")


def _may_hold_value(chunk):
    return any(c.isdigit() for c in chunk) or bool(_SYMBOL.search(chunk)) or \
        bool(re.search(r"[:=]|\b(?:is|are|to|yra)\b", chunk, re.I))


def _is_value(text, start, passage, label):
    """Whether the passage is a value and not just a word such as 'password' or 'slaptažodis'.
    A password has a digit or a symbol, or it is a word that the text assigns. A key has a digit
    and is not a chain of plain words and numbers."""
    digits = sum(c.isdigit() for c in passage)
    if LABELS[label] == PERSONAL:
        return digits >= 4
    if label in _KEY_LABELS:
        return len(passage) >= 4 and digits > 0 and not all(_PLAIN_PART.fullmatch(p) for p in _PARTS.split(passage))
    if passage.lower().startswith("1password"):          # the password manager
        return False
    return len(passage) >= 4 and (digits > 0 or bool(_SYMBOL.search(passage)) or
                                  (not _NAMES_A_SECRET.search(passage) and
                                   bool(_ASSIGNED.search(text[max(0, start - 12):start]))))


def find(text):
    """(score, label, start, passage) for every passage that GLiNER marks in one part of a text."""
    import numpy as np
    session, tokenizer = load()
    words = list(_WORD.finditer(text))[:MAX_WORDS]
    if not words:
        return []
    encoded = tokenizer.encode(_PROMPT + [w.group()[:200] for w in words], is_pretokenized=True)
    if len(encoded.ids) > MAX_PIECES:
        words = words[:encoded.word_ids[MAX_PIECES - 1] - len(_PROMPT)]
        encoded = tokenizer.encode(_PROMPT + [w.group()[:200] for w in words], is_pretokenized=True)
    # For the first piece of each word of the text its number, counted from 1; 0 for all other pieces.
    first, previous = [], None
    for w in encoded.word_ids:
        first.append(w - len(_PROMPT) + 1 if w is not None and w >= len(_PROMPT) and w != previous else 0)
        previous = w
    n = len(words)
    start = np.repeat(np.arange(n), MAX_WIDTH)
    end = start + np.tile(np.arange(MAX_WIDTH), n)
    inside = end < n
    spans = np.stack([start, end], axis=1) * inside[:, None]
    ids = np.array([encoded.ids], dtype=np.int64)
    logits = session.run(["logits"], {
        "input_ids": ids, "attention_mask": np.ones_like(ids), "words_mask": np.array([first], dtype=np.int64),
        "text_lengths": np.array([[n]], dtype=np.int64), "span_idx": spans[None].astype(np.int64),
        "span_mask": inside[None]})[0][0]
    scores = inside.reshape(n, MAX_WIDTH, 1) / (1 + np.exp(-logits))
    marked = sorted(((float(scores[i, j, k]), int(i), int(i + j), int(k))
                     for i, j, k in zip(*np.nonzero(scores > THRESHOLD))), reverse=True)
    kept = []                                  # the best passages that do not overlap
    for s, a, b, k in marked:
        if all(b < a2 or a > b2 for _, a2, b2, _ in kept):
            kept.append((s, a, b, k))
    labels = list(LABELS)
    return [(s, labels[k], words[a].start(), text[words[a].start():words[b].end()]) for s, a, b, k in kept]


def detect(text, stop=lambda: False):
    """The kinds found in a text, or None if stop() became true before anything was found."""
    kinds, read = set(), 0
    for chunk in _chunks(text):
        # No passage of such a part can pass _is_value, so the model need not read it.
        if not _may_hold_value(chunk):
            continue
        if stop():
            return kinds or None
        read += 1
        kinds |= {LABELS[label] for _, label, start, passage in find(chunk)
                  if _is_value(chunk, start, passage, label)}
        if len(kinds) == 2 or read == MAX_CHUNKS:
            break
    return kinds
