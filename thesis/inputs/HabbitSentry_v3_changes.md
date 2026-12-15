# HabbitSentry v3 — changes since v2.0 (MRW2)
 
v3 was rebuilt from the algorithms in MRW2 Chapter 2 so that the tool can be run by
participants on their own machines. Rule IDs, severities, weights (30/18/10/5) and thresholds
are unchanged, so MRW2 results remain comparable.
 
## Re-validation
 
| Run | Scenarios | TP / FP / FN | Precision | Recall |
|---|---|---|---|---|
| v3 with the v2.0 whole-token matching (fix disabled) | 11 original | 17 / 0 / 1 | 1.00 | 0.94 |
| v3 | 11 original | 18 / 0 / 0 | 1.00 | 1.00 |
| v3 | 11 original + 4 regression | 23 / 0 / 0 | 1.00 | 1.00 |
 
The first row reproduces the MRW2 Ubuntu result exactly, which indicates the rebuild is
faithful. Scenario contents were reconstructed from MRW2 Table 2 because the original seeded
folders were not available; the concatenated file name in `files_recall` is `passportscan.pdf`.
 
## Changes and why
 
1. **Concatenated file names (fixes the MRW2 recall miss).** Keywords of 4+ characters now
   also match as a prefix or suffix of a token (`passportscan`, `scanPassport`). Short keywords
   (`id`, `cv`, `tax`) still need a whole token, and a keyword inside a longer word does not
   match (`embankment` ≠ `bank`), so the precision decoys still produce no findings.
2. **CamelCase and digit splitting** of file names (`bankStatement2024` → bank, statement, 2024).
3. **Lithuanian and Russian keywords** with diacritic stripping (`slaptažodžiai`, `паспорт`),
   because participants are recruited in Vilnius.
4. **Document-type restriction:** sensitive-file matches count only for document and image
   extensions, so installers such as `banking_app_setup.exe` are not flagged.
5. **Redirected user folders:** Desktop/Downloads/Documents are read from the Windows shell
   folder settings (OneDrive redirection) and XDG settings on Linux.
6. **Locale-independent Windows firewall check:** profile state is read from the registry
   (Group Policy first) instead of parsing `netsh` text, which is translated on Lithuanian or
   Russian Windows. Third-party firewalls registered in Windows Security Center count as on.
7. **BitLocker without admin rights:** reads the Shell `System.Volume.BitLockerProtection`
   property; falls back to `manage-bde` when elevated, otherwise *unknown*.
8. **Effective screen-lock timeout (Windows):** the shortest of the secure screen saver
   timeout, the machine inactivity limit (CIS control, ≤ 900 s) and the sleep timeout.
   v2.0 read only `ScreenSaveTimeOut`, which is set even when the screen saver is off.
9. **Linux posture without sudo:** UFW state from `/etc/ufw/ufw.conf`, firewalld via
   `systemctl`; GNOME `lock-enabled` and KDE screen locker supported.
10. **Credential store accuracy:** "never save" entries (`blacklisted_by_user = 1`) are
    excluded; `Login Data For Account` is also read; reuse is counted per host name, not per
    full URL (three pages of one site are not three sites); staleness uses the password-change
    date when present; Firefox `logins.json` contributes counts (user names are encrypted
    there, so Firefox does not contribute to reuse).
11. **Password-manager detection** also recognises manager browser extensions (Bitwarden,
    1Password, LastPass, Dashlane, KeePassXC-Browser, Proton Pass) and Flatpak/Snap installs.
12. **Feature vector export:** the report now carries the raw `features`, the
    `normalised_features` (ratio-based scoring from MRW2 Section 2.6, e.g. screen-lock risk on
    60–3600 s) and `experience_proxies` (controls in place, password manager, maturity score)
    needed by the ranker.
13. **Participant workflow:** consent screen, 7-item self-assessment answered *before* the
    scan (to avoid priming), on-screen preview of the exact data file, random participant ID
    for withdrawal requests.
14. **Test isolation:** in `--home` test mode, system-wide install paths are ignored, so a
    password manager installed on the test machine cannot change test outcomes.
 
## Known limitations to state in Chapter 3
 
- Windows probes 6–8 were not executed in the build environment; verify with `--diagnose`.
- The prefix/suffix rule still misses a keyword buried in the middle of a concatenated name
  (`mybankstatementscan.pdf` is not flagged, while `mybankstatement.pdf` is). Allowing
  mid-word matches would bring back false hits such as `embankment`.
- Severity weights remain uncalibrated (unchanged from MRW2).
 