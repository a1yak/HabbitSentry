# Learning catalogue (GOAL D3, task T22)

Candidate upskilling materials for every competency gap of the HabbitSentry v3 rule catalogue
(`v3/habbitsentry/core.py`, `RULES`: 15 rules, 12 competency gaps), prepared for later labelling by experts.
In v3 the upskilling plan is a placeholder ("Introduction to <gap>", 20–30 min); this catalogue gives the real
candidates that the experts accept, reject or grade.

## Files
| File | Content |
|---|---|
| `catalogue.xlsx` | Sheet `catalogue` (21 entries, empty yellow `expert_*` columns), sheet `coverage` (entries and languages per gap), sheet `excluded` (candidates dropped and why) |
| `catalogue.csv` | The `catalogue` sheet as CSV (UTF-8) |
| `build_catalogue.py` | The data and the builder; `python3 build_catalogue.py` rewrites both files and fails if a gap has no resource |

## How the entries were chosen and checked (2026-12-17)
- Sources: official vendor help (Microsoft, Google, Mozilla, GNOME, Ubuntu/Canonical, Bitwarden), public bodies
  (UK NCSC, NIST, Lithuanian NKSC), EFF Surveillance Self-Defense and one free course (Open University OpenLearn).
  Candidates were found by web search; nothing was added from memory.
- Every URL (and every LT/RU version listed) was opened on 2026-12-17 with a web fetch tool, because the build
  environment refuses direct connections to these hosts. Some answers came from the tool's cached copy of the page
  (retrieved between 2026-10-07 and 2026-12-16). Titles are copied from the fetched pages.
- `languages_verified` lists only the versions whose body text was confirmed in that language. The Mozilla LT
  extension page serves English, so it is not counted; the Mozilla LT insecure-password page is marked as a machine translation.
- `length`: word count from the page metadata where given (Microsoft Support), otherwise an estimate by the fetch
  tool marked "est."; `est_reading_minutes` = words / 200, rounded up. The course length is the stated 24 hours.
- `level_proposed` and `fit_note` are the agent's proposals, not expert judgements.

## Expert labelling (planned with panel B, semester 4)
Fill per row: `expert_relevance_1to5` (does it teach the behaviour the rule checks?), `expert_level`
(beginner / intermediate / advanced), `expert_accuracy_ok` (yes / no, content correct and current),
`expert_keep_yes_no`, `expert_comment`.

## Known gaps and points for the experts
1. **Credential Lifecycle:** NIST SP 800-63B (LC19) says verifiers shall not require periodic password changes,
   while the v3 remediation of `WARN_PASS_STALE` says "rotate long-unchanged passwords" and the NKSC bulletin (LC20)
   recommends regular changes. The experts should decide whether the rule's advice changes.
2. **Physical Environment Security on Windows:** no Microsoft Support article on the screen-saver / inactivity
   timeout was found (search returned forum answers only); LC05 covers Dynamic lock only.
3. **Data Lifecycle Management:** only Storage Sense (LC15); nothing found on encrypting or removing old archives
   or on organising folders.
4. **Languages:** LT and RU are covered mostly by localized vendor pages; the only Lithuanian original is the NKSC
   bulletin (LC20); no Russian-language original was added. Credential Management Hygiene and Password Management
   have English resources only.
5. LC13 (EFF KeePassXC) was last reviewed in 2018 and says some of it is out of date.
