# MRW3 restructuring outline (T02, GATE)

Status: proposal by the agent, 2026-12-15. **Waiting for Anton's acceptance (H01).** Nothing in the report
is rewritten until Anton sets T02 to DONE. Comment inline or under "Questions for Anton" at the end.

Sources: `thesis/inputs/MRW2_AntonAliaksandrau.docx` (structure and word counts measured in T01),
`supervisor_feedback.md`, `HabbitSentry_v3_changes.md`, `research_report_restructuring.md`, GOAL §3–§4.

Legend: **keep** = unchanged text; **edit** = sentence-level edits only (GOAL rule 3); **move** = text kept,
placed elsewhere (and renumbered); **new** = new text; **cut** = removed or condensed (only where named).

## 1. Target structure and page budget

Limit: about 35 pages before the bibliography (GOAL D1). MRW2 today: 3 pages of front matter + 20 pages of
content (Introduction 2, Chapter 1 9, Chapter 2 9) + 3 pages of bibliography = 26 pages (A4, TNR 12 pt, 1.5 lines,
about 330 words per full text page).

| Part | Pages (MRW2) | Budget (MRW3) | Main tasks |
|---|---|---|---|
| Front matter (title, table of contents, list of figures and tables) | 3 | 4 | T18 |
| Introduction | 2 | 2.5 | T03 |
| 1. Related work | 9 | 10.5 | T04a–d |
| 2. Research methodology | — | 6.5 | T05a–c |
| 3. Research instrument: HabbitSentry v3 | 9 | 7 | T06a–b |
| 4. Research results | — | 3 | T07, T14 |
| Conclusions (with future work) | — | 1.5 | T07 |
| **Total before bibliography** | **23** | **35** | |
| Bibliography | 3 | 5–6 | T15–T16 |

Where the pages come from: Chapter 1 grows by 4 pages of new sections but loses about 2.5 pages by condensing
1.11–1.12 (now 1,193 words of product-by-product description); Chapter 2 of MRW2 loses its 2.6 (moves to
Methodology) and most of 2.7 (moves to future work, about 1.3 pages).

## 2. Section map (every MRW2 section)

### Introduction (T03)
| MRW2 | MRW3 | Action |
|---|---|---|
| Relevance | Relevance | edit: add one sentence on why measurement validity and GenAI privacy matter |
| Problem statement | Problem statement | edit: rules on file names/keywords and fixed weights are unvalidated; snapshot vs. change over time; GenAI profiling risk (supervisor points) |
| Object of research | Object of research | edit: "automated, local assessment of personal cybersecurity competency, with HabbitSentry as the measuring instrument" |
| Aim of research | Aim of research | edit: evaluate whether local AI methods improve the validity and privacy of automated personal competency profiling (research report, "Recommended research design") |
| Objectives (5 items) | Objectives (5–6 items) | edit: objectives aligned to RQ1–RQ3 + instrument + pilot |
| — | Research questions | **new**: RQ1–RQ3 exactly as GOAL §3, one sentence each; hypotheses are in Chapter 2 |
| Novelty | Novelty | move after the RQs, edit |
| Practical value | Practical value | edit lightly |
| — | Structure of the thesis | **new**: one short paragraph |

### 1. Related work (T04a–d)
Chapter title: edit to "1. Related Work on Behavioural Cybersecurity Risk Assessment and Recommendations"
(fixes the odd "ON"/"And" capitals).

| MRW2 | MRW3 | Action |
|---|---|---|
| (1.1) Human Factors in Cybersecurity | 1.1 | keep; add the missing number "1.1" |
| 1.2 Traditional Security Awareness Training … | 1.2 | keep |
| 1.3 Automated Behavioural Analysis … | 1.3 | keep |
| 1.4 Rule-Based Versus Machine Learning Approaches | 1.4 | edit (T04d): present rules as the baseline to be tested, not the chosen end state |
| 1.5 Password Management Risk Detection | 1.5 | keep |
| 1.6 File Organization and Storage Risk Detection | 1.6 | keep; T04a builds on it |
| 1.7 Browser Security Configuration Assessment | 1.7 | keep |
| 1.8 Recommendation Systems in Cybersecurity Contexts | 1.8 | keep (fix double space in heading) |
| 1.9 Data Integration and Local Scanning Technologies | 1.9 | keep |
| 1.10 Explainability, User Trust, and Ethical Considerations | 1.10 | keep |
| 1.11 Review of Existing Automated Risk Assessment … | 1.11 | cut/condense to about 1 page: keep the method/evaluation comparison, drop product marketing detail |
| 1.12 Analysis of Existing Personalized Recommendation Systems in Practice | 1.12 | cut/condense to about 0.7 page (7 product bullet blocks → one comparison paragraph or a short table) |
| — | 1.13 Sensitive-data detection beyond keywords | **new** (T04a): secret scanners and their precision/recall trade-off (SecretBench, Basak et al.); PII NER (Presidio, GLiNER) and false positives; "contains a credential" vs. "talks about credentials" (supervisor's `serveriai.txt` and mano.vilniustech.lt examples); multilingual EN/LT/RU |
| — | 1.14 Validity of competency measurement | **new** (T04b): self-report vs. behaviour (Wash et al.; Sawaya et al.; Forget et al.); expert weighting (AHP, BWM, consistency ratio); fuzzy inference for security scoring; supervisor's DAMSS 2026 poster (only after Anton has read it, see Q3); expert-panel agreement (ICC, weighted κ) |
| — | 1.15 Static versus temporal behavioural data | **new** (T04c): snapshot vs. repeated measurement; Canali et al., Security Behavior Observatory; why the added value is an open question |
| — | 1.16 GenAI privacy and the quality of security advice | **new** (T04c): LLM attribute inference (Staab et al., SynthPAI); privacy-preserving pipelines (minimisation, local anonymisation, PAPILLON-style split); quality of security advice (Redmiles et al.; Chen et al.) |
| 1.13 Identified Research Gaps | 1.17 Research gaps | edit/rewrite (T04d): gaps mapped one-to-one to RQ1–RQ3; keep the two MRW2 gaps that still hold (individual users, local processing) |
| 1.14 Summary of Literature Review | 1.18 Summary | edit (T04d) |
| Fig. 1 (pipeline) | Fig. 1 | keep |

### 2. Research methodology (all new, T05a–c)
| MRW3 section | Content (2–3 bullets) | Task |
|---|---|---|
| 2.1 Research design | • instrument-based, three-experiment design; HabbitSentry as the measuring instrument, not the contribution • one figure of the design (replaces MRW2 Fig. 2, which shows the old "AI recommendation model" next stage) • what is done in semester 3 (pilot) vs. semester 4 | T05a |
| 2.2 Research questions and hypotheses | • Table: RQ → hypothesis → experiment → metric → test (H1a–c, H2a–c, H3a–b from the research report, reworded) • self-assessment named as comparison only | T05a |
| 2.3 Experiment 1: sensitive-data detection | • synthetic corpus, ≥150 files, EN/LT/RU, classes C1–C6 (proposal below), manifest of labels, 20% label check by Anton • detectors D0 file-name rules (v3), D1 content keywords, D2 off-the-shelf PII NER (Presidio/GLiNER, only if installable), D3 candidates + co-occurrence, D4 local LLM classifier (only if installable) • metrics: P/R/F1 overall, per class and per language; McNemar; bootstrap 95% CI | T05a |
| 2.4 Experiment 2: validity of the competency profile | • scoring variants: fixed weights (baseline), AHP/BWM weights (panel A, CR < 0.10), fuzzy inference • panel B blind-rates profiles; agreement by ICC and weighted κ; self-assessment as comparison • static vs. static + temporal features: repeated scans of volunteers plus scripted synthetic trajectories | T05b |
| 2.5 Experiment 3: GenAI privacy | • synthetic personas with known attributes → scan-like reports → recommendation LLM; attacker LLM infers attributes (top-1/top-3) • pipelines P0 raw, P1 minimised, P2 locally anonymised, P3 split sessions, P4 mixed-user sessions • utility: expert-rated actionability and nDCG@5 | T05b |
| 2.6 Statistical analysis | • McNemar, bootstrap CI, ICC/κ, Wilcoxon for paired comparisons, effect sizes • small-sample caveats: feasibility and effect sizes, not population claims | T05c |
| 2.7 Ethics and data protection | • consent, local-only processing, random participant ID, withdrawal • only synthetic data sent to any cloud LLM • ethics approval question (Q5) | T05c |
| 2.8 Threats to validity | • **move** MRW2 2.6 here (instrument threats), edit • add: synthetic-corpus bias, small expert panels, LLM non-determinism | T05c |
| 2.9 Schedule | • Table: experiment × month, semester 3 pilot and semester 4 full runs | T05c |

Proposed Experiment 1 classes (for H01 to accept or change):
- **C1** credentials with keywords ("password:", "slaptažodis", "пароль") — positive;
- **C2** credentials without keywords (host/login/secret lines like the supervisor's `serveriai.txt`, API keys, connection strings) — positive;
- **C3** personal identifiers (personal code, passport or ID number, IBAN, card number) — positive;
- **C4** documents *about* passwords or security, with no secret in them (hard negative);
- **C5** look-alike strings that are not secrets (hashes, UUIDs, order numbers, configs without secrets) — hard negative;
- **C6** ordinary documents (negative).

### 3. Research instrument: HabbitSentry v3 (from MRW2 Chapter 2, T06a–b)
Chapter title: "3. Research Instrument: HabbitSentry". All "Section 2.x" cross-references in the text are renumbered.

| MRW2 | MRW3 | Action |
|---|---|---|
| 2.1 Role of the prototype in the research design | 3.1 Role of the instrument | edit: the tool measures; the research is in Chapters 2 and 4; Fig. 2 moves/replaced (see 2.1) |
| 2.2 System architecture and data flow | 3.2 | edit: v3 participant workflow (consent, self-assessment before scan, data preview, random ID) and feature-vector export |
| 2.3 Feature extraction algorithms, 2.3.1–2.3.4, Table 1, Algorithms 1–n | 3.3, 3.3.1–3.3.4 | edit: update the algorithms to v3 (registry-based firewall, BitLocker without admin, effective screen-lock timeout, Linux without sudo, LT/RU keywords, prefix/suffix and camelCase matching, document-type restriction, credential-store fixes); sub-headings switch to `Heading3` |
| 2.4 Rule-based inference and scoring | 3.4 Rule-based scoring as the baseline | edit: weights 30/18/10/5 are the fixed-weight baseline of Experiment 2 |
| 2.5 Evaluation of the data-gathering tool (2.5.1–2.5.5, Tables 2–3) | 3.5 Instrument validation | keep MRW2 results; **new** v3 re-validation table (from v3 changes: 17/0/1 → 18/0/0 → 23/0/0); H02 (Windows re-run) adds a row when Anton has it, else `[TBD]` |
| — | 3.6 Data sources and privacy cost | **new** table: each of the 16 features × data source × privacy cost (metadata / file names / file content / credential store) × automation (direct / inferred / needs elevation) |
| — | 3.7 Instrument extensions for the experiments | **new**: content detectors (Exp 1), repeated scans and change features (Exp 2), report minimisation/anonymisation module (Exp 3) |
| 2.6 Threats to validity | → 2.8 | move |
| 2.7 Towards an AI-based recommendation model | → Conclusions, "Future work" | move and condense to one paragraph: LightGBM ranker postponed for lack of labelled profiles (GOAL §3) |
| 2.8 Summary | 3.8 Summary | edit |

### 4. Research results (T07 skeleton, T14 fill)
| Section | Content |
|---|---|
| 4.1 Experiment 1 pilot | corpus description table; P/R/F1 per detector, class and language; McNemar table; bootstrap CIs — **real numbers from `thesis/exp1/` CSVs only** |
| 4.2 Experiment 2 status | design-ready tables with `[TBD — planned for semester 4]`; what is waiting on experts (H03) |
| 4.3 Experiment 3 status | same, `[TBD — planned for semester 4]` |
| 4.4 Discussion of the pilot | what the pilot shows, limits, sample-size implications |

### Conclusions (T07)
- Conclusions numbered one per objective; pilot findings stated only from 4.1.
- Future work: full Experiments 2–3; LightGBM ranker (from MRW2 2.7); behaviour logging over time.

### Bibliography
- Keep all MRW2 entries that stay cited; add new entries for 1.13–1.16 and 2.x; APA 7, `ThesisReference` style;
  every entry verified in T15 (DOI/URL resolves).

## 3. Figures and tables (numbered in order of appearance)
- Fig. 1 pipeline (1.3) keep; Fig. 2 research design (2.1, new, replaces MRW2 Fig. 2); Fig. 3 architecture if
  any (3.2) as in MRW2.
- Table 1 hypotheses (2.2); Table 2 Exp 1 classes (2.3); Table 3 schedule (2.9); Tables 4–6 = MRW2 Tables 1–3
  (Chapter 3); Table 7 v3 re-validation; Table 8 data-source privacy; Tables 9+ results (Chapter 4).
- Front-matter "Table of Figures" becomes a correct list of figures and tables (MRW2 lists only "Figure 1.").

## 4. Formatting carried over (see `styles.md`)
Headings keep typed numbers (no auto-numbering). "Table N." captions above tables, "Fig. N." captions below
figures. APA 7. Impersonal wording: first-person sentences in MRW2 Chapter 2 ("I can …") become impersonal when
that section is edited anyway.

## 5. Questions for Anton (answer inline; they are also listed in STATE.md)
- **Q1.** Is the chapter order of GOAL D1 right (Methodology *before* the technical chapter), even though the
  instrument is described after the experiments that use it? The alternative is Instrument → Methodology. - Yes the order is fine.
- **Q2.** May 1.11–1.12 be condensed by about 2.5 pages (GOAL rule 3 says keep wording unless needed)? Without it
  the report reaches about 37–38 pages before the bibliography. - UP to you, difference in 1-3 pages is not critical in this case. The requirement is set not to have 2x times larger document
- **Q3.** The supervisor's DAMSS 2026 poster PDF could not be fetched by the earlier research. Please put it in
  `thesis/inputs/` (or a summary of its method). Section 1.14 cites it only for what can be verified. - PUT there. 
- **Q4.** Accept the classes C1–C6 and the detector names D0–D4 above? - YES.
- **Q5.** Does the experiment design need ethics approval at VILNIUS TECH? The Ethics section will state what
  is decided; until then it says `[TBD]`. - No it does not need an approval.
