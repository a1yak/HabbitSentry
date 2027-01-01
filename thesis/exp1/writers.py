"""File writers for the Experiment 1 corpus.

A template returns its content as a list of lines. The writer turns the lines into a file of the
chosen format. For text formats a line is a line of the file; for .docx every line becomes one
paragraph. The .docx writer builds a minimal WordprocessingML package with the standard library
and fixed ZIP timestamps, so the same seed always gives byte-identical files.
"""

import zipfile
from xml.sax.saxutils import escape

EXTENSIONS = {
    "txt": ".txt", "md": ".md", "csv": ".csv", "json": ".json", "ini": ".ini",
    "env": ".env", "yaml": ".yml", "conf": ".conf", "docx": ".docx",
    "xml": ".xml", "py": ".py", "sh": ".sh", "log": ".log", "html": ".html",  # unseen-kinds corpus only
}

_FIXED_TIME = (2026, 1, 1, 0, 0, 0)

_CONTENT_TYPES = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
    '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
    '<Default Extension="xml" ContentType="application/xml"/>'
    '<Override PartName="/word/document.xml" '
    'ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
    '</Types>')
_RELS = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    '<Relationship Id="rId1" '
    'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
    'Target="word/document.xml"/></Relationships>')


def _docx_document(lines):
    paras = []
    for line in lines:
        if line.startswith("# "):
            text = line[2:]
            paras.append('<w:p><w:r><w:rPr><w:b/><w:sz w:val="28"/></w:rPr>'
                         '<w:t xml:space="preserve">%s</w:t></w:r></w:p>' % escape(text))
        elif line:
            paras.append('<w:p><w:r><w:t xml:space="preserve">%s</w:t></w:r></w:p>' % escape(line))
        else:
            paras.append('<w:p/>')
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
            '<w:body>%s<w:sectPr/></w:body></w:document>' % "".join(paras))


def docx_lines(lines):
    """The paragraph texts as a .docx reader sees them (heading markers removed)."""
    return [l[2:] if l.startswith("# ") else l for l in lines]


def write(path, fmt, lines):
    if fmt == "docx":
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
            for name, data in (("[Content_Types].xml", _CONTENT_TYPES), ("_rels/.rels", _RELS),
                               ("word/document.xml", _docx_document(lines))):
                info = zipfile.ZipInfo(name, date_time=_FIXED_TIME)
                info.compress_type = zipfile.ZIP_DEFLATED
                z.writestr(info, data.encode("utf-8"))
        return docx_lines(lines)
    if fmt == "txt":
        lines = docx_lines(lines)
    text = "\n".join(lines) + "\n"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    return lines


def read_docx_text(path):
    """Paragraph texts of a .docx file (used by tests and detectors)."""
    import re
    with zipfile.ZipFile(path) as z:
        xml = z.read("word/document.xml").decode("utf-8")
    out = []
    for p in re.findall(r"<w:p(?:/>|>.*?</w:p>)", xml, flags=re.S):
        texts = re.findall(r"<w:t[^>]*>([^<]*)</w:t>", p)
        from xml.sax.saxutils import unescape
        out.append(unescape("".join(texts)))
    return out
