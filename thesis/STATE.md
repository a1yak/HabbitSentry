# STATE — MRW3 progress ledger (the agent keeps this updated)

Last updated: 2026-12-16 12:32 UTC by agent (scheduled run)
Current phase: BUILD   <!-- BUILD until 3 days before the paper deadline, then POLISH, then DONE -->

## Task board
- **Status values:**
  - TODO;
  - DOING;
  - DONE;
  - BLOCKED;
  - REVIEW: the agent has finished the task and it waits for Anton's acceptance.
- **Size rule:** one task fits in about 30–45 minutes of agent work and leaves a usable result on its own.
- **GATE:** later tasks may not start until Anton marks the gate task DONE.

| ID | Task | Deliverable | Status | Owner | Depends on | Output / notes |
|---|---|---|---|---|---|---|
| H00 | Put MRW2 .docx, MRW1 .docx, supervisor feedback, research report and v3 changes into `thesis/inputs/` | — | DONE | Anton | — | Added 2026-12-15 at Anton's request: MRW2 .docx (as MRW2_AntonAliaksandrau.docx), supervisor_feedback.md, HabbitSentry_v3_changes.md, research_report_restructuring.md. MRW1 .docx not provided. |
| T01 | Create the working copy from MRW2. Check that it can be unpacked, edited, re-zipped and rendered without changes. Record the style sheet (style names of headings, body text, captions, lists, tables) in `thesis/notes/styles.md` | D1 | DONE | agent | H00 | 2026-12-15: `thesis/MRW3_AntonAliaksandrau.docx` (MRW2 + safe run merge only; render pixel-identical, 26 pp.), `thesis/notes/styles.md` (style sheet, editing method, 7 known MRW2 inconsistencies), `thesis/tools/docx_safe_merge_runs.py`, `thesis/build/MRW3_latest.pdf`. DONE because it is a mechanical, verified copy with no content change. |
| T02 | **GATE.** Restructuring outline `thesis/notes/outline.md`: map every MRW2 section to the new structure (keep / edit / move / new), list the new sections with 2–3 bullet contents each, and set a page budget per chapter | D1 | DONE | agent | T01 | 2026-12-15: `thesis/notes/outline.md` (section map keep/edit/move/new for every MRW2 section, new sections with contents, page budget 35 pp., Exp 1 classes C1–C6 proposal, questions Q1–Q5). Gate: waits for Anton (H01). |
| T03 | Introduction: new problem statement, object, aim, objectives, RQs, novelty, practical value, thesis structure | D1 | REVIEW | agent | T02 DONE | 2026-12-16: Introduction in the working copy (PDF pp. 4–6): Relevance +1 sentence; Problem statement keeps MRW2 text and adds the three untested assumptions (keyword detection, fixed weights/single scan/no expert reference, GenAI inference); new Object and Aim; Objectives 1–6 (obj. 1 kept, 2–6 aligned to instrument, RQ1–RQ3, pilot); new "Research questions" RQ1–RQ3 (bullets, numId 9); Novelty moved after the RQs and edited; Practical value last sentence replaced; new "Structure of the thesis". No new citations. Intro is about 2.9 pp. (budget 2.5). |
| T04a | Related work: new section on sensitive-data detection beyond keywords | D1 | REVIEW | agent | T02 DONE | 2026-12-16: new 1.13 "Sensitive-Data Detection Beyond Keywords" (PDF pp. 15–16, 4 paragraphs, about 0.9 p.): secret scanners and their precision/recall trade-off (Meli et al., 2019; Basak et al., 2023), co-occurrence context (AssetHarvester, Basak et al., 2025), PII/NER tools (Presidio; GLiNER), contains-vs-about and multilingual encoders (XLM-R), gap → Exp 1. Old 1.13/1.14 renumbered to 1.17/1.18 (T04d renames them). 6 new bibliography entries; metadata checked on arXiv/ACL Anthology/NDSS/author pages, but the ICSE 2025 DOI of AssetHarvester was not found (arXiv link used, T15). |
| T04b | Related work: new section on validity of competency measurement (self-report, AHP/BWM, fuzzy, supervisor's DAMSS poster) | D1 | REVIEW | agent | T02 DONE | 2026-12-16: new 1.14 "Validity of Competency Measurement" (PDF pp. 17–18, 4 paragraphs, about 1.2 pp.): self-report vs behaviour (SeBIS; Wash et al., 2017; Sawaya et al., 2017); AHP/BWM and consistency ratio (Saaty, 2008; Rezaei, 2015); DAMSS poster (Litvinaitis & Ramanauskaitė, 2026) summarised only from `inputs/DAMSS poster.pdf`; Mamdani fuzzy inference; ICC/weighted kappa (Koo & Li, 2016; Cohen, 1968) → Exp 2. 9 new bibliography entries, metadata checked on Crossref/publisher pages. Not checked: the wording of the Wash et al. (2017) finding (abstract not reachable; from the research report) — T15. |
| T04c | Related work: new sections on static vs temporal data and on GenAI privacy and advice quality | D1 | REVIEW | agent | T02 DONE | 2026-12-16: new 1.15 "Static Versus Temporal Behavioural Data" (Canali et al., 2014; Forget et al., 2016 → Exp 2) and 1.16 "GenAI Privacy and the Quality of Security Advice" (Staab et al., 2024; Yukhymenko et al., 2024; Siyan et al., 2025 [PAPILLON]; Redmiles et al., 2020; Chen et al., 2023 → Exp 3), PDF pp. 18–19, about 1.6 pp. 7 new bibliography entries; numbers checked against the abstracts on publisher/author pages. Canali et al. (2014) has no page numbers yet (ACM page not reachable) — T15. |
| T04d | Related work: rewrite research gaps and summary; small edits so rules are presented as the baseline | D1 | REVIEW | agent | T04a–c | 2026-12-16: 1.4 +1 sentence (rules = interpretable baseline tested in Exp 1–2), PDF p. 9; "1.17 Research Gaps" (renamed): 2 MRW2 gaps kept (individual users, centralized collection), 3 dropped (integrated assessment, explainable rules, detection–recommendation link) and 4 new gaps mapped to RQ1–RQ3 and 1.13–1.16; closing sentence rewritten; "1.18 Summary" (renamed): one sentence edited, last sentence replaced by a new paragraph summarising 1.13–1.16. PDF pp. 19–20. No new references. Chapter 1 title and the missing "1.1" number are left for T18. |
| T05a | Methodology: research design, RQs and hypotheses table, Experiment 1 design | D1 | REVIEW | agent | T03 | 2026-12-16: new "2. Research Methodology" (PDF pp. 21–25, about 4.3 pp. incl. figure and tables): 2.1 Research Design (instrument-based design, independent reference per experiment, semester 3 pilot vs semester 4) with new Fig. 2 (drawn by `thesis/tools/fig2_research_design.py`); 2.2 Research Questions and Hypotheses with Table 1 (H1a–c, H2a–c, H3a–b → experiment, metric, test; thresholds fixed in advance); 2.3 Experiment 1: corpus of 150 files (50 per language), Table 2 classes C1–C6 with counts per language (8/10/7/8/5/12), fictitious secrets with valid check digits, shared file-name pool, manifest, 20% (30 files) manual label check; detectors D0–D4 (D2/D4 only if installable), separate development set (other seed) for D3 thresholds and D4 prompt; metrics P/R/F1 overall, per language, per class; McNemar; bootstrap CIs; time per file. Old Chapter 2 renumbered mechanically to Chapter 3 (headings 3.x/3.x.y, its own "Section 2.x" refs, Tables 1–3 → 3–5, Fig. 2 → Fig. 3); titles unchanged (T06a). No new references (cites only existing entries). **T08–T13 must follow 2.3** (class counts, dev/test split, D0/D1 with unchanged v3 keyword lists). |
| T05b | Methodology: Experiments 2 and 3 design | D1 | REVIEW | agent | T05a | 2026-12-16: new 2.4 "Experiment 2: Validity of the Competency Profile" (PDF pp. 25–27): panel A (≥10, weights and fuzzy rules) vs panel B (≥3 practitioners, blind 1–5 ratings of 30–40 profiles, median = reference, panel ICC as ceiling); variants S0 fixed 30/18/10/5, S1 AHP domains + BWM within domains (CR ≤ 0.10, geometric mean), S2 Mamdani; bands fixed in advance; quadratic-weighted κ + paired bootstrap (H2a); scripted trajectories + 5–10 volunteers over 4 weeks, temporal features, Wilcoxon (H2b); self-assessment vs panel B, Spearman (H2c). New 2.5 "Experiment 3: GenAI Privacy" (pp. 27–28): 30–60 synthetic personas scanned by the instrument; pipelines P0 unprotected, P1 minimized (= what the instrument stores), P2 locally anonymized, P3 split sessions, P4 mixed-user; attacker top-1/top-3 vs majority baseline (H3a); panel B ratings on Redmiles et al. scales, incorrect-advice flag, nDCG@5 (H3b); models fixed and reported, 3 repeats with majority answer; fallback P0–P2. No new references; the Koo & Li (2016) rule of thumb (≥30 samples, ≥3 raters) was checked on PMC. Bullets use numId 9; no new tables, so table numbers are unchanged. |
| T05c | Methodology: statistics, ethics, threats to validity, schedule | D1 | DOING | agent | T05b | 2026-12-16 12:32 UTC started |
| T06a | Technical part: rework MRW2 Chapter 2 into the "research instrument" chapter and update the algorithms to v3 | D1 | TODO | agent | T02 DONE | |
| T06b | Technical part: v3 re-validation table, data-source privacy table, list of instrument extensions; LightGBM section moved to future work | D1 | TODO | agent | T06a | |
| T07 | Research results chapter skeleton with placeholder tables; Conclusions draft | D1 | TODO | agent | T05c | |
| T08 | Exp 1 corpus generator (templates, EN/LT/RU, C1–C6) and manifest | D2 | TODO | agent | T05a | |
| T09 | Generate pilot corpus (150 files) and list a 20% sample for Anton to check | D2 | TODO | agent | T08 | |
| T10 | Detectors D0 and D1 | D2 | TODO | agent | T09 | |
| T11 | Detector D3 | D2 | TODO | agent | T09 | |
| T12 | Try installing Presidio, GLiNER and a local LLM; record what works; implement the ones that do | D2 | TODO | agent | T09 | |
| T13 | Evaluation script: metrics, McNemar, bootstrap; output CSV tables | D2 | TODO | agent | T10, T11 | |
| T14 | Fill the Experiment 1 results section and tables from the CSVs | D1 | TODO | agent | T07, T13 | |
| T15 | Reference verification pass (every new entry resolves, metadata correct) | D1 | TODO | agent | T04d, T05c | |
| T16 | Citation and bibliography consistency check | D1 | TODO | agent | T15 | |
| T17 | Review every remaining [TBD]: fill it or mark it "planned for semester 4" | D1 | TODO | agent | T14 | |
| T18 | Style, formatting and length pass against GOAL §4 D1 | D1 | TODO | agent | T17 | |
| T19 | Presentation slides | D3 | TODO | agent | T14 | |
| T20 | Speech script | D3 | TODO | agent | T19 | |
| T21 | 15 defence questions with answers | D4 | TODO | agent | T18 | |
| H01 | Accept the T02 outline (or comment on it) | D1 | TODO | Anton | T02 | |
| H02 | Re-run the 4 posture environments with v3 and add the results | D1 | TODO | Anton | — | |
| H03 | Recruit experts; decide on the supervisor email | — | TODO | Anton | — | |
| H04 | Check the 20% label sample of the pilot corpus | D2 | TODO | Anton | T09 | |
| H05 | Put the supervisor's DAMSS 2026 poster PDF (ID IV-08) into `thesis/inputs/`, or a short summary of its method | D1 | TODO | Anton | — | Added by agent 2026-12-15: needed for T04b; the poster could not be fetched automatically. |

## Blockers and questions for Anton
<!-- The agent adds items here and never deletes them. Anton answers inline and marks them RESOLVED. -->
- 2026-12-15 (T02) [T02 set to DONE by Anton] **Gate H01:** please review `thesis/notes/outline.md` and set T02 to DONE (or comment). Every chapter task (T03–T07) and therefore the Exp 1 work (T08+) waits on it.
- 2026-12-15 (T02) [Answered by Anton in outline.md: yes] Q1: keep GOAL's order Methodology (Ch. 2) before the instrument chapter (Ch. 3), or put the instrument first?
- 2026-12-15 (T02) [Answered by Anton in outline.md: agent's call; 1–3 pages over is fine] Q2: may MRW2 sections 1.11–1.12 be condensed by about 2.5 pages? Otherwise the report is about 37–38 pages before the bibliography.
- 2026-12-15 (T02) [Answered: poster added to inputs/] Q3 / H05: the DAMSS 2026 poster PDF is needed for section 1.14; it cannot be fetched automatically.
- 2026-12-15 (T02) [Answered by Anton in outline.md: yes] Q4: accept Exp 1 classes C1–C6 and detector names D0–D4 as proposed in outline.md?
- 2026-12-15 (T02) [Answered by Anton in outline.md: no approval needed] Q5: is ethics approval needed? Until decided, the Ethics section will carry a [TBD].
- 2026-12-16 (T03/T04) Note for T18: the LibreOffice render now has blank pages before Chapter 1 and before Chapter 2 (PDF pp. 7 and 19), because the chapter breaks are an empty paragraph plus a manual page break; when the previous page is full they spill. Fix in T18 (e.g. page-break-before on the chapter heading) and check in Word.
- 2026-12-16 (T05a) Note for T05c/T06a/T18: the new Table 1–2 shift the instrument tables to Tables 3–5; the schedule table of 2.9 (T05c) will shift them again, so renumber after T05c. Fig. 3 (old "Research pipeline") still shows the old "AI recommendation model" next stage; T06a should drop or replace it (outline: new Fig. 2 replaces it). The front-matter list of figures is typed text and is fixed in T18.
- 2026-12-16 (T05a) Note: Chapter 2 is about 4.3 pp. after 2.1–2.3, after T05b it is about 7.2 pp. (PDF pp. 21–28), so with T05c the whole Methodology will likely reach about 9 pp. against the 6.5 budget (about 2.5 pp. over; Anton allowed 1–3 pages). T05c should stay short (about 1.5 pp.); T18 checks the total and may trim Chapter 2 or condense 1.11–1.12 (Q2).
- 2026-12-15 (T01) Note: the Word table of contents is a field that the PDF renderer does not refresh; after headings change it must be updated in Word (planned in T18).

## Decisions log
<!-- Short, dated. Anything decided that a later run must respect. -->
- 2026-12-15 Anton set gate T02 to DONE and answered Q1–Q5 inline in `notes/outline.md`: Q1 keep the order Methodology (Ch. 2) before Instrument (Ch. 3); Q2 condensing 1.11–1.12 is the agent's call, 1–3 pages over budget is not critical (the limit is "not 2x larger"); Q3 DAMSS poster added as `inputs/DAMSS poster.pdf`; Q4 classes C1–C6 and detectors D0–D4 accepted; Q5 no ethics approval is needed.
- 2026-12-15 Anton: commit straight to main from now on, no branches or pull requests (GOAL §5 rule 6 updated).
- 2026-12-15 Anton reversed the line above: keep GOAL §5 rule 6 as written. Every change goes on a branch from latest main with a pull request; Anton merges. Never push to main.
- 2026-12-15 Anton chose to keep the thesis files in the public HabbitSentry repo.
- 2026-12-15 Start from the MRW2 report. Edit a working copy of the original .docx so the university formatting is preserved.
- 2026-12-14 The LightGBM ranker moves to future work (too few labelled profiles). Self-assessment is a comparison condition only.

## Run log (keep the last 10; older runs are compressed into one line)
| Run (UTC) | Tasks touched | Result | Next suggested task |
|---|---|---|---|
| — | — | — | H00, then T01 |
| 2026-12-15 18:31 | T01 → DONE | Working copy + style sheet; skill merge_runs.py alters TOC rendering, so a safe merger is used (see styles.md). PR #3. | T02 |
| 2026-12-15 18:31 (same run) | T02 → REVIEW | Outline with section map, page budget (35 pp.) and Q1–Q5; added H05 (poster PDF). | Waiting for gate H01 (T02 DONE); no agent task is available until then |
| 2026-12-16 00:31 | T03 → REVIEW | Anton's gate T02 DONE and answers Q1–Q5 recorded; Introduction rewritten (28 pp. now). PR #4. | T04a |
| 2026-12-16 00:31 (same run) | T04a → REVIEW | Section 1.13 with 6 verified references; report now 30 pp. (TOC not refreshed until T18). | T04b |
| 2026-12-16 00:31 (same run) | T04b → REVIEW | Section 1.14 with the DAMSS poster and 9 references; 33 pp. incl. 2 blank render pages (noted for T18). | T04c |
| 2026-12-16 00:31 (same run) | T04c → REVIEW | Sections 1.15–1.16 with 7 references; Chapter 1 new sections complete; 35 pp. in total (front matter + bibliography included). | T04d (depends on T04a–c, all REVIEW) |
| 2026-12-16 00:31 (same run) | T04d → REVIEW | Gaps and summary rewritten; Chapter 1 complete for review (35 pp. total; render has no blank pages at the moment). | T05a (its dependency T03 is in REVIEW, not a gate), otherwise T06a |
| 2026-12-16 06:31 | T05a → REVIEW | Methodology 2.1–2.3 with Fig. 2 and Tables 1–2; old Chapter 2 renumbered to 3; report 40 pp. in total (1 blank render page, p. 7, known). PR #4. | T05b, or T06a in parallel |
| 2026-12-16 06:31 (same run) | T05b → REVIEW | Methodology 2.4–2.5 (Experiments 2 and 3); report 43 pp. in total. PR #4. | T05c (statistics, ethics, threats, schedule), or T06a |
