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
| v3 | 4 device posture (Windows 11, run by Anton, see below) | 7 / 0 / 0 | 1.00 | 1.00 |

Regression environments: files_localized, files_localized_inflected, pass_same_site_paths,
pass_never_save, pass_pm_extension. Note: `inputs/HabbitSentry_v3_changes.md` says
"11 original + 4 regression → 23/0/0"; the current code has 5 regression environments
(files_localized_inflected was added later), so the thesis reports the run above.

## Windows posture run (H02, T17b1, 2026-12-29)

Run by Anton in a Windows 11 virtual machine with `v3/` from `main` (engine 3.0.1), Python 3.13.1, PowerShell as
administrator, `python v3\main.py --cli --home <empty folder>`. The full reports are in `h02_windows_run/`;
`python3 thesis/tools/check_posture_run.py` compares them with Table A1.

| Environment | Setting | Posture findings | Expected (Table A1) | TP / FP / FN |
|---|---|---|---|---|
| os_fw_off | firewall off in all profiles, inactivity limit 900 s | firewall, disk encryption | 2 | 2 / 0 / 0 |
| os_lock_off | firewall on, inactivity limit 0, sleep off | disk encryption, screen lock | 2 | 2 / 0 / 0 |
| os_lock_900 | firewall on, inactivity limit 900 s | disk encryption | 1 | 1 / 0 / 0 |
| os_lock_901 | firewall on, inactivity limit 901 s | disk encryption, screen lock | 2 | 2 / 0 / 0 |

- No check was uncollected; all four scans ran with administrator rights.
- `WARN_NO_PASSWORD_MANAGER` also appears in all four. It belongs to the password domain, which these environments
  do not configure, so it is not counted (`run_validation.py` also counts only the domain of each scenario).
- The BitLocker Shell property was 8 in all four, which the tool treats as not protected ("waiting for activation"
  in the comment in `core.py`). Active BitLocker protection was not exercised.
