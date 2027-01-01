# Optional content check: method as built

Source for the report section. It describes HabbitSentry 3.2.0 (`v3/habbitsentry/contents.py`,
`v3/habbitsentry/detectors.py`, `v3/habbitsentry/trained_detector.py`, `v3/habbitsentry/gliner_detector.py`, `Scanner.extract_content_indicators` in `core.py`). The code is authoritative.

## What the user meets
- The consent screen has a separate choice: no check (the default), **quick check** or **thorough check**. Without a check the scan
  is the same as in 3.1.0 and no document is opened. The data file records the answer (`consent.file_contents`) and the detector
  that ran (`content_check.detector`: `d5c-trained-v1` or `gliner-d5c-v1`), so scans can be compared within one detector.
- The quick check uses a small model that is part of the program. The thorough check also uses the large model GLiNER. The program
  downloads it once (411 MB, from huggingface.co, fixed version, checksums compared) after the user has chosen this check, and keeps it
  in the user's profile until the user deletes it on the last screen. Scanning itself needs no network. If the download fails, the
  user can try again or take the quick check. Nothing has to be installed.
- With a check, the scan has one more step, with a counter and a limit of 120 seconds (quick) or 600 seconds (thorough, smallest files
  first). Files left after the limit count as not checked.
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

## Detector of the quick check
The quick check uses D5c, a model trained in Experiment 1 (`d5c-trained-v1`): 100 small decision trees, 18 KB, standard library
only, threshold 0.18 as fixed in the experiment. `v3/` holds a copy of its code and weights, and a check compares the copy
with `thesis/exp1/`. Training and tests: `thesis/exp1/README.md`, "D5: trained detector", "Real e-mails" and "D5c".

D5c is D5b retrained with more kinds of passwords. **D5b is the version tested in Experiment 1. The numbers of D5c only compare the
two versions**: it was made after the e-mails and documents had been used, so they are not an independent test of D5c.

| | D3 | D3 with filters | D5b | D5c (quick check) |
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
  ones, and the local language model (D4) finds all and flags 9.4%. GLiNER is used in the thorough check (next section). D4 is not
  used: its model file has 2.5 GB, and it flags three times as many harmless e-mails as GLiNER.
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

## Detector of the thorough check
A file is flagged if D5c flags it **or** GLiNER marks a value in it. GLiNER is the ready-made model `urchade/gliner_multi_pii-v1` with the
labels, the threshold (0.5) and the division into parts of 150 words used for D2b in Experiment 1. Two things differ from D2b:
1. **Compressed weights.** The weights are stored in 8 bits (`blinzl/gliner_multi_pii-v1-q8w`, made from the ONNX export of the same
   model) and run in onnxruntime, without PyTorch. With the uncompressed export, the app's code gives the decision of D2b for all 721
   texts for which Experiment 1 recorded one (300 synthetic files, 421 e-mails). With the compressed weights 714 of 721 are the same.
   A version that also compresses the calculations (`model_int8`) found nothing in five example texts and was rejected.
2. **A rule for values.** GLiNER often marks the word "password" itself. It therefore flags all 24 pilot files that only discuss passwords,
   which is the second example of the supervisor's feedback. In the app a marked password counts only if it has at least four characters and
   contains a digit or a symbol, or if it is a plain word that the text assigns ("password: garden", "the password is garden"). A marked
   API key or access token needs a digit and must not be a chain of plain words and numbers, because GLiNER takes names of software packages such as
   `v8-compile-cache-lib` for keys. A marked personal number needs at least four digits.

| | D2b (GLiNER) | GLiNER, compressed, with the rule | D5c | Thorough check: both |
|---|---|---|---|---|
| Real e-mails: secrets found, of 85 | 72 (85%) | 67 (79%) | 47 (55%) | **73 (86%)**, 95% interval 77-92% |
| Real e-mails: harmless ones flagged | 3.1% | 0.2% | 4.5% | **4.7%**, 95% interval 2.8-6.6% |
| Pilot corpus, 150: found of 75 / false alarms of 75 | 64 / 26 | 58 / 0 | 67 / 6 | **72 / 6** |
| Unseen kinds, 150: found of 75 / false alarms of 75 | 46 / 25 | 43 / 14 | 63 / 17 | **68 / 26** |
| Pilot files that only discuss passwords, flagged of 24 | 24 | 0 | 0 | **0** |
| The same among the unseen kinds, of 24 | 23 | 14 | 5 | **14** |
| Made-up notes, 800: found | - | 3% | 83% | **83%** |
| Real technical documents, 100 from the held-out half, no .yaml: flagged | - | 3 | 7 | **10** |
| The project's own documents, 20: flagged | - | 6 | 7 | **11** |

- **These numbers are not an independent test.** The rule was written after the results on the synthetic files were known. A first
  form without plain words was written before the e-mail texts were looked at; it lost 19 real passwords of the e-mails that are plain words,
  and the part for assigned words was added for that reason. The part for keys was added after 27 of 75 technical documents had been flagged. It
  was chosen on 45 documents of the tuning half, where it lowers the flagged ones from 17 to 2, but some errors in the held-out half had been looked at. That both models are used was decided on the same data. Nothing else
  was tuned: both thresholds are those of Experiment 1.
- **Why both models:** they miss different things. GLiNER finds passwords in ordinary sentences, half of which D5c misses. D5c finds
  notes without any keyword (host, login and password on separate lines or one line; 8 layouts with 5 kinds of passwords), of which
  GLiNER finds only 3%. It does find the supervisor's example `serveriai.txt`, but with a score of 0.58, close to the threshold.
  With both, the thorough check never finds less than the quick one.
- **What the thorough check gains:** on the e-mails it finds 86% of the secrets and not 55%, with about the same share of false alarms (4.7% and 4.5%). The model trained in the thesis is therefore not
  sufficient alone on real text, and the ready-made model does not replace it on notes without keywords.
- The results of D5c on the two corpora are those of Experiment 1 for models that had not seen the kind of file. Files of
  the unseen kinds in formats that the app does not open are included here, because their text was given to the models directly.
- On long technical texts the thorough check flags more than the quick one, because every part of a text is one more chance for an error.
- The remaining false alarms on texts about passwords are patterns and examples such as `[0-9]` or `123456`, or cells of survey tables.
- The published language list of GLiNER lacks Lithuanian and Russian. On the synthetic files it makes no difference:
  with the rule it finds 32 of 50 sensitive files in English, 34 in Lithuanian and 35 in Russian.

## Speed
GLiNER needs about 1 to 2 seconds for 150 words on the cloud machine (4 processor cores) and about 600 MB of memory. Of one file at most 40 parts are read
(about 6,000 words); parts without any digit, symbol or assignment are skipped, because the rule would reject every passage in them. In the
built programs on GitHub's Windows and Linux machines, download and check of four small files took 10 to 15 and 9 seconds. A user's computer
was not measured. The program file grows from about 12 MB to about 50 MB (Linux) and 43 MB (Windows).

The 2,378 documents took D5c 15 to 22 seconds of processor time in total and at most 0.8 seconds each (cloud Linux machine). Lines of more
than 5,000 characters are checked in parts, because the model needs quadratic time on one line; this changed no decision
on the held-out documents. The quick check was not timed on Windows.

## Limits
- How the check behaves on the folders of real users is not known. The answers of the users will show its precision, not
  what it misses.
- D5c misses about half of the real secrets in the e-mails, above all passwords that are plain words and US social security
  numbers.
- A user may answer wrongly or leave "Not sure". The level then relies on file names, as without the check.

## Replacing the detector
Write `detect(text) -> set of kinds`, add it to `DETECTORS` and name it in `config.py`. The data file
records which detector was used. `v3/validation/content_cases.py` checks the detectors on 38 texts, and the thorough check on 8 more when its
model is on the computer. `v3/validation/check_build.py thorough` checks the built program, including the download.
