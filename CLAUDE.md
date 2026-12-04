# HabbitSentry — context for Claude Code

My app is called **HabbitSentry, not PrivaCoach** (older code and docstrings still say PrivaCoach).

## What this is
Master's thesis (MSc Engineering of AI, VILNIUS TECH) by Anton Aliaksandrau:
"Automated Cybersecurity Competency Portfolio and Upskilling Plan Building, Based on Personal
Computer Security Scanning Results". A local-only, privacy-preserving scanner measures security
habits on a personal computer (4 domains: OS & Device Posture, Browser Security, File
Organization, Password Management) with an interpretable rule baseline; a learning-to-rank model
(LightGBM, LambdaRank) will recommend learning resources per finding and user level.

## Repository layout
- The repo now holds **only the current code (`v3/`)** — the root v2.0 package (`habbitsentry/`,
  `scanner.py`) that MRW2 was validated against has been deleted from the working tree and from
  git tracking (2026-12-04); it remains recoverable from git history if needed for comparison.
- `v3/` — **participant app** rebuilt (Dec 2026) from the MRW2 Chapter 2 algorithms: Tkinter
  window (consent -> 7-item self-assessment before the scan -> scan -> report -> preview and
  save an anonymous data file), PyInstaller packaging, feature-vector export.
  - `v3/habbitsentry/core.py` extraction + rules + scoring + export; `gui.py` window;
    `config.py` study settings (RESEARCHER_CONTACT is still a placeholder — must be set).
  - `v3/validation/` controlled scenarios (fake home folders) + runner -> `output/results.csv`.
  - `v3/tools/merge_exports.py` participant JSON files -> `dataset.csv`.
  - `v3/CHANGES_v3.md` every change vs v2.0 with the reason (material for thesis Chapter 3).
  - `v3/build_windows.bat`, `.github/workflows/build.yml` (Windows + Linux builds, runs tests).
- `docs/MRW2_Chapter2.md` (+ .docx) — the MRW2 paper chapter: tool design, 16 features,
  algorithms, validation (15 environments, TP 24 / FP 0 / FN 1, precision 1.00, recall 0.96 on
  Windows, 0.94 on Ubuntu), limitations, and the planned next stage.
- `MRW1AntonAliaskandrau.docx` — literature review; its aim still says "rule-based" only.

## Status (2026-12-04)
- v3 validation: 15 automated scenarios (11 original from MRW2 Table 2 + 4 v3 regression cases)
  -> TP 23 / FP 0 / FN 0. With the concatenated-filename fix disabled, v3 reproduces the MRW2
  Ubuntu result exactly (17/0/1), so the rebuild matches v2.0.
- The original seeded test folders from June were not found; scenarios were reconstructed.
  `~/VirtualBox VMs` may hold the old OS-posture test machines.
- NOT yet verified: the Windows probes in v3 (registry firewall check, non-admin BitLocker via
  Shell property, effective lock timeout). First step: `python v3/main.py --diagnose` on this
  Windows laptop and compare with Windows Settings.
- No participant data collected yet.

## Deadline and what MRW3 needs
MRW3 assessment ~mid-January 2027; the written paper is due 2 days before. The presentation must
cover: topic and relevance; aim and objectives; dataset collection and preparation; methods with
justification; experiments / implementation; intermediate results with analysis; challenges and
how they were handled; plan for the 4th semester.

## Plan
1. Dec 5-11: set contact e-mail, verify Windows probes (`--diagnose`), build the .exe, compile the
   learning-resource catalogue (~5-8 per competency gap from NCSC, CISA, ENISA, NIST, OWASP;
   tagged level, format, time).
2. Dec 12-18: send the .exe + `v3/PARTICIPANT_MESSAGE.md` to 10-15 people (personal machines
   only); 1-2 cybersecurity colleagues label relevance 0-3 for (competency gap x user level
   [beginner/intermediate/advanced] x resource), pre-filled by Anton so they only correct;
   rewrite the Introduction aim/objectives (scanner + ML ranker).
3. Dec 19-25: collect files, `merge_exports.py`, descriptive stats, weighted Cohen's kappa.
4. Jan 2-8: train LightGBM LambdaRank, leave-one-user-out CV, compare with the rule baseline on
   nDCG@3/5 and P@3, feature importance; write Chapter 3.
5. Jan 9-14: slides + speaker script, submit the paper.
If fewer than ~8 real participants: add clearly labelled synthetic profiles (perturbed real
vectors) and report real-only results separately.

## Model design decisions (already agreed)
- Training rows: (user context + finding + resource) with graded 0-3 expert relevance; grouped by
  (user, finding) so ranking happens within a group only.
- A topic filter runs before the ranker; the ranker only orders on-topic resources.
- User level is inferred from scan proxies (maturity score, password manager, controls in place);
  the self-assessment answers can check that proxy.
- LightGBM over neural nets (data size, explainability), SVMs (graded ranking) and linear models
  (feature interactions). Metrics: P/R/F1 for detection, nDCG@k and P@k for ranking.

## Rules for code changes
- Scanner code: Python standard library only (Tkinter for the window).
- Never read password values; never write user names, web origins or file names to any output —
  counts and flags only.
- Unknown checks stay unknown (tri-state) and are never scored as risks.
- Keep rule IDs, severities (30/18/10/5) and thresholds stable unless the change is documented in
  `v3/CHANGES_v3.md`; re-run `python v3/validation/run_validation.py` after any rule change.
- Anton works on Windows; prefer Windows-friendly commands.
