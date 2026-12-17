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
