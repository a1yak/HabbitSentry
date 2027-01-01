# Learning catalogue (GOAL D3, task T22; extended 2027-01-01)

Candidate upskilling materials for every competency gap of the HabbitSentry v3 rule catalogue
(`v3/habbitsentry/core.py`, `RULES`: 15 rules, 12 competency gaps), prepared for later labelling by experts.
47 resources: LC01–LC21 from 2026-12-17, LC22–LC47 from 2027-01-01. Every gap has at least one Beginner, one
Intermediate and one Advanced resource as its primary entry. The app reads `catalogue.csv` to build the ranked
upskilling plan, so keep the column names, the gap names and the IDs stable.

## Files
| File | Content |
|---|---|
| `catalogue.xlsx` | Sheet `catalogue` (47 entries, empty yellow `expert_*` columns), sheet `coverage` (entries, levels and languages per gap), sheet `excluded` (candidates dropped and why) |
| `catalogue.csv` | The `catalogue` sheet as CSV (UTF-8) |
| `build_catalogue.py` | The data and the builder; `python3 build_catalogue.py` rewrites both files and fails if a gap has no resource for one of the three levels, or if a URL is malformed |

## How the entries were chosen and checked
- Sources: official vendor and project help (Microsoft, Google, Mozilla, GNOME, Ubuntu/Canonical, Bitwarden,
  Cryptomator, VeraCrypt), public bodies (UK NCSC, NIST, Lithuanian NKSC), non-profit organisations (EFF, OWASP),
  Have I Been Pwned, universities and the UK Data Service, and one free course (Open University OpenLearn).
  Candidates were found by web search; nothing was added from memory.
- Every URL (and every LT/RU version listed) was opened with a web fetch tool on the date in `checked_on`, because the
  build environment refuses direct connections to these hosts. Some answers came from the tool's stored copy of the page
  (retrieved between 2026-10-04 and 2027-01-01), so a page may have changed since. Titles are copied from the pages.
- The 2027-01-01 additions were chosen to fill missing levels first, then the gaps listed below for Windows screen lock,
  old archives, file organisation and Linux.
- Proposed levels: **Beginner** = plain language or a few clicks in settings; **Intermediate** = explains how the
  protection works, or needs an extra tool or several choices; **Advanced** = written for administrators, developers
  or specialists.
- `languages_verified` lists only the versions whose body text was confirmed in that language. The Mozilla LT
  extension page serves English, so it is not counted. The other Mozilla LT pages (LC16, LC26, LC40) are machine
  translations; `fit_note` says so. The RU version of LC13 was opened on 2027-01-01. The URL columns hold only URLs.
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
2. **Physical Environment Security on Windows:** LC24 (University of Hawaii) gives the screen-saver lock steps, but
   recommends 10 minutes or less while the rule asks for 5. No current Microsoft page was found; LC25 is an archived one.
3. **Credential Management Hygiene:** LC30 covers exported password lists only, and LC31 is for developers.
4. **Languages:** 19 of the 47 resources have a Lithuanian or Russian version (LT 12, RU 17). The only Lithuanian
   original is the NKSC bulletin (LC20); no Russian original was added. Credential Management Hygiene, Data Lifecycle
   Management and Password Management have no Lithuanian resource. Most Intermediate and Advanced resources are English only.
5. **Linux:** Infrastructure Hardening and Data Protection Basics have no Linux-specific Beginner resource, and Secure
   Web Browsing has resources for Chrome and Firefox only.
6. **Age:** LC29 (2019), LC25 (2018), LC44 (2016) and LC45 (2019) are old; the experts should confirm they still hold.
7. LC13 (EFF KeePassXC) was last reviewed in 2018 and says some of it is out of date.
