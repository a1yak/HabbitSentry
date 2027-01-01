# Optional content check: method as built

Source for the report section. It describes HabbitSentry 3.2.0 (`v3/habbitsentry/contents.py`,
`v3/habbitsentry/detectors.py`, `v3/habbitsentry/trained_detector.py`, `Scanner.extract_content_indicators` in `core.py`). The code is authoritative.

## What the user meets
- The consent screen has a separate box, not ticked by default. Without it the scan is the same as in 3.1.0 and no
  document is opened. The data file records the answer (`consent.file_contents`).
- With it, the scan has one more step, with a counter and a limit of 120 seconds. Files left after the limit count as not checked.
- If files were found, the user sees a list and answers for each "Yes", "No" or "Not sure" (the default). A button
  opens the file. **Only files answered with "Yes" count** for the level, the findings and the plan.
- The names are only on the screen. The report and the data file hold counts: checked, flagged, confirmed, rejected.
  Confirmed / (confirmed + rejected) is the precision of the detector on that computer, as judged by its user.

## What is checked
- The same files as in the file-name check: directly on the Desktop, in Downloads and in Documents, no subfolders.
- Formats the standard library can read: .txt, .md, .csv, .tsv, .json, .yml, .yaml, .ini, .conf, .cfg, .env, .docx, .xlsx,
  .odt, .ods. PDF files, pictures, .doc and .xls are not checked, so scanned documents are found by name only.
- Of a text file the first 1 MB is read. Files that exist only in the cloud (OneDrive) are skipped, because opening one would download it.
- Two kinds of finding: login details and personal numbers (payment card, bank account, ID). The model does not tell them
  apart, so a rule does: a candidate is a number if its check digits are valid, or if it has at least nine digits (six when
  grouped by spaces) and at most four letters.

## How findings are used (design choice)
- **The fixed-weight score S0 does not change.** It stays based on file names, so it means the same for every user and
  the results already reported for it hold. Otherwise a user who agrees to the check could only lose points for it.
- **The fuzzy level does use them.** Files found by content are added to the counts `credential_files` and
  `sensitive_files` of the File Organization rules. The fuzzy sets and the rules are unchanged.
- **The plan does too**, through three findings with the severity and competency gap of the matching file-name rule:
  login details (CRITICAL), numbers on the Desktop (HIGH), numbers in Downloads (MEDIUM). As in the file-name check,
  such documents in the Documents folder are not a finding.
- A file already counted by its name is not counted again. A file with a suspicious name and harmless content stays a
  finding, because the detector misses many real secrets.
- `merge_exports.py` gives both levels: `level_*` by file names for all participants, `level_with_contents_*` for those who agreed.

## Detector
The app uses D5c, a model trained in Experiment 1 (`d5c-trained-v1`): 100 small decision trees, 18 KB, standard library
only, threshold 0.18 as fixed in the experiment. `v3/` holds a copy of its code and weights, and a check compares the copy
with `thesis/exp1/`. Training and tests: `thesis/exp1/README.md`, "D5: trained detector", "Real e-mails" and "D5c".

D5c is D5b retrained with more kinds of passwords. **D5b is the version tested in Experiment 1. The numbers of D5c only compare the
two versions**: it was made after the e-mails and documents had been used, so they are not an independent test of D5c.

| | D3 | D3 with filters | D5b | D5c (used) |
|---|---|---|---|---|
| Real e-mails: secrets found, of 85 | 25 (29%) | 11 (13%) | 48 (56%) | 47 (55%) |
| Real e-mails: harmless ones flagged | 16.3% | 1.9% | 5.7% | 4.5% |
| Synthetic files of unseen kinds, 150: F1 | 0.72 | 0.71 | 0.84 | 0.81 |
| Synthetic pilot corpus, 150: F1 | 0.87 | 0.86 | 0.92 | 0.91 |
| Made-up notes with host, login and a random password without a capital, 500: found | - | - | 23% | 84% |
| Made-up notes with a password of word, digits and symbol, no host: found | - | - | 94% | 82% |
| Real technical documents, held-out half, 2,378: flagged | 1669 (70%) | 104 (4%) | 102 (4%) | 111 (5%) |
| The project's own documents, 20: flagged | 14 | 2 | 4 | 7 |

- The last two rows were measured for the app, the others come from Experiment 1. The documents were not labelled: "flagged" is an
  upper bound for false alarms. Of the project documents that D5c flags, one holds a real-looking example password, which
  D5b misses; the others are the report and the catalogue.
- **Why a trained model:** it finds about four times as many real secrets as the filtered rules, and needs no extra libraries. It raises more
  false alarms on e-mails than they do.
- **Why D5c and not D5b:** on real text the two are about equal, and D5b misses most notes with a host, a login and a random password
  without a capital letter. The price is that D5c finds fewer passwords of the form word, digits and symbol without a host nearby.
- **It is not the best detector of Experiment 1.** On the same e-mails GLiNER (D2b) finds 85% of the secrets and flags 3.1% of the harmless
  ones, and the local language model (D4) finds all and flags 9.4%. They are not used because of their size: GLiNER needs
  PyTorch and a model file of 1.2 GB, the language model one of 2.5 GB. The app is a single file of about 12 MB.
- **Why the user confirms:** secrets are rare, so most flagged files are false alarms with any of these detectors. With 4.5% false
  alarms, a folder of 100 harmless files almost always gives at least one, and one file with login details is enough for the
  level Beginner in File Organization. Without the question, nearly every user who agrees to the check would become a Beginner.
- The real documents are the documentation, data and configuration files of the software installed on one Linux machine (at most
  three per folder and format, test data left out, packages used for training left out), split by package into a tuning half and a
  held-out half. More than half are .yaml files of one product; without them the filtered rules flag 62 of 1,077 (6%), D5b 80 (7%) and D5c 74 (7%).
- This held-out half is not untouched. The filters of D3 were tuned on the other half and two errors in them were corrected after the
  first run. An earlier D5b flagged 229 of these files; examples of its errors were described before it was trained again.
- D3 as in the experiment gives the same decision in the app for all 150 pilot files. The filters (`d3-filtered-v1`) stay in the
  code as the alternative: a token is not a secret if it has no digit or is a web address, path, date, version, checksum, IP
  address, function call or a chain of plain words and numbers.
- **Consequence for Experiment 1:** the precision of D3 on the synthetic pilot (0.97) does not carry over to real documents.

## Speed
The 2,378 documents took D5c 15 to 22 seconds of processor time in total and at most 0.8 seconds each (cloud Linux machine). Lines of more
than 5,000 characters are checked in parts, because the model needs quadratic time on one line; this changed no decision
on the held-out documents. Windows was not measured.

## Limits
- How the check behaves on the folders of real users is not known. The answers of the users will show its precision, not
  what it misses.
- D5c misses about half of the real secrets in the e-mails, above all passwords that are plain words and US social security
  numbers.
- A user may answer wrongly or leave "Not sure". The level then relies on file names, as without the check.

## Replacing the detector
Write `detect(text) -> set of kinds`, add it to `DETECTORS` and name it in `config.CONTENT_DETECTOR`. The data file
records which detector was used. `v3/validation/content_cases.py` checks the detectors on 38 texts.
