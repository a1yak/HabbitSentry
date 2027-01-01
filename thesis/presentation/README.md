# MRW3 defence slides (tasks T19, T19b, T27; GOAL D4)

- `MRW3_defence_slides.pptx`: 12 slides in the approved VILNIUS TECH (VGTU) style, native charts, speaker notes.
- `build_slides_vgtu.py`: builds the deck (python-pptx) on the masters and layouts of the MRW2 deck
  `template/MRW2_AntonAliaksandrau.pptx`: title slide on layout "1_Titulinis", content slides on "1_Tekstas"
  (logo, title position, date field), white cards, colours and the footer line as on the MRW2 slides.
  Replaces the earlier `build_slides.js` (pptxgenjs, own style), removed in T19b.
- `speech_script.md`: the speech script, one section per slide (also the speaker notes).
- PDF render for review: `thesis/build/MRW3_slides_latest.pdf` (LibreOffice render; PowerPoint may differ slightly).

Since T19b the slides and the script use plain names instead of the report's codes, and give no semester dates:

| Report code | On the slides |
|---|---|
| D0, D1, D2, D3, D4 | file-name rules, keyword search, PII (personal-data) detector, context detector, local language model |
| C1–C6 | password after a keyword, password without any keyword, personal identifiers, documents about passwords, look-alike strings, ordinary documents |
| H1a, H1b, H1c | passwords without keywords are found; fewer false alarms on tricky files; a local language model does even better |
| S0, S1, S2 | fixed weights, expert weights (AHP, best-worst), fuzzy rules |
| Panel A, panel B | weighting panel, rating panel |
| P0–P4 | full report, minimised, anonymised on the device, split sessions, mixed users |
| RQ1–RQ3 | Question 1 · Detection, Question 2 · Profile validity, Question 3 · GenAI privacy |

| # | Slide | Source in the report |
|---|---|---|
| 1 | Title | title page |
| 2 | The tool worked, but the research was missing | Introduction (problem statement), supervisor feedback |
| 3 | Aim and research questions | Introduction (aim, research questions) |
| 4 | One instrument, three experiments | 2.1, Fig. 2 |
| 5 | HabbitSentry v3 as the measuring instrument | 3.2, 3.5.6, Table 5 |
| 6 | Experiment 1: a labelled corpus in three languages | 2.3, Table 3 |
| 7 | Pilot result: reading the context beats keywords | 4.1, Table 7 |
| 8 | What the pilot says about the hypotheses | 4.1, Tables 8–9 |
| 9 | Limits of the pilot and the full corpus size | 4.2, `exp1/outputs/pilot/results/power.md` |
| 10 | Experiment 2: is the competency profile valid? | 2.4, Table 2 |
| 11 | Experiment 3: what can a model infer from a scan? | 2.5, Table 2 |
| 12 | Conclusions | Conclusions 1–6, 4.2 |

Section and table numbers are those of the report after T25/T26 (2026-12-20). Since T27 the deck and the script
contain no pending items, plans or next steps, like the report (Q14): slide 5 gives the re-validation
result (16 environments on Linux, the 4 device-posture ones on Windows 11; 26 + 7 = 33 findings, Table 5), slide 9 describes the script check of the labels (4.1) and gives 450 files as the size a conclusive test needs,
and slide 12 gives the six conclusions instead of a "Next steps" list.

## Rebuild

```bash
python3 thesis/presentation/build_slides_vgtu.py   # needs python-pptx and lxml
```

## Things to update before the defence
- Slides 6 and 8: the PII detector is Presidio only and the local language model was not run (T12b blocked); update
  if the model downloads are unblocked and the report changes.
- Slide 9: if the manual label check (H04) is added to the report (T17b2), add the result here too.
- Slide 1: the date says "January 2027"; set the defence date.
