"""Renumber the body tables of the working copy after tables were moved or removed (T18d1).

Usage: python3 renumber_tables.py UNPACKED/word/document.xml

Reads the "Table N." captions of the body (from the INTRODUCTION heading on) in document order, maps the old
numbers to 1..n, and rewrites the captions and every in-text reference "Table N" / "Tables N–M" / "Tables N and M"
in one pass. Appendix captions ("Table A1.") are left alone. References to a number that no longer has a caption
are reported and the script stops without writing. The front-matter lists are rebuilt afterwards by
rebuild_front_lists.py.
"""
import re
import sys

path = sys.argv[1]
x = open(path, encoding="utf-8").read()
body_start = x.find('w:name="_Toc232371141"')
assert body_start > 0
head, body = x[:body_start], x[body_start:]
T = lambda s: "".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", s))

old = []
for m in re.finditer(r"<w:p[ >].*?</w:p>", body, flags=re.S):
    t = T(m.group(0)).strip()
    cm = re.match(r"^Table (\d+)\. ", t)
    if cm and len(t) < 300 and "ThesisReference" not in m.group(0):
        old.append(int(cm.group(1)))
assert len(old) == len(set(old)), old
mapping = {o: i + 1 for i, o in enumerate(old)}
dangling = []

ref = re.compile(r"\b(Tables?) (\d+)((?:(?:–|-|, | and | to )\d+)*)")


def fix_ref(m):
    nums = re.split(r"(–|-|, | and | to )", m.group(2) + m.group(3))
    out = []
    for part in nums:
        if part.isdigit():
            n = int(part)
            if n not in mapping:
                dangling.append(m.group(0))
                return m.group(0)
            out.append(str(mapping[n]))
        else:
            out.append(part)
    return m.group(1) + " " + "".join(out)


def fix_t(m):
    return m.group(1) + ref.sub(fix_ref, m.group(2)) + m.group(3)


new_body = re.sub(r"(<w:t(?: [^>]*)?>)([^<]*)(</w:t>)", fix_t, body)
if dangling:
    sys.exit("references to tables without a caption: %s" % sorted(set(dangling)))
open(path, "w", encoding="utf-8").write(head + new_body)
changed = {o: n for o, n in mapping.items() if o != n}
print("tables %d; renumbered %s" % (len(old), ", ".join("%d→%d" % kv for kv in sorted(changed.items())) or "none"))
