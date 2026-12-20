# Length plan (T18c, 2026-12-17)

GOAL D1: "at most about 35 pages before the bibliography; expand only with substance". Anton (Q2): 1–3 pages over
is acceptable, the hard limit is "not 2x larger". Measured on `thesis/build/MRW3_latest.pdf` after T18b
(LibreOffice render, A4, TNR 12 pt, 1.5 lines; page numbers = PDF page index):

| Part | PDF pages | Pages | Budget (outline.md) | Over | Words (incl. tables, pseudocode) |
|---|---|---|---|---|---|
| Front matter (title, TOC, lists of figures and tables) | 1–5 | 5 | 4 | +1 | — |
| Introduction | 6–8 | 3 | 2.5 | +0.5 | 1,123 |
| 1. Related work | 9–21 | 13 | 10.5 | +2.5 | 4,732 |
| 2. Research methodology | 22–32 | 11 | 6.5 | +4.5 | 4,146 |
| 3. Research instrument | 33–43 | 11 | 7 | +4 | 4,065 |
| 4. Research results | 44–48 | 5 | 3 | +2 | 1,927 |
| Conclusions and future work | 49–50 | 2 | 1.5 | +0.5 | 668 |
| **Total before the bibliography** | 1–50 | **50** | **35** | **+15** | 16,641 |

So the report is about 15 pages (43%) over the target and 12 pages over Anton's tolerance. Cutting that much
by rewording alone would remove substance, so the options below are ordered by how little content they lose.
**Nothing has been cut yet**: GOAL rule 3 (keep MRW2 wording) and the size of the change need Anton's choice (Q12).

## Options (estimated savings in PDF pages)
| # | Change | Saves | Content lost |
|---|---|---|---|
| A | Move the pseudocode of Algorithms 1–8 (Section 3.3) to an appendix after the Bibliography; 3.3 keeps the intro paragraphs and Table 4 and points to the appendix | ~4 | none (moved) |
| B | Move Table 5 (controlled environments) and the per-environment detail of 3.5.2–3.5.4 to the same appendix; 3.5 keeps the method, Table 6 summary, 3.5.5 and 3.5.6 | ~1.5 | none (moved) |
| C | Condense 1.11–1.12 (1,203 words of study-by-study and product-by-product text) to about 450 words plus one comparison table (system, data, evaluation, limitation) | ~2 | detail of individual products |
| D | Replace the all-[TBD] Tables 12 and 13 with one sentence each naming the planned measures (they repeat 2.4–2.5) | ~1 | none (planned values only) |
| E | Methodology: remove repetitions between 2.3 and 4.1 (detector definitions, corpus details), shorten 2.4–2.5 to the design facts that Table 1 does not already give | ~2 | some design detail |
| F | Introduction: shorten Novelty and Structure of the thesis | ~0.5 | little |
| G | Front matter: drop the List of Tables added in T18b (MRW2 had only a figure list) | ~1 | the list |

A + B + C + D + E + F gives about 11 pages, i.e. about 39 pages before the bibliography (front matter included), which
is within "about 35 + 1–3" only if the appendix does not count. If appendices are not allowed, only C–G remain
(about 6.5 pages, about 43–44 pages).

Recommendation: A, B, C, D and F now (no substance lost, about 9 pages); E afterwards if still needed.

## Applied in T18d (2026-12-19, after Anton's answer to Q12: appendix allowed, move and condense)
| Option | Done in | Result |
|---|---|---|
| A + B | T18d1 | Algorithms 1–8 and the environments table (now Table A1) moved to "Appendix A" after the Bibliography; Chapter 3 11 → 9 pp. |
| C | T18d2 | 1.11–1.12: 1,203 words → 392 words + new Table 1 (product comparison); Chapter 1 13 → 11 pp. |
| D | T18d3 | Tables 12–13 (all [TBD]) replaced by one sentence each in 4.2 and 4.3, keeping a [TBD] marker; tables renumbered (`tools/renumber_tables.py`). |
| F | T18d3 | Novelty and Structure of the thesis shortened (about 90 words less). |

Measured after T18d3 (LibreOffice render, 55 pp.): front matter 1–5, Introduction 6–8, Chapter 1 9–19, Chapter 2 20–30,
Chapter 3 31–39, Chapter 4 40–44 (p. 44 nearly empty), Conclusions 45–46, Bibliography 47–52, Appendix A 53–55.
**46 pp. before the Bibliography (was 50)**, still about 8 pp. over "35 + 1–3". The estimates of A and B were too high
(the pseudocode filled about 2.5 pp., not 4). Remaining options: E (Methodology repetitions, about 2 pp.; T18e),
removal of the schedule in 2.9 (T23, about 0.7 p.), G (List of Tables, about 1 p.).

## T23 and T18e (2026-12-19)
- T23 removed Section 2.9 and its schedule table (Anton's Q6 answer).
- T18e (option E, condensing only): 3.1 two paragraphs merged into one; 2.8 scoring paragraph shortened; 3.5.1 two
  paragraphs merged; 3.5.5 shortened; Chapter 4 intro shortened; 7 sentences that repeated other sections removed
  (2.1 fixed-in-advance, 2.4 recruitment, 2.5 "if time is short", 2.7 cloud-model repetition, 2.8 extraction vs
  validity, 4.4 keyword failure and Presidio repetitions); old Table 5 (v2.0 per-domain accuracy) moved to Appendix A
  as Table A2.
- Result: 52 pp.; front 1–5, Introduction 6–8, Chapter 1 9–19, Chapter 2 20–28, Chapter 3 29–37, Chapter 4 38–41,
  Conclusions 42–43, Bibliography 44–49, Appendix A 50–52. **43 pp. before the Bibliography** (was 50 before T18d).
  Still about 5 pp. over "35 + 1–3". Further cuts would have to condense the MRW2 text of 1.1–1.10 or the
  Methodology designs of 2.3–2.5, or drop the List of Tables (option G); see Q15.

## Update 2026-12-20 (T25, T26)
Anton's answer to Q15: only the Chapter 1 literature review may be condensed; 2.4–2.5 and the List of Tables stay.
T26 merged 1.1–1.10 (1,321 words, 10 sections) into 1.1–1.5 (946 words) and joined two Summary paragraphs; T25
removed old 3.7, 4.2–4.3 and Future Work (Q14). Measured on the LibreOffice render: 43 → 40 pp. before the
Bibliography (front matter 5, Introduction 3, Ch. 1 10, Ch. 2 9, Ch. 3 8, Ch. 4 4, Conclusions 1); 49 pp. in total.
