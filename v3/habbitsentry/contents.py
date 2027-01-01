"""
Plain text of a user's file for the optional content check (standard library only).

Nothing is written and nothing is unpacked to disk. PDF files, pictures and the old
.doc/.xls formats are not supported: the standard library cannot read their text.
"""

import codecs
import os
import re
import xml.etree.ElementTree as ET
import zipfile

TEXT_EXTENSIONS = {".txt", ".md", ".csv", ".tsv", ".json", ".yml", ".yaml", ".ini", ".conf", ".cfg", ".env"}
OFFICE_EXTENSIONS = {".docx", ".xlsx", ".odt", ".ods"}

MAX_TEXT_BYTES = 1_000_000             # of a longer text file only the beginning is checked
MAX_OFFICE_BYTES = 20_000_000          # larger office files are not opened
MAX_XML_BYTES = 5_000_000              # per unpacked part, so that a damaged archive cannot fill the memory

# Windows marks files that exist only in the cloud (OneDrive). Opening one would download it.
_CLOUD_ONLY = 0x1000 | 0x40000 | 0x400000   # OFFLINE, RECALL_ON_OPEN, RECALL_ON_DATA_ACCESS


def file_format(name):
    """The extension if the format is supported, else None. '.env' has no extension of its own."""
    lower = name.lower()
    ext = ".env" if lower == ".env" or lower.startswith(".env.") else os.path.splitext(lower)[1]
    return ext if ext in TEXT_EXTENSIONS or ext in OFFICE_EXTENSIONS else None


def read_text(path):
    """Text of a supported file, or None when it cannot be read."""
    ext = file_format(os.path.basename(path))
    try:
        info = os.stat(path)
        if getattr(info, "st_file_attributes", 0) & _CLOUD_ONLY:
            return None
        if ext in TEXT_EXTENSIONS:
            with open(path, "rb") as fh:
                return _decode(fh.read(MAX_TEXT_BYTES))
        if ext not in OFFICE_EXTENSIONS or info.st_size > MAX_OFFICE_BYTES:
            return None
        with zipfile.ZipFile(path) as z:
            return {".docx": _docx, ".xlsx": _xlsx, ".odt": _odf, ".ods": _odf}[ext](z)
    except Exception:                  # a locked, damaged or encrypted file must not stop the scan
        return None


def _decode(data):
    if data.startswith((codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE)):
        text = data.decode("utf-16", errors="replace")
    elif b"\0" in data[:4096]:
        return None                    # not a text file
    else:
        text = data.decode("utf-8-sig", errors="replace")
    return text.replace("\r\n", "\n").replace("\r", "\n")


def _xml(z, name):
    with z.open(name) as fh:
        data = fh.read(MAX_XML_BYTES + 1)
    if len(data) > MAX_XML_BYTES or b"<!DOCTYPE" in data:
        raise ValueError("part is too large or not an office document")
    return ET.fromstring(data)


def _local(element):
    return element.tag.rpartition("}")[2]


def _docx(z):
    """One line per paragraph; a table cell is a paragraph of its own."""
    lines = []
    for p in _xml(z, "word/document.xml").iter():
        if _local(p) == "p":
            parts = {"t": lambda e: e.text or "", "tab": lambda e: "\t", "br": lambda e: "\n"}
            lines.append("".join(parts[_local(e)](e) for e in p.iter() if _local(e) in parts))
    return "\n".join(lines)


def _xlsx(z):
    """One line per row, cells separated by tabs."""
    names = z.namelist()
    shared = []
    if "xl/sharedStrings.xml" in names:
        shared = ["".join(t.text or "" for t in si.iter() if _local(t) == "t")
                  for si in _xml(z, "xl/sharedStrings.xml")]
    lines = []
    for name in names:
        if not re.fullmatch(r"xl/worksheets/[^/]+\.xml", name):
            continue
        for row in _xml(z, name).iter():
            if _local(row) != "row":
                continue
            cells = []
            for c in row:
                value = "".join(e.text or "" for e in c.iter() if _local(e) in ("v", "t"))
                cells.append(shared[int(value)] if c.get("t") == "s" and value else value)
            lines.append("\t".join(cells))
    return "\n".join(lines)


def _odf(z):
    """One line per paragraph, or per table row with the cells separated by tabs."""
    def text(element):
        out = element.text or ""
        for child in element:
            out += {"tab": "\t", "s": " ", "line-break": "\n"}.get(_local(child), "") + text(child)
            out += child.tail or ""
        return out

    lines = []

    def walk(element):
        kind = _local(element)
        if kind == "table-row":
            lines.append("\t".join(text(cell) for cell in element))
        elif kind in ("p", "h"):
            lines.append(text(element))
        else:
            for child in element:
                walk(child)

    walk(_xml(z, "content.xml"))
    return "\n".join(lines)
