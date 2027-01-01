"""Test of the Experiment 1 detectors on a person's own files: everything except the window.

The program runs on the computer of the person who owns the files. It reads files, runs the
detectors, lets the person label a sample and writes one result file with counts. File names, paths and
contents are never written anywhere and there is no network code.

Sampling. Sensitive files are rare, so a plain random sample of 100 files would hold only a few. The
files are therefore split into three groups by what the detectors said, and a fixed number is drawn
from each group:
    any    at least one content detector (D3, D3f, D5, D5b) flagged the file
    words  only the keyword detectors (D0, D1) flagged it
    none   no detector flagged it
The person sees the files in random order and is not told the group or what any detector said. For the
results each labelled file counts for (files in its group / labelled files in its group) files, which
gives estimates for all files that were read.
"""

import hashlib
import json
import math
import os
import random
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
if not getattr(sys, "frozen", False):
    sys.path[:0] = [os.path.join(HERE, ".."), os.path.join(HERE, "..", "..", "..", "v3")]

import detectors  # noqa: E402
import trained_detector  # noqa: E402
from habbitsentry import contents, detectors as v3_detectors  # noqa: E402

SCHEMA = "habbitsentry.real-files.v1"
DETECTORS = ["D0", "D1", "D3", "D3f", "D5", "D5b"]
NAMES = {"D0": "File names", "D1": "Keywords in text", "D3": "Context rules", "D3f": "Context rules, filtered (app)",
         "D5": "Trained model", "D5b": "Trained model, more data"}
GROUPS = {"any": 50, "words": 20, "none": 30}
CREDENTIAL, PERSONAL, NO, SKIP = "credential", "personal", "no", "skip"

CODE_EXTENSIONS = {".py", ".js", ".ts", ".java", ".c", ".cpp", ".cs", ".php", ".rb", ".go", ".ps1", ".bat", ".cmd", ".sh",
                   ".sql", ".xml", ".html", ".htm", ".log", ".toml", ".properties", ".reg", ".ovpn", ".rdp", ".pem", ".key", ".ppk"}
PLAIN = contents.TEXT_EXTENSIONS | CODE_EXTENSIONS
SKIP_DIRS = {"node_modules", "__pycache__", "appdata", "venv", "env", "site-packages", "$recycle.bin", "windows", "program files",
             "program files (x86)", "programdata", "dist", "build"}
MAX_CHARS = 200_000
MAX_PDF_PAGES = 20
MAX_BYTES = 20_000_000
LONG_RUN = re.compile(r"[\w.+/=-]{401,}")     # embedded pictures and minified code


def format_group(name):
    ext = contents.file_format(name) or os.path.splitext(name.lower())[1]
    if ext == ".pdf":
        return "pdf"
    if ext in contents.OFFICE_EXTENSIONS:
        return "office"
    if ext in {".txt", ".md"}:
        return "text"
    if ext in PLAIN:
        return "data and code"
    return None


def can_read_pdf():
    try:
        import pypdf  # noqa: F401
        return True
    except ImportError:
        return False


def _pdf(path):
    import logging
    import pypdf
    logging.getLogger("pypdf").setLevel(logging.CRITICAL)
    r = pypdf.PdfReader(path)
    return "\n".join((p.extract_text() or "") for p in r.pages[:MAX_PDF_PAGES])


def read(path):
    """Text of a file, or None when it cannot be read or holds no text (a scanned PDF, for example)."""
    name = os.path.basename(path)
    try:
        info = os.stat(path)
        if getattr(info, "st_file_attributes", 0) & contents._CLOUD_ONLY or info.st_size > MAX_BYTES:
            return None                                  # a file that is only in OneDrive would be downloaded
        if contents.file_format(name):
            text = contents.read_text(path)
        elif name.lower().endswith(".pdf"):
            text = _pdf(path)
        else:
            with open(path, "rb") as f:
                text = contents._decode(f.read(contents.MAX_TEXT_BYTES))
    except Exception:                                    # a locked or damaged file must not stop the test
        return None
    text = (text or "")[:MAX_CHARS]
    return text if len(text.strip()) >= 5 else None


def find_files(folders, limit=50000):
    """Readable files of the folders and their subfolders; hidden, system and program folders are skipped."""
    out, seen = [], set()
    for root in folders:
        for d, dirs, files in os.walk(root):
            dirs[:] = [x for x in dirs if not x.startswith((".", "~")) and x.lower() not in SKIP_DIRS]
            for f in files:
                p = os.path.realpath(os.path.join(d, f))
                if format_group(f) and not f.startswith("~$") and p not in seen:
                    seen.add(p)
                    out.append(p)
            if len(out) >= limit:
                return out
    return out


def decisions(path, text):
    """{detector: 0 or 1}. D3 and D3f are taken from the app, whose D3 gives the same answers as
    Experiment 1 and can handle very long lines."""
    name = os.path.basename(path)
    t = LONG_RUN.sub(" ", text)
    out = {"D0": detectors.d0_filename(path, name, None)[0], "D1": detectors.d1_content_keywords(path, name, t)[0],
           "D3": v3_detectors.d3_cooccurrence(t), "D3f": v3_detectors.d3_filtered(t)}
    for d in ("D5", "D5b"):
        out[d] = detectors.DETECTORS[d][1](path, name, t)[0]
    return {d: int(bool(out[d])) for d in DETECTORS}


def group_of(flags):
    if any(flags[d] for d in ("D3", "D3f", "D5", "D5b")):
        return "any"
    return "words" if flags["D0"] or flags["D1"] else "none"


def scan(folders, progress=lambda done, total: None, stop=lambda: False, seconds=300, rng=None):
    """Read the files in random order until all are done or the time is over, so that the files read are
    a random part of all files. Copies of the same text are counted once."""
    rng = rng or random.SystemRandom()
    files = find_files(folders)
    rng.shuffle(files)
    read_files, unread, copies, seen, t0 = [], 0, 0, set(), time.monotonic()
    done = 0
    for p in files:
        if stop() or (time.monotonic() - t0 > seconds and len(read_files) >= 100):
            break
        done += 1
        progress(done, len(files))
        text = read(p)
        if text is None:
            unread += 1
            continue
        h = hashlib.sha256(text.encode("utf-8", "replace")).digest()
        if h in seen:
            copies += 1
            continue
        seen.add(h)
        fl = decisions(p, text)
        read_files.append({"path": p, "flags": fl, "group": group_of(fl), "format": format_group(os.path.basename(p))})
    return {"files": read_files, "found": len(files), "not_reached": len(files) - done, "unread": unread, "copies": copies}


def sample(files, rng=None, sizes=GROUPS):
    """The planned number from each group; places a small group cannot fill go to the other groups."""
    rng = rng or random.SystemRandom()
    by = {g: [f for f in files if f["group"] == g] for g in sizes}
    take = {g: min(n, len(by[g])) for g, n in sizes.items()}
    spare = sum(sizes.values()) - sum(take.values())
    for g in ("none", "any", "words"):
        more = min(spare, len(by[g]) - take[g])
        take[g] += more
        spare -= more
    out = [f for g in sizes for f in rng.sample(by[g], take[g])]
    rng.shuffle(out)
    return out


# ------------------------------------------------------------------ result: counts only
def build_result(scanned, labelled, planned):
    """labelled: [(file, label)]. Only counts go into the result."""
    groups = {g: {"files": 0, "labelled": 0} for g in GROUPS}
    formats, cells, skipped = {}, {}, 0
    for f in scanned["files"]:
        groups[f["group"]]["files"] += 1
        formats[f["format"]] = formats.get(f["format"], 0) + 1
    for f, lab in labelled:
        if lab == SKIP:
            skipped += 1
            continue
        groups[f["group"]]["labelled"] += 1
        k = (f["group"], f["format"], lab, "".join(str(f["flags"][d]) for d in DETECTORS))
        cells[k] = cells.get(k, 0) + 1
    models = {}
    for d in ("D5", "D5b"):
        with open(os.path.join(os.path.dirname(os.path.abspath(trained_detector.__file__)), "%s_model.json" % d.lower()), "rb") as fh:
            models[d] = hashlib.sha256(fh.read().replace(b"\r\n", b"\n")).hexdigest()[:12]
    return {"schema": SCHEMA, "detectors": DETECTORS, "models": models, "pdf_read": can_read_pdf(),
            "files_found": scanned["found"], "files_not_reached": scanned["not_reached"], "files_without_text": scanned["unread"],
            "copies_left_out": scanned["copies"], "files_read": len(scanned["files"]), "files_read_by_format": dict(sorted(formats.items())),
            "groups": groups, "planned_labels": planned, "skipped": skipped,
            "counts": [{"group": k[0], "format": k[1], "label": k[2], "flags": k[3], "files": n} for k, n in sorted(cells.items())]}


def _metrics(rows, j):
    """rows: [(group, sensitive, flags, weight)] -> precision, recall, F1, share of harmless files flagged"""
    tp = sum(w for _, y, f, w in rows if y and f[j] == "1")
    fp = sum(w for _, y, f, w in rows if not y and f[j] == "1")
    fn = sum(w for _, y, f, w in rows if y and f[j] == "0")
    tn = sum(w for _, y, f, w in rows if not y and f[j] == "0")
    nan = float("nan")
    return (tp / (tp + fp) if tp + fp else nan, tp / (tp + fn) if tp + fn else nan,
            2 * tp / (2 * tp + fp + fn) if tp + fp + fn else nan, fp / (fp + tn) if fp + tn else nan)


def rows_of(result, keep=lambda c: True):
    out = []
    for c in result["counts"]:
        g = result["groups"][c["group"]]
        if keep(c):
            out += [(c["group"], c["label"] != NO, c["flags"], g["files"] / g["labelled"])] * c["files"]
    return out


def summary(result, boot=0, seed=20270105, keep=lambda c: True):
    """Per detector: raw counts in the labelled sample, and precision, recall, F1 and the false-alarm share
    estimated for all files read; with boot > 0 also 95% bootstrap intervals (resampled inside the groups)."""
    rows = rows_of(result, keep)
    by = {g: [r for r in rows if r[0] == g] for g in result["groups"]}
    rng = random.Random(seed)
    draws = [[r for g in by.values() if g for r in rng.choices(g, k=len(g))] for _ in range(boot)]
    out = {}
    for j, d in enumerate(result["detectors"]):
        raw = {"TP": sum(y and f[j] == "1" for _, y, f, _ in rows), "FP": sum(not y and f[j] == "1" for _, y, f, _ in rows),
               "FN": sum(y and f[j] == "0" for _, y, f, _ in rows), "TN": sum(not y and f[j] == "0" for _, y, f, _ in rows)}
        m = _metrics(rows, j)
        ci = []
        bs = [_metrics(x, j) for x in draws]
        for k in range(4):
            v = sorted(x[k] for x in bs if not math.isnan(x[k]))
            ci.append((v[int(0.025 * (len(v) - 1))], v[math.ceil(0.975 * (len(v) - 1))]) if v else None)
        out[d] = dict(raw, precision=m[0], recall=m[1], F1=m[2], false_alarms=m[3], ci=ci)
    return out


def save(result, path):
    tmp = path + ".part"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1)
    os.replace(tmp, path)
