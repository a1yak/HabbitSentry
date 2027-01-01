# Optional content check: method as built

Source for the report section. It describes HabbitSentry 3.2.0 (`v3/habbitsentry/contents.py`,
`v3/habbitsentry/detectors.py`, `Scanner.extract_content_indicators` in `core.py`). The code is authoritative.

## What the user meets
- The consent screen has a separate box, not ticked by default. Without it the scan is the same as in 3.1.0 and no
  document is opened. The data file records the answer (`consent.file_contents`).
- With it, the scan has one more step, with a counter and a limit of 120 seconds. Files left after the limit count as not checked.
- The results screen shows how many files were checked and the names of the files found, so the user can look at
  them. The names are only on the screen. The report and the data file hold counts.

## What is checked
- The same files as in the file-name check: directly on the Desktop, in Downloads and in Documents, no subfolders.
- Formats the standard library can read: .txt, .md, .csv, .tsv, .json, .yml, .yaml, .ini, .conf, .cfg, .env, .docx, .xlsx,
  .odt, .ods. PDF files, pictures, .doc and .xls are not checked, so scanned documents are found by name only.
- Of a text file the first 1 MB is read. Files that exist only in the cloud (OneDrive) are skipped, because opening one would download it.
- Two kinds of finding: login details, and payment card, bank account or personal code numbers with valid check digits.

## How findings are used (design choice)
- **The fixed-weight score S0 does not change.** It stays based on file names, so it means the same for every user and
  the results already reported for it hold. Otherwise a user who agrees to the check could only lose points for it.
- **The fuzzy level does use them.** Files found by content are added to the counts `credential_files` and
  `sensitive_files` of the File Organization rules. The fuzzy sets and the rules are unchanged.
- **The plan does too**, through three findings with the severity and competency gap of the matching file-name rule:
  login details (CRITICAL), numbers on the Desktop (HIGH), numbers in Downloads (MEDIUM). As in the file-name check,
  such documents in the Documents folder are not a finding.
- A file already counted by its name is not counted again. A file with a suspicious name and harmless content stays a
  finding, because the detector misses about a quarter of the sensitive files of the pilot.
- `merge_exports.py` gives both levels: `level_*` by file names for all participants, `level_with_contents_*` for those who agreed.

## Detector
D3 of Experiment 1 gives in the app the same decision as in the experiment for all 150 pilot files. On real
documents, however, it raises far too many false alarms. The app therefore uses D3 with filters (`d3-filtered-v1`): a token
is not a secret if it has no digit or is a web address, path, date, version, checksum, IP address, function call or a
chain of plain words and numbers; digits inside UUIDs, decimals and timestamps are not card or personal numbers.

| Files | D3 | D3 with filters |
|---|---|---|
| Pilot corpus, 150 files: precision / recall / F1 | 0.97 / 0.79 / 0.87 | 1.00 / 0.76 / 0.86 |
| Development set, 60 files: precision / recall / F1 | 1.00 / 0.83 / 0.91 | 1.00 / 0.77 / 0.87 |
| Real technical documents, tuning half: flagged | 1700 of 2402 (71%) | 76 of 2402 (3%) |
| Real technical documents, held-out half: flagged | 1670 of 2383 (70%) | 104 of 2383 (4%) |
| of these, .md | 208 of 400 (52%) | 28 of 400 (7%) |
| The project's own documents, 20 files: flagged | 14 | 2 |

- The real documents are the documentation, data and configuration files of the software installed on one Linux machine (at most
  three per folder and format, test data left out), split by package. More than half are .yaml files of one product, so
  the rows per format say more than the total.
- They were not labelled by hand. "Flagged" is an upper bound for false alarms: a few files do hold example passwords.
  Both flagged project documents contain the same password-like example string.
- The filters were written on the tuning half and the development set. After the first run on the held-out half and the
  pilot, two errors in the filters were corrected and both were run again: the filter for web addresses removed the rest of a
  comma-separated line, and the filter for decimals removed codes after a comma. Both were found by reviewing the code
  with made-up examples, not from held-out or pilot files. First run: 101 files flagged, pilot recall 0.73.
- **Consequence for Experiment 1:** the precision of D3 on the synthetic pilot (0.97) does not carry over to real
  documents. The non-sensitive classes C4-C6 hold few web addresses, paths, Markdown or program names.

## Speed
2,000 files (26 MB) in three folders took 7 seconds on a cloud Linux machine. Windows was not measured.

## Limits
- False alarms on personal folders of real users are not known. One false alarm about login details is enough for the level
  Beginner in File Organization, as with a file named `passwords.txt`.
- Missed by design: passwords without digits, login tables with no web address or service label in the line, personal
  numbers without check digits (passports, UK National Insurance numbers).

## Replacing the detector
Write `detect(text) -> set of kinds`, add it to `DETECTORS` and name it in `config.CONTENT_DETECTOR`. The data file
records which detector was used. `v3/validation/content_cases.py` then checks it on 26 texts.
