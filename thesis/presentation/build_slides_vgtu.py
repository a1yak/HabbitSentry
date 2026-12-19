"""Build the MRW3 defence deck in the approved VGTU (VILNIUS TECH) style (task T19b).

The deck is built on the masters and layouts of the MRW2 deck (`template/MRW2_AntonAliaksandrau.pptx`, the
approved VILNIUS TECH template): the title slide uses the layout "1_Titulinis" and every content slide "1_Tekstas"
(logo, title position, date field). Cards, colours and the footer line copy the MRW2 slides. Internal codes of the
report (D0-D4, C1-C6, H1a, P0-P4, S0-S2, panel A/B) are replaced by plain names on the slides and in the notes.

All numbers come from the report (`thesis/MRW3_AntonAliaksandrau.docx`) and `thesis/exp1/outputs/pilot/results/`.
Speaker notes are read from `speech_script.md` ("## Slide N" sections).

Usage: python3 thesis/presentation/build_slides_vgtu.py [output.pptx]
Needs python-pptx and lxml.
"""
import copy
import os
import re
import sys

from lxml import etree
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, "template", "MRW2_AntonAliaksandrau.pptx")
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "MRW3_defence_slides.pptx")

THESIS = ("Automated Cybersecurity Competency Portfolio and Upskilling Plan Building, "
          "Based on Personal Computer Security Scanning Results")
DATE = "January 2027"

# colours of the MRW2 (VGTU) slides
INK, BODY, MUTED = "111827", "374151", "6B7280"
LINE, WHITE = "E5E7EB", "FFFFFF"
BLUE_T, BLUE_L, BLUE = "EEF2FF", "C7D2FE", "1D4ED8"
GREEN_T, GREEN_L, GREEN = "ECFDF5", "BBF7D0", "16A34A"
AMBER_T, AMBER = "FFFBEB", "B45309"
GRAY_T = "F3F4F6"
VGTU_BLUE = "0B3FD1"


def rgb(h):
    return RGBColor.from_string(h)


prs = Presentation(TEMPLATE)
# remove the MRW2 slides, keep masters, layouts and theme
sld_ids = prs.slides._sldIdLst
for sld in list(sld_ids):
    prs.part.drop_rel(sld.rId)
    sld_ids.remove(sld)

LAYOUTS = {l.name: l for m in prs.slide_masters for l in m.slide_layouts}
L_TITLE, L_TEXT = LAYOUTS["1_Titulinis"], LAYOUTS["1_Tekstas"]

notes = {}
script = open(os.path.join(HERE, "speech_script.md"), encoding="utf-8").read()
for m in re.finditer(r"^## Slide (\d+)\n(.*?)(?=^## Slide |\Z)", script, flags=re.S | re.M):
    notes[int(m.group(1))] = m.group(2).strip()


def shadow(shape):
    sp_pr = shape._element.spPr
    eff = etree.SubElement(sp_pr, qn("a:effectLst"))
    sh = etree.SubElement(eff, qn("a:outerShdw"), blurRad="38100", dist="25400", dir="2700000", algn="bl",
                          rotWithShape="0")
    clr = etree.SubElement(sh, qn("a:srgbClr"), val="000000")
    etree.SubElement(clr, qn("a:alpha"), val="25000")


def card(slide, x, y, w, h, fill=WHITE, line=LINE, shade=True, radius=0.06):
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    s.adjustments[0] = radius
    s.fill.solid()
    s.fill.fore_color.rgb = rgb(fill)
    if line:
        s.line.color.rgb = rgb(line)
        s.line.width = Pt(1)
    else:
        s.line.fill.background()
    if shade:
        shadow(s)
    s.text_frame.text = ""
    return s


def text(slide, x, y, w, h, paras, size=14, color=BODY, bold=False, anchor="t", align=None, spacing=None):
    """paras: str, or list of str / (str, dict) / list of runs [(str, dict), ...]."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.05)
    tf.margin_top = tf.margin_bottom = Inches(0.03)
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[anchor]
    if isinstance(paras, str):
        paras = [paras]
    for i, p in enumerate(paras):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        opts = {}
        if isinstance(p, tuple):
            p, opts = p
        runs = p if isinstance(p, list) else [(p, {})]
        if opts.get("bullet"):
            pPr = para._p.get_or_add_pPr()
            pPr.set("marL", "228600")
            pPr.set("indent", "-228600")
            bu = etree.SubElement(pPr, qn("a:buChar"), char="•")
        if align or opts.get("align"):
            para.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[opts.get("align", align)]
        if spacing or opts.get("after"):
            para.space_after = Pt(opts.get("after", spacing or 0))
        for rt, ro in runs:
            r = para.add_run()
            r.text = rt
            f = r.font
            f.size = Pt(ro.get("size", opts.get("size", size)))
            f.bold = ro.get("bold", opts.get("bold", bold))
            f.italic = ro.get("italic", False)
            f.color.rgb = rgb(ro.get("color", opts.get("color", color)))
    return tb


def footer(slide):
    text(slide, 0.0, 7.0, 7.7, 0.25, THESIS, size=9, color="000000")


def content_slide(title, n):
    s = prs.slides.add_slide(L_TEXT)
    for ph in s.placeholders:
        if ph.placeholder_format.type == 1 or ph.placeholder_format.idx == 0:  # title
            ph.text = title
        elif ph.placeholder_format.idx == 11:
            ph.text = DATE
            for r in ph.text_frame.paragraphs[0].runs:
                r.font.size = Pt(9)
    footer(s)
    if notes.get(n):
        s.notes_slide.notes_text_frame.text = notes[n]
    return s


def chip(slide, x, y, w, label, fill, color):
    c = card(slide, x, y, w, 0.34, fill=fill, line=None, shade=False, radius=0.5)
    text(slide, x, y, w, 0.34, label, size=11, bold=True, color=color, anchor="m", align="c")


def heading(slide, x, y, w, label, size=17, color=INK):
    text(slide, x, y, w, 0.4, label, size=size, bold=True, color=color, anchor="m")


def bar_chart(slide, x, y, w, h, cats, vals, title, fmt="0.00", colors=None, vmax=1.0):
    cd = CategoryChartData()
    cd.categories = cats
    cd.add_series(title, vals)
    gf = slide.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(x), Inches(y), Inches(w), Inches(h), cd)
    ch = gf.chart
    ch.has_legend = False
    ch.has_title = True
    ch.chart_title.text_frame.text = title
    tp = ch.chart_title.text_frame.paragraphs[0]
    tp.runs[0].font.size = Pt(13)
    tp.runs[0].font.bold = True
    tp.runs[0].font.color.rgb = rgb(INK)
    plot = ch.plots[0]
    plot.gap_width = 60
    plot.has_data_labels = True
    dl = plot.data_labels
    dl.number_format = fmt
    dl.number_format_is_linked = False
    dl.position = XL_LABEL_POSITION.OUTSIDE_END
    dl.font.size = Pt(12)
    dl.font.color.rgb = rgb(INK)
    ser = plot.series[0]
    for i, pt_ in enumerate(ser.points):
        pt_.format.fill.solid()
        pt_.format.fill.fore_color.rgb = rgb((colors or [BLUE] * len(vals))[i])
    va = ch.value_axis
    va.maximum_scale = vmax
    va.minimum_scale = 0
    va.has_major_gridlines = True
    va.major_gridlines.format.line.color.rgb = rgb(LINE)
    va.tick_labels.font.size = Pt(11)
    va.tick_labels.font.color.rgb = rgb(MUTED)
    va.tick_labels.number_format = fmt
    va.tick_labels.number_format_is_linked = False
    va.format.line.fill.background()
    ca = ch.category_axis
    ca.tick_labels.font.size = Pt(12)
    ca.tick_labels.font.color.rgb = rgb(BODY)
    ca.reverse_order = True
    ca.format.line.color.rgb = rgb(LINE)
    return ch


def table(slide, x, y, w, rows, widths, size=12, header_fill=BLUE_T, row_h=0.36):
    gf = slide.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w), Inches(row_h * len(rows)))
    t = gf.table
    tblPr = t._tbl.tblPr
    for k in list(tblPr.attrib):
        if k in ("bandRow", "firstRow"):
            tblPr.set(k, "0")
    style = tblPr.find(qn("a:tableStyleId"))
    if style is not None:
        style.text = "{5940675A-B579-460E-94D1-54222C63F5DA}"  # "No Style, Table Grid"
    for j, wd in enumerate(widths):
        t.columns[j].width = Inches(wd)
    for i, r in enumerate(rows):
        t.rows[i].height = Inches(row_h)
        for j, v in enumerate(r):
            c = t.cell(i, j)
            c.fill.solid()
            c.fill.fore_color.rgb = rgb(header_fill if i == 0 else WHITE)
            c.margin_left = c.margin_right = Inches(0.08)
            c.margin_top = c.margin_bottom = Inches(0.03)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf = c.text_frame
            tf.text = ""
            run = tf.paragraphs[0].add_run()
            run.text = v
            run.font.size = Pt(size)
            run.font.bold = i == 0
            run.font.color.rgb = rgb(INK if i == 0 else BODY)
            # thin grey borders
            tcPr = c._tc.get_or_add_tcPr()
            for side in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
                ln = etree.SubElement(tcPr, qn(side), w="9525")
                sf = etree.SubElement(ln, qn("a:solidFill"))
                etree.SubElement(sf, qn("a:srgbClr"), val=LINE)
            # schema order: borders before the fill
            fill = tcPr.find(qn("a:solidFill"))
            if fill is not None:
                tcPr.remove(fill)
                tcPr.append(fill)
    return t


# ---------------------------------------------------------------- 1. title
s = prs.slides.add_slide(L_TITLE)
for ph in s.placeholders:
    if ph.placeholder_format.idx == 0:  # as on the MRW2 title slide: 25 pt, regular, anchored at the bottom
        ph.left, ph.top, ph.width, ph.height = Emu(617629), Emu(3255152), Emu(4803457), Emu(2584031)
        ph.text = THESIS
        ph.text_frame.vertical_anchor = MSO_ANCHOR.BOTTOM
        for r in ph.text_frame.paragraphs[0].runs:
            r.font.size = Pt(25)
            r.font.bold = False
    elif ph.placeholder_format.idx == 11:
        ph.text = DATE
    elif ph.placeholder_format.idx == 10:
        ph.text = "Anton Aliaksandrau"
text(s, 2.67, 3.87, 3.78, 0.64, "Supervisor: Simona Ramanauskaitė", size=12, color=WHITE)
if notes.get(1):
    s.notes_slide.notes_text_frame.text = notes[1]

# ---------------------------------------------------------------- 2. problem
s = content_slide("The tool worked, but the research was missing", 2)
card(s, 0.7, 1.2, 5.6, 5.5)
heading(s, 1.0, 1.4, 5.0, "Where the previous milestone ended")
text(s, 1.0, 1.9, 5.0, 2.1, [
    ("HabbitSentry scans a personal computer locally and builds a competency profile", {"bullet": True, "after": 6}),
    ("15 rules on 16 behavioural indicators in 4 areas", {"bullet": True, "after": 6}),
    ("The score uses fixed weights chosen by the author", {"bullet": True})], size=15)
card(s, 1.0, 4.3, 5.0, 2.1, fill=BLUE_T, line=BLUE_L, shade=False)
text(s, 1.2, 4.45, 4.6, 0.35, "Supervisor's verdict", size=14, bold=True, color=BLUE)
text(s, 1.2, 4.85, 4.6, 1.45, "The engineering is fine. The tool must become the measuring instrument, and the thesis "
     "must answer research questions with experiments.", size=15)
card(s, 6.6, 1.2, 6.0, 5.5)
heading(s, 6.9, 1.4, 5.4, "Three assumptions that were never tested")
items = [("Keyword rules find sensitive files",
          "They miss a note with a host, a login and a password but no keyword, and flag documents that only "
          "discuss passwords."),
         ("Fixed weights from one scan reflect competency",
          "The score was never compared with an independent expert judgement; self-assessment cannot be that reference."),
         ("Sending scan results to GenAI is harmless",
          "Nobody measured how much a language model infers about the user from scan-based prompts.")]
for i, (h, d) in enumerate(items):
    yy = 2.0 + i * 1.55
    c = card(s, 6.9, yy + 0.05, 0.5, 0.5, fill=BLUE_T, line=None, shade=False, radius=0.5)
    text(s, 6.9, yy + 0.05, 0.5, 0.5, str(i + 1), size=16, bold=True, color=BLUE, anchor="m", align="c")
    text(s, 7.55, yy, 4.9, 0.4, h, size=14, bold=True, color=INK)
    text(s, 7.55, yy + 0.45, 4.9, 1.0, d, size=13)

# ---------------------------------------------------------------- 3. aim and RQs
s = content_slide("Aim and research questions", 3)
card(s, 0.7, 1.2, 11.9, 1.15, fill=BLUE_T, line=BLUE_L, shade=False)
text(s, 1.0, 1.3, 11.3, 0.95, [[("Aim: ", {"bold": True, "color": BLUE}),
                                ("to evaluate whether local AI methods improve the validity and the privacy of automated "
                                 "personal cybersecurity competency profiling, with HabbitSentry as the measuring instrument.", {})]],
     size=16, anchor="m")
rqs = [("Question 1 · Detection",
        "Does local, content-aware language processing find passwords and personal data in files better than keyword "
        "rules, in English, Lithuanian and Russian?", "Experiment 1 · pilot done", GREEN_T, GREEN),
       ("Question 2 · Profile validity",
        "Do expert-derived weights or fuzzy rules agree better with independent experts than fixed weights? "
        "Do repeated scans add to this?", "Experiment 2 · designed", BLUE_T, BLUE),
       ("Question 3 · GenAI privacy",
        "How much can a language model infer about a person from scan-based prompts, and how do privacy-preserving "
        "set-ups change that inference and the quality of the advice?", "Experiment 3 · designed", BLUE_T, BLUE)]
for i, (h, d, st, f, c) in enumerate(rqs):
    xx = 0.7 + i * 4.05
    card(s, xx, 2.65, 3.8, 4.05)
    text(s, xx + 0.25, 2.85, 3.3, 0.45, h, size=17, bold=True, color=INK)
    text(s, xx + 0.25, 3.4, 3.3, 2.5, d, size=15)
    chip(s, xx + 0.25, 6.1, 3.3, st, f, c)

# ---------------------------------------------------------------- 4. design
s = content_slide("One instrument, three experiments", 4)
card(s, 4.65, 1.15, 4.0, 1.75, fill=BLUE_T, line=BLUE_L, shade=False)
text(s, 4.85, 1.25, 3.6, 0.4, "HabbitSentry v3", size=17, bold=True, color=BLUE, align="c")
text(s, 4.85, 1.7, 3.6, 1.1, "Collects the data and provides the current rules as baselines. It is the measuring "
     "instrument, not the object of evaluation.", size=13, align="c")
exps = [("Experiment 1 · detection", "Pilot run (150 files)", GREEN_T, GREEN,
         "Five detectors decide which files hold secrets in a synthetic corpus in three languages.",
         "Reference: the label of each file, known when the file is generated."),
        ("Experiment 2 · profile validity", "Designed", BLUE_T, BLUE,
         "Fixed weights, expert weights and fuzzy rules; a single scan against repeated scans.",
         "Reference: blind ratings of the profiles by practitioners."),
        ("Experiment 3 · GenAI privacy", "Designed", BLUE_T, BLUE,
         "An attacker language model reads scan-based prompts sent through five privacy set-ups.",
         "Reference: the known attributes of synthetic personas.")]
for i, (h, st, f, c, d, ref) in enumerate(exps):
    xx = 0.7 + i * 4.05
    card(s, xx, 3.2, 3.8, 3.05)
    text(s, xx + 0.2, 3.35, 3.4, 0.4, h, size=15, bold=True, color=INK)
    chip(s, xx + 0.2, 3.8, 2.4, st, f, c)
    text(s, xx + 0.2, 4.25, 3.4, 1.1, d, size=13)
    text(s, xx + 0.2, 5.35, 3.4, 0.8, ref, size=13, bold=True, color=BODY)
text(s, 0.7, 6.4, 11.9, 0.45, "Every reference is fixed before a method sees the data, and the hypotheses and "
     "thresholds were set in advance, so no comparison is circular.", size=13, color=MUTED, align="c")

# ---------------------------------------------------------------- 5. instrument
s = content_slide("HabbitSentry v3 as the measuring instrument", 5)
card(s, 0.7, 1.15, 4.2, 5.55)
heading(s, 0.95, 1.3, 3.8, "16 indicators in 4 areas")
areas = [("Device posture", "firewall, disk encryption, screen lock"),
         ("Browser security", "browsers, extensions, saved passwords"),
         ("File organisation", "sensitive file names in English, Lithuanian, Russian"),
         ("Password management", "reuse, age, password manager")]
tints = [BLUE_T, GREEN_T, AMBER_T, GRAY_T]
for i, (h, d) in enumerate(areas):
    yy = 1.85 + i * 1.2
    card(s, 0.95, yy, 3.7, 1.05, fill=tints[i], line=None, shade=False)
    text(s, 1.1, yy + 0.08, 3.4, 0.35, h, size=14, bold=True, color=INK)
    text(s, 1.1, yy + 0.45, 3.4, 0.55, d, size=12)
card(s, 5.1, 1.15, 3.6, 5.55)
heading(s, 5.35, 1.3, 3.2, "Participant workflow")
steps = ["Consent screen", "Self-assessment (7 questions, before the scan)", "Local scan, usually under a minute",
         "Personal report; the anonymous data file is shown before saving"]
for i, st in enumerate(steps):
    yy = 1.9 + i * 1.0
    card(s, 5.35, yy, 0.45, 0.45, fill=BLUE_T, line=None, shade=False, radius=0.5)
    text(s, 5.35, yy, 0.45, 0.45, str(i + 1), size=14, bold=True, color=BLUE, anchor="m", align="c")
    text(s, 5.95, yy - 0.05, 2.65, 0.9, st, size=13)
text(s, 5.35, 5.85, 3.2, 0.75, "Only counts and findings are kept; no network access.", size=12, color=MUTED)
card(s, 8.9, 1.15, 3.7, 5.55)
heading(s, 9.15, 1.3, 3.3, "Re-validation of v3")
text(s, 9.15, 1.85, 3.3, 0.8, "26 / 26", size=40, bold=True, color=GREEN)
text(s, 9.15, 2.65, 3.3, 0.85, "expected findings in 16 test environments; no false alarms, nothing missed",
     size=12)
text(s, 9.15, 3.6, 3.3, 0.8, "48 / 48", size=40, bold=True, color=GREEN)
text(s, 9.15, 4.4, 3.3, 0.7, "file names in three languages classified correctly", size=12)
card(s, 9.15, 5.4, 3.2, 1.05, fill=AMBER_T, line=None, shade=False)
text(s, 9.3, 5.45, 2.9, 0.95, "Re-run of the device-posture checks on Windows: pending", size=12, color=AMBER,
     anchor="m")

# ---------------------------------------------------------------- 6. corpus
s = content_slide("Experiment 1: a labelled corpus in three languages", 6)
stats = [("150", "files in the pilot"), ("3", "languages, 50 files each"), ("6", "kinds of files"),
         ("9", "file formats, incl. Word")]
for i, (v, l) in enumerate(stats):
    xx = 0.7 + i * 1.75
    text(s, xx, 1.15, 1.7, 0.6, v, size=30, bold=True, color=BLUE)
    text(s, xx, 1.75, 1.65, 0.55, l, size=11, color=BODY)
table(s, 0.7, 2.45, 6.85, [["Kind of file", "Label", "Files"],
                           ["Password after a keyword", "Sensitive", "24"],
                           ["Password without any keyword", "Sensitive", "30"],
                           ["Personal identifiers (codes, IBAN, cards)", "Sensitive", "21"],
                           ["Documents about passwords", "Not sensitive (tricky)", "24"],
                           ["Look-alike strings (hashes, IDs)", "Not sensitive (tricky)", "15"],
                           ["Ordinary documents", "Not sensitive", "36"]],
      [3.55, 2.4, 0.9], size=12, row_h=0.42)
text(s, 0.7, 5.55, 6.85, 1.2, "All values are fictitious but have valid check digits; one shared pool of file names, "
     "so a name does not reveal the label. The context detector was tuned on a separate development set; the pilot "
     "files were used only for evaluation.", size=11, color=MUTED)
card(s, 7.85, 1.15, 4.75, 5.55)
heading(s, 8.1, 1.3, 4.3, "Five detectors, one decision per file")
dets = [("File-name rules", "the tool's current baseline", "Run", GREEN_T, GREEN),
        ("Keyword search", "the tool's keyword lists in the text", "Run", GREEN_T, GREEN),
        ("PII detector", "Presidio (GLiNER could not be installed)", "Run", GREEN_T, GREEN),
        ("Context detector", "a secret-like value next to its context", "Run", GREEN_T, GREEN),
        ("Local language model", "classifier on the device", "Not installable", AMBER_T, AMBER)]
for i, (h, d, st, f, c) in enumerate(dets):
    yy = 1.9 + i * 0.95
    text(s, 8.1, yy, 2.9, 0.35, h, size=14, bold=True, color=INK)
    text(s, 8.1, yy + 0.35, 2.9, 0.55, d, size=11)
    chip(s, 11.0, yy + 0.1, 1.45, st, f, c)

# ---------------------------------------------------------------- 7. F1 result
s = content_slide("Pilot result: reading the context beats keywords", 7)
card(s, 0.7, 1.15, 7.3, 5.55)
bar_chart(s, 0.85, 1.3, 7.0, 4.6, ["File-name rules", "Keyword search", "PII detector", "Context detector"],
          [0.32, 0.50, 0.49, 0.87], "F1 score per detector, 150 pilot files (1 = perfect)",
          colors=["9CA3AF", "9CA3AF", "9CA3AF", BLUE])
text(s, 0.9, 5.95, 6.9, 0.7, "95% intervals: file names 0.21–0.43, keywords 0.39–0.59, PII detector 0.37–0.60 "
     "(bootstrap, 10,000 resamples of files).", size=11, color=MUTED)
card(s, 8.25, 1.15, 4.35, 5.55)
text(s, 8.5, 1.3, 3.9, 0.9, "0.87", size=48, bold=True, color=BLUE)
text(s, 8.5, 2.2, 3.9, 0.7, "F1 of the context detector, 95% interval 0.80–0.92", size=13, bold=True, color=INK)
text(s, 8.5, 3.0, 3.9, 3.6, [
    ("97% of its alerts were correct; it found 79% of the sensitive files", {"bullet": True, "after": 6}),
    ("Almost equal in English, Lithuanian and Russian (0.86, 0.87, 0.87)", {"bullet": True, "after": 6}),
    ("Fewer errors than every other detector (McNemar p < 0.0001)", {"bullet": True, "after": 6}),
    ("Keyword search and the PII detector did not differ (p = 0.16)", {"bullet": True, "after": 6}),
    ("Fast: rule-based detectors under 0.3 ms per file, PII detector about 10 ms", {"bullet": True})], size=13)

# ---------------------------------------------------------------- 8. hypotheses
s = content_slide("What the pilot says about the hypotheses", 8)
hyps = [("Passwords without keywords are found", "Supported", GREEN_T, GREEN, "0.93 vs 0.00",
         "Share of keyword-free password files found: context detector vs keyword search",
         "Difference 0.93 (95% interval 0.83–1.00), above the 0.25 threshold set in advance; 28 of 30 files found, "
         "McNemar p < 0.0001"),
        ("Fewer false alarms on tricky files", "Supported against keywords", GREEN_T, GREEN, "0.05 vs 0.69",
         "False-alarm rate on documents about passwords and look-alike strings: context detector vs keyword search",
         "Against the PII detector (0.05 vs 0.21) the interval of the difference excludes 0, but McNemar p = 0.07: "
         "inconclusive"),
        ("A local language model does even better", "Not tested", AMBER_T, AMBER, "—",
         "Local language model vs context detector",
         "The model could not be installed in the build environment; no results are reported for it")]
for i, (h, st, f, c, v, m, d) in enumerate(hyps):
    xx = 0.7 + i * 4.05
    card(s, xx, 1.15, 3.8, 5.55)
    text(s, xx + 0.2, 1.3, 3.4, 0.75, h, size=16, bold=True, color=INK)
    chip(s, xx + 0.2, 2.1, 3.0, st, f, c)
    text(s, xx + 0.2, 2.6, 3.4, 0.8, v, size=34, bold=True, color=c)
    text(s, xx + 0.2, 3.45, 3.4, 1.0, m, size=12, bold=True, color=BODY)
    text(s, xx + 0.2, 4.55, 3.4, 2.0, d, size=12, color=MUTED)

# ---------------------------------------------------------------- 9. limits and power
s = content_slide("Limits of the pilot and the full corpus size", 9)
lims = [("Same author", "The templates and the context detector were written by the same author, so the corpus may "
         "favour it; on real files its F1 is likely lower."),
        ("Label check pending", "A stratified 20% sample (30 files) still waits for a manual check against the labels."),
        ("Small groups", "5–12 files per kind and language: a recall of 0.70 has a 95% interval of about ±0.25.")]
for i, (h, d) in enumerate(lims):
    yy = 1.15 + i * 1.5
    card(s, 0.7, yy, 5.6, 1.35, fill=[AMBER_T, AMBER_T, GRAY_T][i], line=None, shade=False)
    text(s, 0.95, yy + 0.1, 5.1, 0.35, h, size=15, bold=True, color=INK)
    text(s, 0.95, yy + 0.48, 5.1, 0.85, d, size=12)
card(s, 0.7, 5.7, 5.6, 1.0, fill=BLUE_T, line=BLUE_L, shade=False)
text(s, 0.9, 5.75, 5.2, 0.9, "Full corpus: 450 files (150 per language), generated anew, because the pilot files have "
     "been inspected.", size=13, color=INK, anchor="m")
card(s, 6.6, 1.15, 6.0, 5.55)
bar_chart(s, 6.75, 1.3, 5.7, 4.4, ["150 files", "300 files", "450 files"], [0.45, 0.85, 0.97],
          "Chance to detect the hardest difference (simulation)", colors=["9CA3AF", "9CA3AF", BLUE])
text(s, 6.85, 5.8, 5.5, 0.8, "Hardest comparison: context detector vs PII detector on the tricky files; simulation "
     "with the differences observed in the pilot.", size=11, color=MUTED)

# ---------------------------------------------------------------- 10. experiment 2
s = content_slide("Experiment 2: is the competency profile valid?", 10)
flow = [("Weighting panel", "at least 10 experts: pairwise judgements (AHP, best-worst) and fuzzy rules; inconsistent "
         "judgements are dropped"),
        ("Three scoring methods", "fixed weights (current), expert weights, fuzzy rules"),
        ("30–40 scan profiles", "a single scan, and repeated scans over four weeks"),
        ("Rating panel", "at least 3 practitioners rate each profile blind, 1–5; the median is the reference")]
for i, (h, d) in enumerate(flow):
    xx = 0.7 + i * 3.05
    card(s, xx, 1.15, 2.8, 2.45, fill=BLUE_T if i in (0, 3) else WHITE, line=BLUE_L if i in (0, 3) else LINE,
         shade=i not in (0, 3))
    text(s, xx + 0.15, 1.3, 2.5, 0.4, h, size=15, bold=True, color=INK)
    text(s, xx + 0.15, 1.75, 2.5, 1.8, d, size=12)
    if i < 3:
        text(s, xx + 2.78, 2.1, 0.3, 0.4, "›", size=24, bold=True, color=BLUE, align="c")
h2 = [("Expert weights or fuzzy rules agree better with the rating panel than fixed weights",
       "weighted kappa, paired bootstrap"),
      ("Repeated scans give a smaller error than a single scan", "absolute error, Wilcoxon signed-rank test"),
      ("Self-assessment agrees only weakly with the rating panel (correlation below 0.3)",
       "Spearman correlation; a comparison, never the reference")]
card(s, 0.7, 3.85, 11.9, 2.85)
heading(s, 0.95, 3.95, 11.4, "Hypotheses")
for i, (h, m) in enumerate(h2):
    yy = 4.45 + i * 0.72
    text(s, 0.95, yy, 7.6, 0.65, h, size=14, color=INK, anchor="m")
    text(s, 8.7, yy, 3.7, 0.65, m, size=12, color=MUTED, anchor="m")

# ---------------------------------------------------------------- 11. experiment 3
s = content_slide("Experiment 3: what can a model infer from a scan?", 11)
text(s, 0.7, 1.1, 11.9, 0.75, "30–60 synthetic personas with known attributes are scanned by the instrument; an "
     "attacker model guesses the attributes from the prompt of each set-up, and the rating panel judges the advice.",
     size=14)
pipes = [("Full report", "the whole scan report, unprotected"), ("Minimised", "only what the instrument stores"),
         ("Anonymised on the device", "identifying details removed locally"),
         ("Split sessions", "the profile is spread over separate sessions"),
         ("Mixed users", "several users in one session")]
for i, (h, d) in enumerate(pipes):
    xx = 0.7 + i * 2.4
    card(s, xx, 2.0, 2.2, 1.75, fill=GRAY_T if i == 0 else BLUE_T, line=None, shade=False)
    text(s, xx + 0.12, 2.1, 1.96, 0.7, h, size=14, bold=True, color=INK)
    text(s, xx + 0.12, 2.8, 1.96, 0.9, d, size=12)
h3 = [("From unprotected prompts the attacker guesses attributes better than chance (the majority-class baseline)",
       "top-1 / top-3 accuracy, exact binomial test"),
      ("Anonymisation on the device and split sessions bring the guesses close to chance, while the advice keeps at "
       "least 90% of its usefulness", "Cochran's Q and McNemar (Holm); advice ranking quality, Wilcoxon test")]
card(s, 0.7, 4.0, 11.9, 2.7)
heading(s, 0.95, 4.1, 11.4, "Hypotheses")
for i, (h, m) in enumerate(h3):
    yy = 4.6 + i * 1.0
    text(s, 0.95, yy, 7.6, 0.95, h, size=14, color=INK, anchor="m")
    text(s, 8.7, yy, 3.7, 0.95, m, size=12, color=MUTED, anchor="m")

# ---------------------------------------------------------------- 12. status and next steps
s = content_slide("Where the work stands and what comes next", 12)
card(s, 0.7, 1.15, 5.8, 5.55)
heading(s, 0.95, 1.3, 5.3, "Done")
done = ["HabbitSentry v3 is a validated research instrument: consent, self-assessment, anonymous export; 26 of 26 "
        "findings in 16 test environments",
        "Experiment 1 pilot: the context detector reaches F1 0.87 against 0.50 for keyword search; two hypotheses "
        "supported against keywords",
        "Experiments 2 and 3 designed, with hypotheses, tests and thresholds fixed before data collection"]
for i, d in enumerate(done):
    yy = 1.9 + i * 1.55
    card(s, 0.95, yy + 0.05, 0.45, 0.45, fill=GREEN_T, line=None, shade=False, radius=0.5)
    text(s, 0.95, yy + 0.05, 0.45, 0.45, "✓", size=15, bold=True, color=GREEN, anchor="m", align="c")
    text(s, 1.55, yy, 4.75, 1.45, d, size=13)
card(s, 6.8, 1.15, 5.8, 5.55)
heading(s, 7.05, 1.3, 5.3, "Next steps")
nxt = ["Expert questionnaire, rating forms and personas",
       "Recruit the two expert panels and the volunteers",
       "Full corpus of 450 files; rerun Experiment 1",
       "Expert weights and fuzzy rules; repeated scans of volunteers",
       "Persona environments and the five privacy set-ups",
       "Rating panel judges profiles and advice in one session",
       "Analysis and the final thesis"]
for i, d in enumerate(nxt):
    yy = 1.85 + i * 0.66
    card(s, 7.05, yy + 0.05, 0.42, 0.42, fill=BLUE_T, line=None, shade=False, radius=0.5)
    text(s, 7.05, yy + 0.05, 0.42, 0.42, str(i + 1), size=12, bold=True, color=BLUE, anchor="m", align="c")
    text(s, 7.6, yy, 4.8, 0.55, d, size=13, anchor="m")

prs.save(OUT)
print("saved", OUT, "slides:", len(prs.slides))
