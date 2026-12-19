// Builds thesis/presentation/MRW3_defence_slides.pptx (task T19, GOAL D4).
// Every number on the slides comes from the working copy of the report
// (thesis/MRW3_AntonAliaksandrau.docx) and from thesis/exp1/outputs/pilot/results/.
//
// Speaker notes are read from speech_script.md (T20).
// Run (see README.md):  NODE_PATH=<dir>/node_modules node build_slides.js [out.pptx]
// Needs the npm packages pptxgenjs, react-icons, react, react-dom, sharp.
// Optional: APPLY_THEME=<path to apply_theme.js of the pptx skill> writes the theme colours.

const path = require("path");
const pptxgen = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const fa = require("react-icons/fa");

const OUT = process.argv[2] || path.join(__dirname, "MRW3_defence_slides.pptx");

// ---------- theme ----------
const THEME = {
  name: "HabbitSentry MRW3",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1F2A2E", lt1: "FFFFFF", dk2: "16343A", lt2: "EEF3F2",
    accent1: "1E6B5C", accent2: "E08A1E", accent3: "7FA99B", accent4: "B5482F",
    accent5: "5B6770", accent6: "C9D8D3", hlink: "1E6B5C", folHlink: "5B6770",
  },
};
const K = {
  ink: THEME.colors.dk1, night: THEME.colors.dk2, white: "FFFFFF", mist: THEME.colors.lt2,
  pine: THEME.colors.accent1, amber: THEME.colors.accent2, sage: THEME.colors.accent3,
  rust: THEME.colors.accent4, slate: THEME.colors.accent5, pale: THEME.colors.accent6,
  muted: "5B6770", line: "C9D8D3",
};
const HF = THEME.headFontFace, BF = THEME.bodyFontFace;

// ---------- icons ----------
async function icon(Comp, color, size = 256) {
  const svg = ReactDOMServer.renderToStaticMarkup(
    React.createElement(Comp, { color: "#" + color, size: String(size) }));
  const buf = await sharp(Buffer.from(svg)).png().toBuffer();
  return "image/png;base64," + buf.toString("base64");
}

// circle badge with an icon (the deck's motif)
function badge(slide, img, x, y, d, fill, name) {
  slide.addShape("ellipse", { x, y, w: d, h: d, fill: { color: fill }, line: { color: fill }, objectName: name + " circle" });
  const p = d * 0.22;
  slide.addImage({ data: img, x: x + p, y: y + p, w: d - 2 * p, h: d - 2 * p, objectName: name + " icon", altText: name });
}

function card(slide, x, y, w, h, fill, name, shadow = true) {
  const opts = { x, y, w, h, fill: { color: fill }, line: { color: fill }, rectRadius: 0.12, objectName: name };
  if (shadow) opts.shadow = { type: "outer", color: "000000", opacity: 0.12, blur: 6, offset: 2, angle: 90 };
  slide.addShape("roundRect", opts);
}

function txt(slide, text, o) {
  slide.addText(text, Object.assign({ isTextBox: true, fontFace: BF, color: K.ink, valign: "top", margin: 0 }, o));
}

async function main() {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5 in
  pres.author = "Anton Aliaksandrau";
  pres.title = "MRW3 defence: HabbitSentry as a research instrument";
  pres.subject = "Master's thesis, VILNIUS TECH";
  pres.theme = { headFontFace: HF, bodyFontFace: BF };

  // speaker notes come from speech_script.md (task T20), one "## Slide N" section per slide
  const fs = require("fs");
  const notes = {};
  const scriptPath = path.join(__dirname, "speech_script.md");
  if (fs.existsSync(scriptPath)) {
    fs.readFileSync(scriptPath, "utf8").split(/^## Slide (\d+)\s*$/m).forEach((part, i, arr) => {
      if (i % 2 === 1) notes[Number(part)] = arr[i + 1].trim();
    });
  }
  const slides = [];
  const addSlide = pres.addSlide.bind(pres);
  pres.addSlide = (o) => { const sl = addSlide(o); slides.push(sl); return sl; };

  const footer = { text: "HabbitSentry · MRW3", options: { x: 0.6, y: 7.0, w: 6, h: 0.3, fontFace: BF, fontSize: 10, color: K.muted } };

  pres.defineSlideMaster({
    title: "Title dark",
    background: { color: K.night },
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 1.7, w: 8.2, h: 2.4, fontFace: HF, fontSize: 32, bold: true, color: K.white, valign: "top", align: "left", margin: 0 }, text: "" } },
      { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 4.4, w: 8.2, h: 0.6, fontFace: BF, fontSize: 18, color: K.pale, valign: "top", align: "left", margin: 0 }, text: "" } },
    ],
  });
  pres.defineSlideMaster({
    title: "Title only",
    background: { color: K.white },
    margin: [0.5, 0.6, 0.6, 0.6],
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.4, w: 12.1, h: 0.85, fontFace: HF, fontSize: 32, bold: true, color: K.night, valign: "middle", align: "left", margin: 0 }, text: "" } },
      { text: footer },
    ],
    slideNumber: { x: 12.2, y: 7.0, w: 0.5, h: 0.3, fontFace: BF, fontSize: 10, color: K.muted, align: "right" },
  });
  pres.defineSlideMaster({
    title: "Closing dark",
    background: { color: K.night },
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.4, w: 12.1, h: 0.85, fontFace: HF, fontSize: 32, bold: true, color: K.white, valign: "middle", align: "left", margin: 0 }, text: "" } },
    ],
    slideNumber: { x: 12.2, y: 7.0, w: 0.5, h: 0.3, fontFace: BF, fontSize: 10, color: K.pale, align: "right" },
  });

  const I = {
    shield: await icon(fa.FaShieldAlt, K.white),
    search: await icon(fa.FaSearch, K.white),
    balance: await icon(fa.FaBalanceScale, K.white),
    secret: await icon(fa.FaUserSecret, K.white),
    laptop: await icon(fa.FaLaptop, K.white),
    globe: await icon(fa.FaGlobe, K.white),
    folder: await icon(fa.FaFolderOpen, K.white),
    key: await icon(fa.FaKey, K.white),
    file: await icon(fa.FaFileAlt, K.white),
    users: await icon(fa.FaUsers, K.white),
    robot: await icon(fa.FaRobot, K.white),
    check: await icon(fa.FaCheck, K.white),
    flask: await icon(fa.FaFlask, K.white),
    calendar: await icon(fa.FaCalendarAlt, K.white),
  };

  const T = (title, section) => {
    const s = pres.addSlide({ masterName: "Title only", sectionTitle: section });
    s.addText(title, { placeholder: "title" });
    return s;
  };

  // ===== 1. Title =====
  pres.addSection({ title: "Opening" });
  {
    const s = pres.addSlide({ masterName: "Title dark", sectionTitle: "Opening" });
    s.addText("Automated Cybersecurity Competency Portfolio and Upskilling Plan Building, Based on Personal Computer Security Scanning Results", { placeholder: "title" });
    s.addText("MRW3: from a scanning prototype to a research instrument", { placeholder: "body" });
    txt(s, "Anton Aliaksandrau · DIIfmu-25\nEngineering of Artificial Intelligence · Vilnius Gediminas Technical University\nJanuary 2027",
      { x: 0.8, y: 5.4, w: 8.2, h: 1.1, fontSize: 14, color: K.pale, paraSpaceAfter: 4 });
    s.addShape("ellipse", { x: 9.9, y: 2.0, w: 2.6, h: 2.6, fill: { color: K.amber }, line: { color: K.amber }, objectName: "title badge" });
    s.addImage({ data: I.shield, x: 10.55, y: 2.65, w: 1.3, h: 1.3, objectName: "title icon", altText: "Shield" });
    txt(s, "HabbitSentry", { x: 9.6, y: 4.9, w: 3.2, h: 0.5, fontFace: HF, fontSize: 22, bold: true, color: K.white, align: "center" });
  }

  // ===== 2. Problem =====
  pres.addSection({ title: "Problem and questions" });
  {
    const s = T("The tool worked, but the research was missing", "Problem and questions");
    card(s, 0.6, 1.55, 4.3, 4.3, K.mist, "MRW2 card", false);
    txt(s, "After MRW2", { x: 0.9, y: 1.8, w: 3.8, h: 0.45, fontFace: HF, fontSize: 20, bold: true, color: K.night });
    txt(s, [
      { text: "HabbitSentry scans a personal computer locally and builds a competency profile", options: { bullet: true, breakLine: true } },
      { text: "15 rules on 16 behavioural indicators in 4 domains", options: { bullet: true, breakLine: true } },
      { text: "Score with fixed weights chosen by the author", options: { bullet: true, breakLine: true } },
      { text: "Supervisor: the engineering is fine; the tool must become the measuring instrument and the thesis must answer research questions with experiments", options: { bullet: true } },
    ], { x: 0.9, y: 2.4, w: 3.8, h: 3.9, fontSize: 15, paraSpaceAfter: 8 });

    txt(s, "Three assumptions that had not been tested", { x: 5.4, y: 1.6, w: 7.3, h: 0.45, fontFace: HF, fontSize: 20, bold: true, color: K.night });
    const rows = [
      [I.search, "Keyword rules find sensitive files", "They miss a note holding host, login and password without any keyword, and flag documents that only discuss passwords."],
      [I.balance, "Fixed weights from one scan reflect competency", "The score was never compared with an independent expert judgement; self-assessment cannot be that reference."],
      [I.secret, "Sending scan results to GenAI is harmless", "Nobody measured how much a language model infers about the user from scan-based prompts."],
    ];
    rows.forEach(([img, head, body], i) => {
      const y = 2.25 + i * 1.4;
      badge(s, img, 5.4, y + 0.1, 0.8, [K.pine, K.amber, K.rust][i], "assumption " + (i + 1));
      txt(s, head, { x: 6.45, y, w: 6.25, h: 0.4, fontSize: 17, bold: true, color: K.ink });
      txt(s, body, { x: 6.45, y: y + 0.42, w: 6.25, h: 0.85, fontSize: 14, color: K.muted });
    });
  }

  // ===== 3. Aim and RQs =====
  {
    const s = T("Aim and research questions", "Problem and questions");
    txt(s, [
      { text: "Aim: ", options: { bold: true, color: K.pine } },
      { text: "to evaluate whether local AI methods improve the validity and the privacy of automated personal cybersecurity competency profiling, with HabbitSentry as the measuring instrument." },
    ], { x: 0.6, y: 1.45, w: 12.1, h: 0.8, fontSize: 17 });
    const rq = [
      [I.search, K.pine, "RQ1 · Detection", "Does local, content-aware NLP find credentials and sensitive data in personal files better than keyword rules, in EN, LT and RU?", "Experiment 1 · pilot run"],
      [I.balance, K.amber, "RQ2 · Profile validity", "Do AHP weights or fuzzy inference agree better with an independent expert panel than fixed weights? Do repeated scans add to this?", "Experiment 2 · designed"],
      [I.secret, K.rust, "RQ3 · GenAI privacy", "How much can an LLM infer about a person from scan-based prompts, and how do privacy-preserving pipelines change inference and advice quality?", "Experiment 3 · designed"],
    ];
    rq.forEach(([img, col, head, body, foot], i) => {
      const x = 0.6 + i * 4.1;
      card(s, x, 2.5, 3.85, 4.1, K.mist, head + " card");
      badge(s, img, x + 0.3, 2.8, 0.85, col, head);
      txt(s, head, { x: x + 0.3, y: 3.85, w: 3.3, h: 0.45, fontFace: HF, fontSize: 19, bold: true, color: K.night });
      txt(s, body, { x: x + 0.3, y: 4.35, w: 3.3, h: 1.6, fontSize: 14 });
      txt(s, foot, { x: x + 0.3, y: 6.05, w: 3.3, h: 0.35, fontSize: 13, bold: true, color: col });
    });
  }

  // ===== 4. Research design =====
  pres.addSection({ title: "Design and instrument" });
  {
    const s = T("One instrument, three experiments, independent references", "Design and instrument");
    card(s, 0.6, 2.75, 3.2, 2.3, K.night, "instrument box");
    badge(s, I.shield, 0.85, 3.0, 0.7, K.amber, "instrument");
    txt(s, "HabbitSentry v3", { x: 1.7, y: 3.1, w: 2.0, h: 0.5, fontFace: HF, fontSize: 18, bold: true, color: K.white });
    txt(s, "Collects the data and provides the rule baselines D0, D1 and S0. It is not itself the object of evaluation.",
      { x: 0.85, y: 3.85, w: 2.75, h: 1.1, fontSize: 13, color: K.pale });

    const ex = [
      ["Experiment 1 · RQ1", "Detectors on a synthetic multilingual corpus", "Reference: file labels known by construction", "Pilot run (150 files)", K.pine],
      ["Experiment 2 · RQ2", "Fixed, AHP/BWM and fuzzy scoring; single vs repeated scans", "Reference: blind ratings of expert panel B", "Semester 4", K.amber],
      ["Experiment 3 · RQ3", "Attacker LLM on scan-based prompts, pipelines P0–P4", "Reference: attributes of synthetic personas", "Semester 4", K.rust],
    ];
    ex.forEach(([h, a, r, st, col], i) => {
      const y = 1.45 + i * 1.6;
      const ty = y + 0.75, sy = 3.9;
      s.addShape("line", { x: 3.8, y: Math.min(sy, ty), w: 0.75, h: Math.max(Math.abs(ty - sy), 0.001), line: { color: K.sage, width: 2, endArrowType: "triangle" }, flipV: ty < sy, objectName: "arrow " + (i + 1) });
      card(s, 4.6, y, 5.6, 1.45, K.mist, h + " box");
      txt(s, h, { x: 4.85, y: y + 0.15, w: 5.1, h: 0.35, fontSize: 16, bold: true, color: col });
      txt(s, a, { x: 4.85, y: y + 0.52, w: 5.1, h: 0.4, fontSize: 14 });
      txt(s, r, { x: 4.85, y: y + 0.95, w: 5.1, h: 0.4, fontSize: 14, italic: true, color: K.muted });
      s.addShape("roundRect", { x: 10.5, y: y + 0.45, w: 2.2, h: 0.6, fill: { color: i === 0 ? K.pine : K.white }, line: { color: i === 0 ? K.pine : K.sage, width: 1.25 }, rectRadius: 0.3, objectName: "status " + (i + 1) });
      txt(s, st, { x: 10.5, y: y + 0.45, w: 2.2, h: 0.6, fontSize: 13, bold: true, color: i === 0 ? K.white : K.night, align: "center", valign: "middle" });
    });
    txt(s, "Every reference is fixed before the method sees the data, so no comparison is circular. Hypotheses and thresholds were fixed in advance (Table 1 of the report).",
      { x: 0.6, y: 6.35, w: 12.1, h: 0.4, fontSize: 13, color: K.muted });
  }

  // ===== 5. Instrument =====
  {
    const s = T("HabbitSentry v3 as the measuring instrument", "Design and instrument");
    txt(s, "16 indicators in 4 domains", { x: 0.6, y: 1.45, w: 4.0, h: 0.4, fontFace: HF, fontSize: 18, bold: true, color: K.night });
    [[I.laptop, "Device posture", "firewall, disk encryption, screen lock"], [I.globe, "Browser security", "browsers, extensions, saved passwords"],
     [I.folder, "File organization", "sensitive file names in EN, LT, RU"], [I.key, "Password management", "reuse, age, password manager"]].forEach(([img, h, b], i) => {
      const y = 2.0 + i * 1.1;
      badge(s, img, 0.6, y, 0.7, K.pine, h);
      txt(s, h, { x: 1.5, y: y + 0.02, w: 3.2, h: 0.35, fontSize: 15, bold: true });
      txt(s, b, { x: 1.5, y: y + 0.37, w: 3.2, h: 0.35, fontSize: 13, color: K.muted });
    });

    txt(s, "Participant workflow", { x: 5.0, y: 1.45, w: 4.0, h: 0.4, fontFace: HF, fontSize: 18, bold: true, color: K.night });
    ["Consent screen", "Self-assessment (7 items, before the scan)", "Local scan, usually under a minute", "Personal report; anonymous data file shown before saving"].forEach((t, i) => {
      const y = 2.0 + i * 1.1;
      s.addShape("ellipse", { x: 5.0, y: y + 0.08, w: 0.55, h: 0.55, fill: { color: K.amber }, line: { color: K.amber }, objectName: "step " + (i + 1) });
      txt(s, String(i + 1), { x: 5.0, y: y + 0.08, w: 0.55, h: 0.55, fontSize: 16, bold: true, color: K.white, align: "center", valign: "middle" });
      txt(s, t, { x: 5.75, y: y + 0.05, w: 3.3, h: 0.7, fontSize: 14, valign: "middle" });
    });
    txt(s, "Only counts and findings are kept; names, web origins and file names stay in memory. No network access.",
      { x: 5.0, y: 6.3, w: 4.0, h: 0.6, fontSize: 12, italic: true, color: K.muted });

    card(s, 9.5, 1.5, 3.2, 5.2, K.night, "validation card");
    txt(s, "Re-validation of v3", { x: 9.75, y: 1.7, w: 2.8, h: 0.4, fontSize: 15, bold: true, color: K.pale });
    txt(s, "26 / 0 / 0", { x: 9.75, y: 2.2, w: 2.8, h: 0.8, fontFace: HF, fontSize: 36, bold: true, color: K.amber });
    txt(s, "TP / FP / FN in 16 controlled environments (11 original + 5 regression)", { x: 9.75, y: 3.0, w: 2.8, h: 0.9, fontSize: 13, color: K.white });
    txt(s, "48 / 48", { x: 9.75, y: 4.05, w: 2.8, h: 0.8, fontFace: HF, fontSize: 36, bold: true, color: K.amber });
    txt(s, "file-name cases in EN, LT and RU classified correctly", { x: 9.75, y: 4.85, w: 2.8, h: 0.6, fontSize: 13, color: K.white });
    txt(s, "Windows posture re-run: pending", { x: 9.75, y: 5.9, w: 2.8, h: 0.5, fontSize: 12, italic: true, color: K.pale });
  }

  // ===== 6. Experiment 1 design =====
  pres.addSection({ title: "Experiment 1 pilot" });
  {
    const s = T("Experiment 1: a labelled synthetic corpus in three languages", "Experiment 1 pilot");
    [["150", "files in the pilot"], ["3", "languages, 50 files each"], ["6", "classes C1–C6"], ["9", "file formats incl. .docx"]].forEach(([n, l], i) => {
      const x = 0.6 + i * 1.6;
      txt(s, n, { x, y: 1.5, w: 1.5, h: 0.75, fontFace: HF, fontSize: 40, bold: true, color: K.pine });
      txt(s, l, { x, y: 2.25, w: 1.45, h: 0.6, fontSize: 12, color: K.muted });
    });
    const rows = [
      ["Class", "Content", "Label", "Files"],
      ["C1", "Credentials after a keyword", "Sensitive", "24"],
      ["C2", "Credentials without keywords", "Sensitive", "30"],
      ["C3", "Personal identifiers (codes, IBAN, cards)", "Sensitive", "21"],
      ["C4", "Documents about passwords", "Hard negative", "24"],
      ["C5", "Look-alike strings (hashes, UUIDs)", "Hard negative", "15"],
      ["C6", "Ordinary documents", "Not sensitive", "36"],
    ].map((r, ri) => r.map((c) => ({ text: c, options: ri === 0 ? { bold: true, color: K.white, fill: { color: K.night } } : {} })));
    s.addTable(rows, { x: 0.6, y: 3.05, w: 6.3, colW: [0.7, 3.3, 1.5, 0.8], fontFace: BF, fontSize: 13, color: K.ink, border: { type: "solid", pt: 0.75, color: K.line }, rowH: 0.42, margin: 0.06, objectName: "class table" });
    txt(s, "Fictitious values with valid check digits; reserved domains; one shared pool of file names, so the name does not reveal the class.",
      { x: 0.6, y: 6.15, w: 6.3, h: 0.6, fontSize: 12, italic: true, color: K.muted });

    txt(s, "Five detectors, one decision per file", { x: 7.4, y: 1.5, w: 5.3, h: 0.4, fontFace: HF, fontSize: 18, bold: true, color: K.night });
    const det = [
      ["D0", "File-name rules (v3 baseline)", "Run", K.pine],
      ["D1", "Content keywords (v3 lists)", "Run", K.pine],
      ["D2", "PII detection: Presidio, GLiNER", "Presidio only", K.amber],
      ["D3", "Candidates and co-occurrence", "Run", K.pine],
      ["D4", "Local language-model classifier", "Not installable", K.rust],
    ];
    det.forEach(([id, d, st, col], i) => {
      const y = 2.05 + i * 0.9;
      card(s, 7.4, y, 5.3, 0.75, K.mist, id + " row", false);
      txt(s, id, { x: 7.6, y, w: 0.6, h: 0.75, fontFace: HF, fontSize: 18, bold: true, color: K.night, valign: "middle" });
      txt(s, d, { x: 8.25, y, w: 2.75, h: 0.75, fontSize: 14, valign: "middle" });
      txt(s, st, { x: 11.0, y, w: 1.55, h: 0.75, fontSize: 13, bold: true, color: col, align: "right", valign: "middle" });
    });
    txt(s, "D3 thresholds were set on a separate development set (60 files, other seed); the pilot files were used only for evaluation.",
      { x: 7.4, y: 6.45, w: 5.3, h: 0.45, fontSize: 12, italic: true, color: K.muted });
  }

  // ===== 7. Results F1 =====
  {
    const s = T("Pilot result: reading context beats keywords", "Experiment 1 pilot");
    s.addChart(pres.ChartType.bar, [{ name: "F1", labels: ["D0 file names", "D1 keywords", "D2 Presidio", "D3 context"], values: [0.32, 0.50, 0.49, 0.87] }], {
      x: 0.6, y: 1.45, w: 7.4, h: 4.9, barDir: "col", chartColors: [K.sage, K.sage, K.sage, K.pine],
      showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.00", dataLabelFontSize: 14, dataLabelColor: K.ink, dataLabelFontFace: "+mn-lt",
      showTitle: true, title: "File-level F1 on 150 pilot files", titleFontSize: 15, titleColor: K.night, titleFontFace: "+mn-lt",
      valAxisMinVal: 0, valAxisMaxVal: 1, valAxisMajorUnit: 0.25, valAxisLabelFormatCode: "0.00",
      catAxisLabelColor: K.muted, valAxisLabelColor: K.muted, catAxisLabelFontSize: 13, valAxisLabelFontSize: 11,
      catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt",
      valGridLine: { color: "E3E8E6", size: 0.5 }, catGridLine: { style: "none" }, showLegend: false, barGapWidthPct: 60,
      objectName: "F1 chart", altText: "Bar chart of F1: D0 0.32, D1 0.50, D2 0.49, D3 0.87",
    });
    card(s, 8.4, 1.5, 4.3, 4.85, K.mist, "result card", false);
    txt(s, "0.87", { x: 8.7, y: 1.7, w: 3.8, h: 0.9, fontFace: HF, fontSize: 48, bold: true, color: K.pine });
    txt(s, "F1 of D3, 95% CI [0.80, 0.92]; precision 0.97, recall 0.79", { x: 8.7, y: 2.6, w: 3.8, h: 0.6, fontSize: 14 });
    txt(s, [
      { text: "Almost equal in EN, LT and RU (0.86, 0.87, 0.87)", options: { bullet: true, breakLine: true } },
      { text: "D3 made fewer errors than every other detector (McNemar p < 0.0001)", options: { bullet: true, breakLine: true } },
      { text: "D1 and Presidio did not differ (p = 0.16)", options: { bullet: true, breakLine: true } },
      { text: "Rule-based detectors: under 0.3 ms per file; Presidio about 10 ms", options: { bullet: true } },
    ], { x: 8.7, y: 3.4, w: 3.8, h: 2.8, fontSize: 14, paraSpaceAfter: 6 });
    txt(s, "F1 95% CIs: D0 [0.21, 0.43], D1 [0.39, 0.59], D2 [0.37, 0.60]. Bootstrap, 10,000 resamples of files.",
      { x: 0.6, y: 6.45, w: 12.1, h: 0.35, fontSize: 12, italic: true, color: K.muted });
  }

  // ===== 8. Hypotheses =====
  {
    const s = T("What the pilot says about H1a–H1c", "Experiment 1 pilot");
    const hs = [
      ["H1a", "Supported", K.pine, "0.93 vs 0.00", "Recall on credentials without keywords (C2): D3 vs D1", "Difference 0.93 [0.83, 1.00], above the 0.25 threshold; 28 / 0 discordant files, McNemar p < 0.0001"],
      ["H1b", "Supported vs D1\nInconclusive vs D2", K.amber, "0.05 vs 0.69", "False-positive rate on hard negatives (C4–C5): D3 vs D1", "vs Presidio: 0.05 vs 0.21, CI of the difference [−0.28, −0.03] excludes 0, but McNemar p = 0.07 (7 / 1)"],
      ["H1c", "Not tested", K.rust, "—", "Local LLM classifier D4 vs D3", "D4 could not be installed in the build environment; no results are reported for it"],
    ];
    hs.forEach(([id, verdict, col, big, metric, detail], i) => {
      const x = 0.6 + i * 4.1;
      card(s, x, 1.5, 3.85, 4.6, K.mist, id + " card");
      txt(s, id, { x: x + 0.3, y: 1.75, w: 1.2, h: 0.5, fontFace: HF, fontSize: 24, bold: true, color: K.night });
      s.addShape("roundRect", { x: x + 1.45, y: 1.72, w: 2.1, h: 0.75, fill: { color: col }, line: { color: col }, rectRadius: 0.15, objectName: id + " verdict" });
      txt(s, verdict, { x: x + 1.5, y: 1.72, w: 2.0, h: 0.75, fontSize: 13, bold: true, color: K.white, align: "center", valign: "middle" });
      txt(s, big, { x: x + 0.3, y: 2.75, w: 3.3, h: 0.8, fontFace: HF, fontSize: 34, bold: true, color: col });
      txt(s, metric, { x: x + 0.3, y: 3.6, w: 3.3, h: 0.8, fontSize: 15, bold: true });
      txt(s, detail, { x: x + 0.3, y: 4.5, w: 3.3, h: 1.45, fontSize: 14, color: K.muted });
    });
  }

  // ===== 9. Limits and full corpus =====
  {
    const s = T("Limits of the pilot and the size of the full experiment", "Experiment 1 pilot");
    const lim = [
      [I.flask, "Same author", "The templates and D3 were written by the same author, so the corpus may favour D3; F1 on real files is likely lower."],
      [I.check, "Label check pending", "A stratified 20% sample (30 files) still waits for a manual check against the manifest."],
      [I.file, "Small cells", "5–12 files per class and language: a recall of 0.70 has a 95% interval of about ±0.25."],
    ];
    lim.forEach(([img, h, b], i) => {
      const y = 1.6 + i * 1.6;
      badge(s, img, 0.6, y, 0.8, K.slate, h);
      txt(s, h, { x: 1.65, y, w: 4.9, h: 0.4, fontSize: 17, bold: true });
      txt(s, b, { x: 1.65, y: y + 0.42, w: 4.9, h: 1.0, fontSize: 14, color: K.muted });
    });
    s.addChart(pres.ChartType.bar, [{ name: "Power", labels: ["150 files", "300 files", "450 files"], values: [0.45, 0.85, 0.97] }], {
      x: 7.0, y: 1.45, w: 5.7, h: 4.1, barDir: "col", chartColors: [K.amber],
      showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.00", dataLabelFontSize: 14, dataLabelColor: K.ink, dataLabelFontFace: "+mn-lt",
      showTitle: true, title: "Power of D3 vs D2 on C4–C5 (simulation)", titleFontSize: 15, titleColor: K.night, titleFontFace: "+mn-lt",
      valAxisMinVal: 0, valAxisMaxVal: 1, valAxisMajorUnit: 0.25, valAxisLabelFormatCode: "0.00",
      catAxisLabelColor: K.muted, valAxisLabelColor: K.muted, catAxisLabelFontSize: 13, valAxisLabelFontSize: 11,
      catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt",
      valGridLine: { color: "E3E8E6", size: 0.5 }, catGridLine: { style: "none" }, showLegend: false, barGapWidthPct: 70,
      objectName: "power chart", altText: "Power 0.45 at 150 files, 0.85 at 300, 0.97 at 450",
    });
    txt(s, [
      { text: "Full corpus: 450 files (150 per language), ", options: { bold: true, color: K.night } },
      { text: "generated anew, because the pilot files have been inspected. Next detector: Presidio identifiers + D3 context + a rule for a value after a keyword in running text." },
    ], { x: 7.0, y: 5.7, w: 5.7, h: 1.1, fontSize: 14 });
  }

  // ===== 10. Experiment 2 =====
  pres.addSection({ title: "Experiments 2 and 3" });
  {
    const s = T("Experiment 2: is the competency profile valid?", "Experiments 2 and 3");
    const flow = [
      [I.users, "Panel A (≥ 10)", "AHP and BWM judgements, fuzzy rules; CR ≤ 0.10", K.amber],
      [I.balance, "Scoring variants", "S0 fixed weights · S1 AHP + BWM · S2 Mamdani fuzzy", K.pine],
      [I.file, "30–40 scan profiles", "single scan and repeated scans over four weeks", K.slate],
      [I.users, "Panel B (≥ 3 practitioners)", "blind 1–5 ratings; the median is the reference", K.rust],
    ];
    flow.forEach(([img, h, b, col], i) => {
      const x = 0.6 + i * 3.1;
      card(s, x, 1.55, 2.8, 2.6, K.mist, h + " card");
      badge(s, img, x + 0.25, 1.8, 0.75, col, h);
      txt(s, h, { x: x + 0.25, y: 2.7, w: 2.35, h: 0.45, fontSize: 15, bold: true });
      txt(s, b, { x: x + 0.25, y: 3.15, w: 2.35, h: 0.9, fontSize: 13, color: K.muted });
      if (i < 3) s.addShape("line", { x: x + 2.82, y: 2.85, w: 0.26, h: 0, line: { color: K.sage, width: 2, endArrowType: "triangle" }, objectName: "flow arrow " + (i + 1) });
    });
    const hyp = [
      ["H2a", "AHP or fuzzy scores agree better with panel B than fixed weights", "quadratic-weighted κ, paired bootstrap"],
      ["H2b", "Static + temporal features beat a single scan", "absolute error, Wilcoxon signed-rank"],
      ["H2c", "Self-assessment correlates only weakly with panel B (ρ < 0.3)", "Spearman ρ; a comparison, never ground truth"],
    ];
    hyp.forEach(([id, h, m], i) => {
      const y = 4.5 + i * 0.75;
      txt(s, id, { x: 0.6, y, w: 0.9, h: 0.6, fontFace: HF, fontSize: 18, bold: true, color: K.amber, valign: "middle" });
      txt(s, h, { x: 1.5, y, w: 6.7, h: 0.6, fontSize: 15, valign: "middle" });
      txt(s, m, { x: 8.4, y, w: 4.3, h: 0.6, fontSize: 13, color: K.muted, valign: "middle" });
    });
  }

  // ===== 11. Experiment 3 =====
  {
    const s = T("Experiment 3: what can an LLM infer from a scan?", "Experiments 2 and 3");
    txt(s, "30–60 synthetic personas with known attributes are scanned by the instrument; an attacker model guesses the attributes from each pipeline's prompt, and panel B rates the advice.",
      { x: 0.6, y: 1.45, w: 12.1, h: 0.75, fontSize: 16 });
    const pl = [
      ["P0", "Unprotected", "full scan report"],
      ["P1", "Minimized", "only what the instrument stores"],
      ["P2", "Locally anonymized", "identifying details removed on the device"],
      ["P3", "Split sessions", "the profile is spread over sessions"],
      ["P4", "Mixed-user", "several users in one session"],
    ];
    pl.forEach(([id, h, b], i) => {
      const x = 0.6 + i * 2.46;
      const fill = i === 0 ? K.rust : K.pine;
      card(s, x, 2.45, 2.25, 2.0, fill, id + " card");
      txt(s, id, { x: x + 0.2, y: 2.6, w: 1.85, h: 0.55, fontFace: HF, fontSize: 24, bold: true, color: K.white });
      txt(s, h, { x: x + 0.2, y: 3.15, w: 1.85, h: 0.4, fontSize: 15, bold: true, color: K.white });
      txt(s, b, { x: x + 0.2, y: 3.55, w: 1.85, h: 0.8, fontSize: 13, color: K.pale });
    });
    const hyp = [
      [I.robot, "H3a", "From unprotected prompts (P0) the attacker infers persona attributes better than the majority-class baseline", "top-1 / top-3 accuracy, exact binomial test"],
      [I.shield, "H3b", "P2 and P3 bring top-1 accuracy near the baseline while advice usefulness stays within 10% of P0", "Cochran's Q + McNemar (Holm); nDCG@5, Wilcoxon"],
    ];
    hyp.forEach(([img, id, h, m], i) => {
      const y = 4.8 + i * 0.95;
      badge(s, img, 0.6, y, 0.7, i === 0 ? K.rust : K.pine, id);
      txt(s, id, { x: 1.5, y, w: 0.8, h: 0.7, fontFace: HF, fontSize: 18, bold: true, color: K.night, valign: "middle" });
      txt(s, h, { x: 2.3, y, w: 6.3, h: 0.7, fontSize: 14, valign: "middle" });
      txt(s, m, { x: 8.8, y, w: 3.9, h: 0.7, fontSize: 13, color: K.muted, valign: "middle" });
    });
  }

  // ===== 12. Conclusions and next steps =====
  pres.addSection({ title: "Closing" });
  {
    const s = pres.addSlide({ masterName: "Closing dark", sectionTitle: "Closing" });
    s.addText("Where the work stands and what comes next", { placeholder: "title" });
    const done = [
      "HabbitSentry v3 is a validated research instrument: consent, self-assessment, anonymous export; 26 / 0 / 0 in 16 environments",
      "Experiment 1 pilot: context detector F1 0.87 vs 0.50 for keywords; H1a supported, H1b supported against keywords",
      "Experiments 2 and 3 designed, with hypotheses, tests and thresholds fixed before data collection",
    ];
    txt(s, "Done in semester 3", { x: 0.6, y: 1.5, w: 5.6, h: 0.45, fontFace: HF, fontSize: 20, bold: true, color: K.amber });
    done.forEach((t, i) => {
      const y = 2.15 + i * 1.4;
      badge(s, I.check, 0.6, y, 0.6, K.pine, "done " + (i + 1));
      txt(s, t, { x: 1.4, y: y - 0.05, w: 4.8, h: 1.2, fontSize: 15, color: K.white });
    });
    txt(s, "Semester 4 plan (provisional months)", { x: 6.9, y: 1.5, w: 5.8, h: 0.45, fontFace: HF, fontSize: 20, bold: true, color: K.amber });
    const plan = [
      ["Jan", "Expert questionnaire, rating forms, personas"],
      ["Jan–Feb", "Recruit panels A and B and volunteers"],
      ["Feb–Mar", "Full corpus (450 files); panel A; S1 and S2"],
      ["Mar", "Scripted trajectories; volunteers' repeated scans"],
      ["Mar–Apr", "Persona environments; pipelines P0–P4"],
      ["Apr", "Panel B rates profiles and advice in one session"],
      ["May", "Analysis and final thesis"],
    ];
    s.addShape("line", { x: 7.05, y: 2.2, w: 0, h: 4.55, line: { color: K.sage, width: 1.5 }, objectName: "timeline" });
    plan.forEach(([m, t], i) => {
      const y = 2.1 + i * 0.67;
      s.addShape("ellipse", { x: 6.95, y: y + 0.1, w: 0.2, h: 0.2, fill: { color: K.amber }, line: { color: K.amber }, objectName: "milestone " + (i + 1) });
      txt(s, m, { x: 7.35, y, w: 1.1, h: 0.4, fontSize: 14, bold: true, color: K.pale });
      txt(s, t, { x: 8.45, y, w: 4.3, h: 0.4, fontSize: 14, color: K.white });
    });
  }

  slides.forEach((sl, i) => { if (notes[i + 1]) sl.addNotes(notes[i + 1]); });
  await pres.writeFile({ fileName: OUT });
  if (process.env.APPLY_THEME) {
    const { applyTheme } = require(process.env.APPLY_THEME);
    await applyTheme(OUT, THEME);
  }
  console.log("wrote " + OUT);
}

main().catch((e) => { console.error(e); process.exit(1); });
