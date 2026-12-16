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
