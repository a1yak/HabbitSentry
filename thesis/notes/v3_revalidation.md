# v3 re-validation (T06b1, 2026-12-16)

Produced by `python3 thesis/tools/revalidate_v3.py` on the agent's Linux container (Python 3.13),
HabbitSentry engine 3.0.1 (`v3/` at the commit of this run), test mode (`--home` seeded folders).
The seeded folders are rebuilt by `v3/validation/scenarios.py`; the originals of MRW2 were not kept.

| Run | Environments | TP / FP / FN | Precision | Recall |
|---|---|---|---|---|
| v3 with v2.0 whole-token matching (MIN_AFFIX_KEYWORD_LEN = 999) | 11 original | 17 / 0 / 1 | 1.00 | 0.94 |
| v3 | 11 original | 18 / 0 / 0 | 1.00 | 1.00 |
| v3 | 11 original + 5 regression | 26 / 0 / 0 | 1.00 | 1.00 |
| v3 | file-name cases (EN/LT/RU, incl. decoys) | 48 / 48 correct (47 / 48 with whole-token matching) | — | — |
| v3 posture environments on Windows 11 | 4 | not run (H02) | — | — |

Regression environments: files_localized, files_localized_inflected, pass_same_site_paths,
pass_never_save, pass_pm_extension. Note: `inputs/HabbitSentry_v3_changes.md` says
"11 original + 4 regression → 23/0/0"; the current code has 5 regression environments
(files_localized_inflected was added later), so the thesis reports the run above.
