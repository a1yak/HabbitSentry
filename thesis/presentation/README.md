# MRW3 defence slides (task T19, GOAL D4)

- `MRW3_defence_slides.pptx`: 12 slides, 16:9, fonts Cambria (titles) and Calibri (text), native charts.
- `speech_script.md`: the speech script, one section per slide (also the speaker notes).
- `build_slides.js`: builds the deck; all numbers are taken from the working copy of the report
  (`thesis/MRW3_AntonAliaksandrau.docx`) and `thesis/exp1/outputs/pilot/results/`.
- PDF render for review: `thesis/build/MRW3_slides_latest.pdf` (LibreOffice render; PowerPoint may differ slightly).

| # | Slide | Source in the report |
|---|---|---|
| 1 | Title | title page |
| 2 | The tool worked, but the research was missing | Introduction (problem statement), supervisor feedback |
| 3 | Aim and research questions | Introduction (aim, RQ1–RQ3) |
| 4 | One instrument, three experiments, independent references | 2.1, Fig. 2 |
| 5 | HabbitSentry v3 as the measuring instrument | 3.2, 3.5.6, Table 7 |
| 6 | Experiment 1: corpus and detectors | 2.3, Table 2 |
| 7 | Pilot result: F1 per detector | 4.1, Table 9 |
| 8 | H1a–H1c in the pilot | 4.1, Tables 10–11 |
| 9 | Limits of the pilot and full-corpus size | 4.4, `exp1/outputs/pilot/results/power.md` |
| 10 | Experiment 2 design | 2.4, Table 1 |
| 11 | Experiment 3 design | 2.5, Table 1 |
| 12 | Where the work stands and what comes next | Conclusions, 2.9 / Table 3 |

Speaker notes: `speech_script.md` (task T20, about 1 minute per slide, ~1,400 words, ~11 minutes) is copied into the notes of each slide when the deck is built; edit the script, then rebuild.

## Rebuild

```bash
mkdir -p /tmp/slidebuild && cd /tmp/slidebuild && npm init -y && npm install pptxgenjs react-icons react react-dom sharp
NODE_PATH=/tmp/slidebuild/node_modules node thesis/presentation/build_slides.js
```

Optional: set `APPLY_THEME=<path to apply_theme.js of the pptx skill>` to also write the theme colours
into the file (the slides use explicit colours, so they look the same without it).

## Things to update before the defence
- Slide 5 and 12: the Windows posture re-run (H02) is shown as pending.
- Slides 8, 9, 12: the label check (H04) is shown as pending; if it finds template errors, the pilot numbers change.
- Slides 6 and 8: D2 is Presidio only and D4 is not run (T12b blocked); update if T12b is unblocked.
- Slide 12: the semester 4 months are provisional (Q6).
