# HabbitSentry

Local-only cybersecurity competency scanner and upskilling-plan builder — the implementation
behind Anton Aliaksandrau's MSc thesis (VILNIUS TECH), *"Automated Cybersecurity Competency
Portfolio and Upskilling Plan Building, Based on Personal Computer Security Scanning Results."*

The current application lives in **[`v3/`](v3/README.md)**: a Tkinter participant window
(consent → short self-assessment → scan → personal report → anonymous data export) built on a
local, privacy-preserving scan of four domains — OS & device posture, browser security, file
organization, and password management — with an explainable rule baseline.

After the scan, fuzzy logic calculates a level (Beginner, Intermediate or Expert) per domain, and the
upskilling plan ranks learning materials from `thesis/learning_catalogue/catalogue.csv` and explains each
choice. Method: `thesis/notes/level_and_plan_method.md`. To see the plan for a data file saved earlier:
`python v3/tools/show_plan.py <file.json>`.

If the user agrees to it separately, the scan also looks inside text and office files for login details and
personal numbers: a quick check with the model trained in Experiment 1, or a thorough check that also uses the
ready-made model GLiNER, which the app downloads once (411 MB). The user confirms each file found; only counts are saved. Method and measurements: `thesis/notes/content_check_method.md`.

```bash
python v3/main.py              # run the participant window
python v3/main.py --cli         # print the full report as JSON, no window
python v3/main.py --cli --check-contents   # the same with the optional content check
python v3/main.py --cli --check-contents thorough   # with the large model; needs v3/requirements-build.txt
python v3/main.py --diagnose    # print raw probe values (for checking a new machine)
```

See `v3/README.md` for build/packaging instructions (PyInstaller, Windows + Linux CI) and
`v3/CHANGES_v3.md` for what changed relative to the earlier scanner and why.

## Thesis materials

- `docs/MRW2_Chapter2.md` — tool design, features, algorithms, and validation results.
- `MRW1AntonAliaskandrau.docx` — literature review.
- `CLAUDE.md` — working context and current project status.
