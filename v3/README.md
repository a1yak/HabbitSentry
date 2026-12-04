# HabbitSentry v3 — participant app

Local-only security-habit scanner with a participant window: consent → short questionnaire →
scan → personal report → anonymous data file. Standard library only (Tkinter for the window).

```
main.py                     entry point (window by default; --cli, --diagnose, --home)
habbitsentry/config.py      study settings — EDIT RESEARCHER_CONTACT before building
habbitsentry/core.py        feature extraction, rules, scoring, export
habbitsentry/gui.py         participant window
validation/                 controlled environments + runner (results.csv, per-domain P/R)
tools/merge_exports.py      participant JSON files -> dataset.csv for the ranker
build_windows.bat / build_linux.sh / .github/workflows/build.yml
CHANGES_v3.md               what changed since v2.0 and why (for Chapter 3)
```

## 1. Before sending anything to participants

1. Set `RESEARCHER_CONTACT` (your university e-mail) in `habbitsentry/config.py`.
2. On your Windows laptop: `python main.py --diagnose` and compare with Windows Settings:
   - `firewall_enabled` vs Windows Security → Firewall
   - `disk_encryption_enabled` vs Settings → Privacy & security → Device encryption / BitLocker
   - `screen_lock_timeout_seconds` and `diagnostics.lock_timeout_candidates` vs your
     screen-saver and sleep settings.
   The Windows probes were written for v3 but could not be executed in the build environment,
   so this check matters. Send the `--diagnose` output to Claude if anything looks wrong.
3. `python validation/run_validation.py` — all 15 automated scenarios should be MATCH.
4. Do one full run of the window app yourself and open the saved data file.

## 2. Build

- **Windows:** install Python 3.12 from python.org, then double-click `build_windows.bat`.
  Output: `dist\HabbitSentry.exe` (for participants) and `dist\HabbitSentry-diagnose.exe`.
- **No Windows build machine / want both OSs:** push this folder to a GitHub repo; the
  workflow builds Windows and Linux binaries and runs validation on both. Download them from
  the run's *Artifacts*.
- **Linux:** `./build_linux.sh` (needs `python3-tk`).

## 3. Distribution notes

- The .exe is unsigned, so Windows SmartScreen shows "Windows protected your PC" →
  *More info* → *Run anyway*. Say this in your message to participants.
- Some antivirus tools flag one-file PyInstaller apps, and this one reads the browser's
  password database (metadata only), which resembles what credential stealers do. If a
  participant's antivirus blocks it, offer the source version (`python main.py`) or send a
  zipped `--onedir` build instead of `--onefile`.
- Use personal machines only, not employer-managed devices.
- Admin rights are not needed. Without them, some checks may show as "could not check";
  those are recorded as unknown and never counted as risks.

## 4. After collection

Put the returned `HabbitSentry_P-XXXXXXXX.json` files in one folder and run
`python tools/merge_exports.py <folder> -o dataset.csv`. Files without consent are skipped;
repeated participant IDs keep the latest scan.

## 5. OS-posture scenarios (manual)

`os_fw_off`, `os_lock_off`, `os_lock_900`, `os_lock_901` change real system settings, so they
are not automated. Set the condition on a test machine, run `HabbitSentry-diagnose.exe --cli`,
and compare the findings with the expected IDs in the MRW2 Table 2.
Note: v3 reads the *effective* lock timeout (see CHANGES_v3.md), so for the 900/901 s cases
set the secure screen saver (Settings → Lock screen → Screen saver, "On resume, display logon
screen" ticked) and set sleep to a longer value or "Never".
