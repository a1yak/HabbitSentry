# HabbitSentry

Local-only cybersecurity competency scanner and upskilling-plan builder — the implementation
behind Anton Aliaksandrau's MSc thesis (VILNIUS TECH), *"Automated Cybersecurity Competency
Portfolio and Upskilling Plan Building, Based on Personal Computer Security Scanning Results."*

The current application lives in **[`v3/`](v3/README.md)**: a Tkinter participant window
(consent → short self-assessment → scan → personal report → anonymous data export) built on a
local, privacy-preserving scan of four domains — OS & device posture, browser security, file
organization, and password management — with an explainable rule baseline.

```bash
python v3/main.py              # run the participant window
python v3/main.py --cli         # print the full report as JSON, no window
python v3/main.py --diagnose    # print raw probe values (for checking a new machine)
```

See `v3/README.md` for build/packaging instructions (PyInstaller, Windows + Linux CI) and
`v3/CHANGES_v3.md` for what changed relative to the earlier scanner and why.

## Thesis materials

- `docs/MRW2_Chapter2.md` — tool design, features, algorithms, and validation results.
- `MRW1AntonAliaskandrau.docx` — literature review.
- `CLAUDE.md` — working context and current project status.
