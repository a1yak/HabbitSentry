"""T18b: rebuild the cached table of contents and the lists of figures and tables in the unpacked working copy.

Usage: python3 rebuild_front_lists.py UNPACKED_DIR RENDERED_PDF
  - adds a _Toc bookmark to every Heading1-3 paragraph that has none;
  - replaces the cached result of the TOC field (\\o "1-3") with one entry per heading, with PAGEREF fields whose
    cached page numbers are taken from RENDERED_PDF (PDF page index, as the original TOC used);
  - replaces the typed list under "Table of Figures" with one entry per "Fig. N." caption and adds a
    "List of Tables" block with one entry per "Table N." caption (plain text, page numbers from the PDF).
Run it twice (render in between) until the page numbers are stable. Word recomputes the TOC when the field is
updated; the lists are typed text and must be re-run after page changes.
"""
import re, subprocess, sys
from xml.sax.saxutils import escape

udir, pdf = sys.argv[1], sys.argv[2]
path = udir + "/word/document.xml"
x = open(path, encoding="utf-8").read()


def T(p):
    return "".join(re.findall(r"<w:t(?: [^>]*)?>([^<]*)</w:t>", p))


def norm(s):
    s = s.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
    return re.sub(r"\s+", " ", s).strip()


n_pages = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", pdf], capture_output=True, text=True).stdout).group(1))
pages = [""] + [norm(subprocess.run(["pdftotext", "-f", str(i), "-l", str(i), pdf, "-"], capture_output=True, text=True).stdout)
                for i in range(1, n_pages + 1)]
raw_pages = [""] + [subprocess.run(["pdftotext", "-layout", "-f", str(i), "-l", str(i), pdf, "-"], capture_output=True, text=True).stdout
                    for i in range(1, n_pages + 1)]
start = next(i for i in range(1, n_pages + 1) if pages[i].startswith("INTRODUCTION"))

# ---- 1. headings and bookmarks
toc_end = x.find("</w:sdtContent>", x.find("Table of Contents"))
max_id = max(int(i) for i in re.findall(r'<w:bookmarkStart w:id="(\d+)"', x))
heads = []
out, pos, k = [], toc_end, 0
for m in re.finditer(r"<w:p [^>]*>.*?</w:p>|<w:p>.*?</w:p>", x[toc_end:], flags=re.S):
    p = m.group(0)
    hm = re.search(r'<w:pStyle w:val="Heading([123])"/>', p)
    if not hm:
        continue
    bm = re.search(r'w:name="(_Toc\d+)"', p)
    if bm:
        name = bm.group(1)
    else:
        k += 1
        max_id += 1
        name = "_Toc91%06d" % k
        while name in x:
            k += 1
            name = "_Toc91%06d" % k
        new = re.sub(r"(</w:pPr>)", r'\1<w:bookmarkStart w:id="%d" w:name="%s"/>' % (max_id, name), p, count=1)
        new = new[:-len("</w:p>")] + '<w:bookmarkEnd w:id="%d"/></w:p>' % max_id
        a = toc_end + m.start()
        out.append((a, a + len(p), new))
    heads.append((int(hm.group(1)), T(p), name))
for a, b, new in sorted(out, reverse=True):
    x = x[:a] + new + x[b:]

pg = start
head_pages = []
for lvl, text, name in heads:
    key = norm(text)[:40]
    found = next((i for i in range(pg, n_pages + 1) if key in pages[i]), None)
    if found is None:
        sys.exit("heading not found in PDF: %r" % text)
    pg = found
    head_pages.append((lvl, text, name, found))

# ---- 2. TOC field result
RPR_P = ('<w:rPr><w:rFonts w:asciiTheme="minorHAnsi" w:eastAsiaTheme="minorEastAsia" w:hAnsiTheme="minorHAnsi" '
         'w:cstheme="minorBidi"/><w:noProof/><w:kern w:val="2"/><w:lang w:val="en-GB" w:eastAsia="en-GB"/>'
         '<w14:ligatures w14:val="standardContextual"/></w:rPr>')
R = '<w:r><w:rPr><w:noProof/><w:webHidden/></w:rPr>%s</w:r>'
entries = []
for n, (lvl, text, name, page) in enumerate(head_pages):
    field_start = ""
    if n == 0:
        field_start = ('<w:r><w:fldChar w:fldCharType="begin"/></w:r><w:r><w:instrText xml:space="preserve"> TOC \\o "1-3" \\h \\z \\u '
                       '</w:instrText></w:r><w:r><w:fldChar w:fldCharType="separate"/></w:r>')
    entries.append(
        '<w:p><w:pPr><w:pStyle w:val="TOC%d"/><w:tabs><w:tab w:val="right" w:leader="dot" w:pos="9628"/></w:tabs>%s</w:pPr>%s'
        '<w:hyperlink w:anchor="%s" w:history="1"><w:r><w:rPr><w:rStyle w:val="Hyperlink"/><w:noProof/><w:lang w:val="en-GB"/></w:rPr>'
        '<w:t xml:space="preserve">%s</w:t></w:r>%s%s%s%s%s</w:hyperlink></w:p>' % (
            lvl, RPR_P, field_start, name, text, R % "<w:tab/>", R % '<w:fldChar w:fldCharType="begin"/>',
            R % ('<w:instrText xml:space="preserve"> PAGEREF %s \\h </w:instrText>' % name),
            R % '<w:fldChar w:fldCharType="separate"/>' + R % ("<w:t>%d</w:t>" % page), R % '<w:fldChar w:fldCharType="end"/>'))
toc_start = x.find("<w:sdtContent>", x.rfind("<w:sdt>", 0, x.find("Table of Contents") + 2000)) + len("<w:sdtContent>")
toc_end = x.find("</w:sdtContent>", toc_start)
content = x[toc_start:toc_end]
paras = re.findall(r"<w:p [^>]*>.*?</w:p>|<w:p [^>]*/>|<w:p>.*?</w:p>", content, flags=re.S)
head_p = paras[0]
end_p = paras[-1]
assert 'TOCHeading' in head_p and 'fldCharType="end"' in end_p and "instrText" not in end_p
x = x[:toc_start] + head_p + "".join(entries) + end_p + x[toc_end:]

# ---- 3. lists of figures and tables
caps = {}
for i in range(start, n_pages + 1):
    for m in re.finditer(r"^\s*((Table|Fig\.) ([A-Z]?\d+))\.", raw_pages[i], flags=re.M):
        caps.setdefault(m.group(1), i)
cap_texts = []
body_start = x.find('w:name="_Toc232371141"')  # INTRODUCTION heading: captions are searched only in the body
assert body_start > 0
for m in re.finditer(r"<w:p [^>]*>.*?</w:p>|<w:p>.*?</w:p>", x[body_start:], flags=re.S):
    t = T(m.group(0)).strip()
    cm = re.match(r"^((Table|Fig\.) ([A-Z]?\d+))\.", t)
    if cm and len(t) < 300 and "ThesisReference" not in m.group(0):
        cap_texts.append((cm.group(2), cm.group(3), cm.group(1), t))  # appendix captions: "Table A1."
figs = [c for c in cap_texts if c[0] == "Fig."]
tabs = [c for c in cap_texts if c[0] == "Table"]
def _check(cs):
    num = [int(c[1]) for c in cs if c[1].isdigit()]
    assert num == list(range(1, len(num) + 1)), [c[1] for c in cs]
    assert all(c[1].isdigit() for c in cs[:len(num)]), [c[1] for c in cs]  # appendix captions come last


_check(figs)
_check(tabs)


def entry(text, page):
    return ('<w:p><w:pPr><w:tabs><w:tab w:val="right" w:leader="dot" w:pos="9628"/></w:tabs><w:rPr><w:color w:val="000000" '
            'w:themeColor="text1"/></w:rPr></w:pPr><w:r><w:rPr><w:color w:val="000000" w:themeColor="text1"/><w:lang w:val="en-GB"/>'
            '</w:rPr><w:t xml:space="preserve">%s</w:t></w:r><w:r><w:rPr><w:color w:val="000000" w:themeColor="text1"/></w:rPr><w:tab/>'
            '</w:r><w:r><w:rPr><w:color w:val="000000" w:themeColor="text1"/><w:lang w:val="en-GB"/></w:rPr><w:t>%d</w:t></w:r></w:p>' % (text, page))


tof = re.search(r'<w:p [^>]*>(?:(?!</w:p>).)*<w:t>Table of Figures</w:t></w:r></w:p>', x, flags=re.S)
anchor = x.find('<w:p w14:paraId="61CC4CCA"', tof.end())
assert tof and anchor > 0 and anchor - tof.end() < 20000
lot_head = tof.group(0).replace("<w:t>Table of Figures</w:t>", "<w:t>List of Tables</w:t>").replace("<w:lastRenderedPageBreak/>", "")
lot_head = re.sub(r' w14:paraId="[^"]+"| w14:textId="[^"]+"', "", lot_head)
block = "".join(entry(t, caps[k]) for _, _, k, t in figs) + lot_head + "".join(entry(t, caps[k]) for _, _, k, t in tabs)
x = x[:tof.end()] + block + x[anchor:]

open(path, "w", encoding="utf-8").write(x)
print("headings %d (new bookmarks %d), figures %d, tables %d" % (len(heads), len(out), len(figs), len(tabs)))
for lvl, text, name, page in head_pages:
    print("  " * (lvl - 1) + "%s ... %d" % (norm(text)[:70], page))
