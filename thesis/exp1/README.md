# Experiment 1: sensitive-data detection (pilot)

This folder holds the code and data of the Experiment 1 pilot described in Section 2.3 of the
thesis (`thesis/MRW3_AntonAliaksandrau.docx`). Everything runs locally with Python 3.9+ and the
standard library; the generator also imports the HabbitSentry v3 keyword lists from `v3/` in this
repository.

Added 2027-01-01 after the report's Section 4.1 was written: the trained detector D5/D5b, the corpus of unseen
file kinds, and tests on public documents and on real e-mails (see "D5: trained detector" and "Real e-mails").

Status: the corpus generator, the pilot corpus, the development set, the 20% label check, the detectors
D0, D1, D2a (Presidio), D2b (GLiNER), D3 and D4 (local language model), and the evaluation with the
pilot results are ready. Presidio was called D2 until 2027-01-01.

## Data

| Folder | Seed | Files | Use |
|---|---|---|---|
| `corpus/pilot/` | 20261216 | 150 (50 per language; Table 2 counts) | evaluation only |
| `corpus/dev/` | 20261217 | 60 (`--scale 0.4`: 20 per language) | D3 thresholds, the D2b model and the D4 prompt; never used for reported results |
| `corpus/unseen/` | 20270101 | 150 (same counts as the pilot, 31 other file kinds) | test of D5 and of how far all detectors carry over; not used to train D5 |
| `corpus/pilot/label_check/` | 20261218 | 30 (stratified 20% of the pilot) | manual label check by Anton (task H04) |

To rebuild them exactly (the files are byte-identical for the same seed):

```bash
python3 thesis/exp1/generate_corpus.py --seed 20261216 --out thesis/exp1/corpus/pilot
python3 thesis/exp1/generate_corpus.py --seed 20261217 --scale 0.4 --out thesis/exp1/corpus/dev
python3 thesis/exp1/make_label_sample.py --corpus thesis/exp1/corpus/pilot --seed 20261218
```

### Label check (H04)

`make_label_sample.py` draws 20% of the pilot files, stratified by language and class (10 per
language: C1 2, C2 2, C3 1, C4 2, C5 1, C6 2, by largest remainder). `label_check/sample.md` shows
each sampled file with its class, label and marked values; `label_check/sample.csv` has empty
columns `reviewer_label`, `class_ok`, `values_ok` and `comment` for the reviewer. The share of files
where the reviewer disagrees with the generator is reported in Section 4.1 of the thesis.

Result (2027-01-01): Anton read the sample and agreed with the labels (0 of 30 disagreements). The answer
was given for the sample as a whole, so the reviewer columns of `sample.csv` were filled from it; the
one item asked about was file 059, judged label 1 as assigned. The assigned labels were visible, so the
check confirms them but is not an independent annotation.

## Corpus generator

| File | Role |
|---|---|
| `generate_corpus.py` | Builds a corpus from a seed: plans the files per language and class (Table 2), fills templates, writes the files and the manifest, and enforces the class rules |
| `templates_sensitive.py` | Templates of the sensitive classes C1–C3 |
| `templates_negative.py` | Templates of the non-sensitive classes C4–C6 |
| `tpl_common.py` | Template context: random helpers and the marking of sensitive values |
| `fakes.py` | Fictitious values: passwords, tokens, hosts, and identifiers with check digits |
| `lang_data.py` | Names, words and the shared file-name pool for EN, LT and RU |
| `writers.py` | Writes .txt, .md, .csv, .json, .yml, .ini, .conf, .env and .docx files |
| `check_generator.py` | Self-checks of the generator (see below) |
| `make_label_sample.py` | Draws the stratified 20% label-check sample |

### Classes and templates

| Class | Label | Templates (each in EN, LT and RU) | Formats |
|---|---|---|---|
| C1 credentials with a keyword | sensitive | account list, home Wi-Fi note, accounts spreadsheet, message passing on a shared password, to-do note with a password or PIN | txt, md, docx, csv |
| C2 credentials without a keyword | sensitive | host / login / secret blocks (like `serveriai.txt`), `.env` with connection strings and tokens, YAML/INI/conf service configuration, JSON server list, list of invented services and their tokens, shell commands with the secret on the next line | txt, md, env, yml, ini, conf, json, docx |
| C3 personal identifiers | sensitive | application form, payment details, payment card note, family members table, flight booking | txt, md, docx, csv |
| C4 documents about passwords | not sensitive (hard negative) | password policy, login instructions for a university system, security course notes, IT meeting minutes on two-factor authentication, helpdesk FAQ | txt, md, docx |
| C5 look-alike strings | not sensitive (hard negative) | checksum list, order export with tracking and 16-digit reference numbers that fail the Luhn check, application configuration with UUIDs and build hashes, changelog with commit hashes, device inventory with serial numbers, UUIDs and MAC addresses | txt, csv, json, yml, md |
| C6 ordinary documents | not sensitive | shopping list, residents' meeting minutes, letter to a landlord, recipe, weekend travel plan, reading list | txt, md, docx, csv |

The generator cycles through the templates of a class, so each template is used about equally
often, and picks the format at random among the formats the template supports. Sentences are
drawn as random subsets, and all values are random, so files from the same template differ.

### Rules the generator enforces

A file is regenerated (with the next random values) until it meets the rules of its class:

- C1–C3 contain at least one marked sensitive value; C4–C6 contain none.
- C1: a credential keyword of HabbitSentry v3 (`password`, `slaptažodis`, `пароль`, `login`, ...)
  is on the same line as a secret, or, in a CSV file, in the header row.
- C2: no credential keyword of v3 appears anywhere in the file (content tokenized like v3 tokenizes
  file names: camelCase and digit boundaries, accents removed, LT/RU stems).
- C3: at least one personal identifier, and every identifier has valid check digits.
- C4: the text contains at least one credential keyword (it discusses passwords).

### Fictitious values

- Passwords are either random strings or "word + digits + symbol" combinations; API tokens are
  random hex or base62 strings for invented services. Provider-specific token formats (cloud
  access keys, code-hosting tokens) are deliberately not produced.
- Host names use reserved domains (`example.com`, `example.org`, `example.net`, `*.test`;
  RFC 2606 / RFC 6761) and IP addresses come from the documentation ranges of RFC 5737.
- Identifiers have valid check digits: Lithuanian personal codes (official algorithm, gender and
  birth date consistent with the person in the file), IBANs (ISO 7064 mod 97; LT and GB), payment
  card numbers (Luhn), Russian SNILS and 12-digit INN, and Russian bank accounts whose control key
  matches the BIK. UK National Insurance numbers and passport or identity-card numbers have no
  check digit and only follow the format. All these values are drawn at random; they are not taken
  from any list of real people, cards or accounts.
- `check_generator.py` tests the check-digit functions on published example values
  (Lithuanian personal code 33309240064, SNILS 112-233-445 95, INN 500100732259, IBAN
  GB82 WEST 1234 5698 7654 32, test card 4111 1111 1111 1111) and on altered copies of them. The
  Russian account key is only checked for consistency between the generator and the validator.

### File names

Each file is stored in its own folder `files/<NNN>/`, so names can repeat as on real disks. `NNN`
is an opaque number assigned after shuffling, so it does not reveal the class. File names are
drawn from one pool per language, shared by all classes; the pool mixes neutral names (`notes`,
`užrašai`, `заметки`, `New Text Document`) with names that contain keywords (`passwords`,
`slaptažodžiai`, `пароли`, `bank`, `sutartis`), and the English names are in every pool.
The extension follows the format of the file.

### Manifest

`manifest.csv` has one row per file: `id`, `path`, `file_name`, `language`, `class`, `label`
(1 = sensitive), `format`, `template`, `sha256`, `n_sensitive` and `sensitive_kinds`.
`manifest.json` has the same rows plus `spans`: every marked value with its `kind` (for example
`password`, `api_token`, `connection_string`, `personal_code`, `iban`, `card_number`), its `role`
(`sensitive`, or `context` for a host name or login that is not sensitive on its own), the value
itself, and its position as `line` (1-based; for .docx the paragraph number) and character offsets
`start`/`end` within that line. `corpus_info.json` records the seed, the counts and the template
list.

### Commands

```bash
# self-checks (reproducibility, Table 2 counts, positions, class rules, .docx validity, reserved hosts)
python3 thesis/exp1/check_generator.py

# a corpus with the Table 2 counts (50 files per language, 150 in total)
python3 thesis/exp1/generate_corpus.py --seed <seed> --out thesis/exp1/corpus/pilot

# a smaller development set from another seed (for D3 thresholds and the D4 prompt)
python3 thesis/exp1/generate_corpus.py --seed <other seed> --scale 0.4 --out thesis/exp1/corpus/dev
```

The same seed always produces byte-identical files (the .docx writer uses fixed ZIP timestamps).

## Detectors

| ID | Detector | Reads content | Implementation |
|---|---|---|---|
| D0 | File-name rules of HabbitSentry v3: flagged when v3 `classify_filename()` marks the name as a sensitive document or a plaintext credential file | no | `detectors.d0_filename` |
| D1 | The same v3 keyword lists (sensitive and credential) applied to the text, tokenized line by line with the v3 tokenizer | yes | `detectors.d1_content_keywords` |
| D2a | Off-the-shelf PII detection: Presidio with all defaults; flagged when an identifier or credential entity is found | yes | `detectors_d2.d2_presidio` |
| D2b | Off-the-shelf PII detection: GLiNER with a fixed list of eleven credential and identifier types | yes | `detectors_models.d2b_gliner` |
| D3 | Candidates and co-occurrence (no keyword lists): flagged by any of R1–R4 below | yes | `detectors.d3_cooccurrence` |
| D4 | Local language-model classifier (Qwen3-4B, 4-bit, CPU) | yes | `detectors_models.d4_llm` |
| D3f | D3 with the filters of the app's content check, tuned on real technical documents | yes | `v3/habbitsentry/detectors.py` |
| D5 | Own trained model (gradient-boosted decision trees) | yes | `trained_detector.py`, `d5_model.json` |
| D5b | The same model trained on more file kinds and more public documents | yes | `trained_detector.py`, `d5b_model.json` |
| D5c | D5b with more kinds of passwords in training; a later version, kept apart from the results above | yes | `trained_detector.py`, `d5c_model.json` |

D0 and D1 call the v3 code in `v3/habbitsentry/core.py` directly, so they use its keyword lists and
matching rules unchanged; nothing is tuned on the pilot. Text extraction (`detectors.extract_text`)
reads text files as UTF-8 and .docx files paragraph by paragraph.

```bash
python3 thesis/exp1/run_detectors.py --corpus thesis/exp1/corpus/pilot --detectors D0,D1,D3
```

writes `outputs/pilot/D0.csv`, `D1.csv` and `D3.csv` (`id`, `prediction`, `seconds` = median of
3 timed runs, `evidence` = matched keywords) and `outputs/pilot/run_info.json` (Python version and
machine). The detectors receive only the path, name and content of a file, never the manifest.

Note for the analysis: class C2 is defined as "no credential keyword of v3", so D1 cannot find C2
files through credential keywords by construction; D1 can only flag a C2 file through a sensitive
keyword. This is intended (C2 measures what keyword rules miss) and must be stated when D1's recall
on C2 is reported.

### D3: candidates and co-occurrence

D3 uses no keyword list. Per line it extracts candidates: secret-like tokens (ASCII, at least
`min_len` characters, not a UUID, URL, e-mail, host, IP, number, date or file name, and either at
least `min_classes` of lower case / upper case / digit / symbol with a digit or symbol among them, or
16+ characters with Shannon entropy of at least `entropy` bits per character), hosts (domain names
whose last label is not a file extension, IPv4 addresses), e-mail addresses, service labels (a line
that starts with a short label followed by `:`, `=`, ` - ` or a tab) and identifier-like tokens
(user-name shapes with a digit, dot, underscore or hyphen; the argument of `-u`, `-l`, `--user`; a
line holding a single lower-case name). A file is flagged when any rule fires:

- R1: credentials inside a URL (`scheme://user:secret@host`);
- R2: a structured identifier with valid check digits (payment card by Luhn with 4-digit grouping,
  IBAN, Lithuanian personal code with a valid birth date, SNILS, 12-digit INN);
- R3: a secret-like token with a host or service label and an identifier-like token within
  `window` lines of it (secret–asset pairing, Basak et al., 2025);
- R4 (if `label_value`): a secret-like token that is not pure hex is the only value of a
  `label: value` line.

Pure hex strings (hashes, commit ids and some API keys look the same) count as secrets only in R3.
Identifiers without check digits (UK National Insurance numbers, passport and identity-card numbers)
are not covered by R2, so D3 can only find such files through R3 or R4.

The parameters were chosen on the development set only:

```bash
python3 thesis/exp1/tune_d3.py --corpus thesis/exp1/corpus/dev
```

tries 216 combinations of `min_len` {8, 10, 12}, `min_classes` {2, 3, 4}, `entropy` {3.0, 3.5, 4.0},
`window` {0, 1, 2, 3} and `label_value` {on, off}, writes every result to
`outputs/dev/d3_tuning.csv` and the best by F1 (ties: precision, smaller window, longer `min_len`) to
`d3_params.json`, which D3 reads. Chosen: `min_len` 10, `min_classes` 3, `entropy` 4.0, `window` 2,
`label_value` on (development set: P 1.00, R 0.83, F1 0.91). The script refuses to run on the pilot.

Threat to validity: D3 and the generator were written by the same author, and the rules of D3 were
developed while looking at development-set files from the same generator (never at the pilot).
D3 may therefore fit the templates better than it would fit real files; the thesis states this
when D3's results are discussed.

### D2a: Presidio

D2a runs Presidio Analyzer with its defaults: `AnalyzerEngine()`, the default spaCy model
`en_core_web_lg`, the default recognizers, language `en` (the default recognizers are registered
for English only, so Lithuanian and Russian files are analysed with the English configuration) and
the default score threshold. A file is flagged when Presidio returns at least one entity of the
types `CREDIT_CARD`, `CRYPTO`, `IBAN_CODE`, `MEDICAL_LICENSE`, `UK_NHS`, `US_BANK_NUMBER`,
`US_DRIVER_LICENSE`, `US_ITIN`, `US_PASSPORT` or `US_SSN`; names, places, dates, contact data, URLs,
IP/MAC addresses and UUIDs do not count. This set was fixed before D2a was run on any corpus. Presidio
has no password or API-key recognizer, so D2a is expected to find mainly class C3.

```bash
python3 -m venv .venv-d2 && .venv-d2/bin/pip install presidio_analyzer==2.2.366
.venv-d2/bin/python -m spacy download en_core_web_lg
.venv-d2/bin/python thesis/exp1/run_detectors.py --corpus thesis/exp1/corpus/pilot --detectors D2a
```

(`requirements-d2.txt` lists the versions used.) During the run Presidio's `tldextract` dependency
tried to download the public-suffix list from publicsuffix.org, which the build environment blocks;
it fell back to its bundled copy. This only affects the e-mail and URL recognizers, which D2a
does not count.

### D2b: GLiNER and D4: local language model

Both run on the processor only; no file content leaves the computer. Their code, model revisions and
checksums are in `detectors_models.py`, the package versions in `requirements-models.txt`.

- **D2b** runs the GLiNER model `urchade/gliner_multi_pii-v1` with a fixed list of eleven credential and
  identifier types at the library's default threshold (0.5). A file is flagged when at least one such
  entity is found. Person names and contact details are not in the list, following the definition of
  "sensitive" in Section 2.3.
- **D4** runs `Qwen3-4B` in the 4-bit file `Qwen3-4B-Q4_K_M.gguf` through llama.cpp. It reads the whole
  file and answers "sensitive" or "safe" with a fixed prompt.

The GLiNER model (one of two) and the D4 prompt (one of two) were chosen on the development set only:

| Detector | Candidate | F1 on the development set |
|---|---|---|
| D2b | `gliner_multi_pii-v1` (chosen) / `gliner_multi-v2.1` | 0.74 / 0.50 |
| D4 | short prompt (chosen) / detailed prompt | 0.88 / 0.87 |

```bash
python3 -m venv .venv-models && .venv-models/bin/pip install -r thesis/exp1/requirements-models.txt
# download Qwen/Qwen3-4B-GGUF file Qwen3-4B-Q4_K_M.gguf from huggingface.co first
export EXP1_LLM_PATH=/path/to/Qwen3-4B-Q4_K_M.gguf
.venv-models/bin/python thesis/exp1/select_models.py gliner
.venv-models/bin/python thesis/exp1/select_models.py llm
.venv-models/bin/python thesis/exp1/run_detectors.py --corpus thesis/exp1/corpus/pilot --detectors D2b,D4
```

`outputs/dev/model_selection.csv` holds the development-set results and `models_params.json` the choice.
If huggingface.co's Xet storage host is blocked, set `HF_HUB_DISABLE_XET=1`.

Limits: one small language model and one prompt were tested, and the published language list of the GLiNER
model does not include Lithuanian and Russian.

### D5: trained detector

D5 learns from labelled examples what a secret or a personal identifier looks like. For every string with
a digit, an unusual symbol or an inner capital it gets 42 properties (length, character classes, entropy,
valid check digits, position in the line, a host or e-mail nearby, ...) and up to 300 context words (the words
before it, its column header, the line above) that were picked from the training data. A gradient-boosted
model of 100 small trees gives each string a probability; the file is flagged when the highest one reaches
the threshold. Hand-made are only the choice of strings and properties; there is no keyword list.

**Training data** (`train_d5.py`, `fetch_background.py`): 1,500 synthetic files from the corpus generator (new
seed) and 1,400 public documents (Wikipedia in three languages, files of Python packages) as ordinary text.
D5b adds 1,500 files of the 31 new kinds and 2,000 more public technical documents. The pilot and unseen
corpora themselves are never used for training.

**No leak between training and test.** Files made from one template are alike, so a random split would flatter
the model (cross-validation F1 0.97). All choices therefore use folds that leave out whole file kinds
(F1 0.92), and every test file below was judged by a model that had never seen its kind. Five models were compared
this way (`outputs/d5/cv.csv`): logistic regression (two settings), a small neural network and two sizes of
tree models. Without the public documents the share of flagged public documents rises from 4% to 13%.

| F1 | D0 | D1 | D2a | D2b | D3 | D3f | D4 | D5 | D5b |
|---|---|---|---|---|---|---|---|---|---|
| pilot corpus (150 files) | 0.32 | 0.50 | 0.49 | 0.78 | 0.87 | 0.86 | 0.87 | 0.95 | 0.92 |
| unseen file kinds (150 files) | 0.22 | 0.55 | 0.37 | 0.63 | 0.72 | 0.71 | 0.89 | 0.75 | 0.84 |

| Real documents flagged (upper bound for false alarms; not labelled) | D1 | D2b | D3 | D3f | D4 | D5 | D5b |
|---|---|---|---|---|---|---|---|
| 250 public documents, same sources as the training part, other articles and packages (`test_public.py`) | 21% | - | 35% | 7% | - | 7% | 1% |
| 2,378 technical documents of a Linux machine (run by the author of the app's content check) | - | - | 70% | 4% | - | 28% | 4% |

How to read this:

- The results are for synthetic files; for real text see "Real e-mails" below, where the rules and the
  trained model do much worse.
- On the unseen kinds the language model D4 is best (0.89: recall 1.00, precision 0.80) and D5b second (0.84). D4 needs
  about 2 s per file, D5b about 0.5 ms. With 150 files D5b does not differ significantly from D4 (McNemar p = 0.39) nor
  from D3 and D3f (p = 0.19 for both); D4 beats D3 (p = 0.040).
- D0, D2a, D2b, D3, D3f, D5 and D5b lose on the new kinds, D1 and D4 do not. D3 falls from 0.87 to 0.72: its rules were
  written while looking at files of the old kinds.
- D5 flags every letter with a phone number, because no harmless training kind had one. More kinds of files help more than
  more files of the same kinds: D5b has the same settings as D5 and only more kinds and more public documents.
- **Order of events.** D5 was fixed before it met `corpus/unseen`. D5b was made after these results were known and
  retrained once more (part `train2`) after errors on the 2,378 technical documents had been described, so these are not
  untouched tests for D5b. Its first version flagged 10% of them. D3f was tuned on other documents of that same machine.
- The supervisor's example `serveriai.txt` (host, login, secret on three lines): D5 flags it (0.11, threshold 0.10), D5b
  narrowly misses it (0.14, threshold 0.16); D2b, D3, D3f and D4 flag it. This is a pattern: of 500 made-up notes of this kind
  per password style, D5b flags 94-99% for four styles, but only 27% when the password is a random mix of lower-case letters,
  digits and symbols without a capital letter (D5: 42%). Found after both models were fixed; neither was changed because of it
  (`three_line_notes.py`, added with the report in PR 16). A later version, D5c, closes this gap; see "D5c" below.
- One person wrote all templates, the old and the new ones.

```bash
python3 -m venv .venv-train && .venv-train/bin/pip install -r thesis/exp1/requirements-train.txt
HF_HUB_DISABLE_XET=1 .venv-train/bin/python thesis/exp1/fetch_background.py --out /tmp/background
.venv-train/bin/python thesis/exp1/train_d5.py --background /tmp/background      # about 1.5 minutes
python3 thesis/exp1/run_detectors.py --corpus thesis/exp1/corpus/unseen --detectors D0,D1,D3,D3f,D5
python3 thesis/exp1/evaluate.py --corpus thesis/exp1/corpus/unseen
python3 thesis/exp1/test_public.py --background /tmp/background --detectors D1,D3,D3f,D5,D5b
```

`run_detectors.py` must not be used for D5 or D5b on the pilot corpus, nor for D5b on the unseen corpus: the final models
have seen these kinds. `train_d5.py` writes those decisions from the fold models.

Using the detector needs only the standard library: `trained_detector.detect(text, trained_detector.load(path))`. A model
file has 18 KB; a small file takes about 0.5 ms.

### Real e-mails

The main test on text that real people wrote. Data: the public Enron corpus (`corbt/enron-emails` on Hugging Face),
517,401 work e-mails of about 150 employees from 1999-2002, released by a US authority and prepared for research. There
is no formal licence; its publishers ask users to respect the privacy of the people in it. No e-mail, no secret and no
list of labelled e-mails is stored here, only counts (`outputs/emails/`) and the script (`real_emails/emails.py`).

Two samples, both labelled by Claude (an AI assistant) before it looked at any decision of a detector on them:

1. **300 of 20,000 random e-mails**, to measure false alarms. Only 2 held a secret, so this sample cannot tell how many
   secrets a detector finds. Another 19 held the access code of a telephone conference; they are left out here and counted
   as sensitive in a second table of `summary.md`.
2. **121 e-mails found by a search** for a password or login with a value, or for a number shaped like a social security or
   card number, to measure how many secrets are found. 85 held one. This sample was added when the first turned out to
   hold too few secrets, and its plan was fixed before any result was seen.

| | D1 | D2b | D3 | D3f | D4 | D5 | D5b |
|---|---|---|---|---|---|---|---|
| Harmless e-mails flagged (sample 1, estimate for 20,000) | 21.1% | 3.1% | 16.3% | 1.9% | 9.4% | 11.4% | 5.7% |
| Secrets found, of 85 (sample 2) | 64 (75%) | 72 (85%) | 25 (29%) | 11 (13%) | 85 (100%) | 50 (59%) | 48 (56%) |
| of these: passwords and keys, of 63 | 61 | 59 | 19 | 5 | 63 | 44 | 41 |
| of these: personal numbers, of 22 | 3 | 13 | 6 | 6 | 22 | 6 | 7 |

How to read this:

- **The synthetic results do not carry over, and neither does their order.** On synthetic files of new kinds the
  pre-trained model D2b was among the weakest (F1 0.63). On real e-mails it finds 85% of the secrets with 3.1% false alarms and
  beats D5b on both counts (secrets found: McNemar p < 0.0001). The rules, which were good on synthetic files, find 13-29%.
- **Large models trained on real text work best.** The language model D4 finds all 85 secrets but flags 9.4% of the
  harmless e-mails. Both are heavy: they need PyTorch or llama.cpp, one to three gigabytes of model files and, for D4, seconds per
  text. D5b is an 18 KB file that runs inside the app without extra libraries.
- **Among the light detectors the trained model carries over better than the rules.** D5b finds 48 of 85 secrets, the app's rules (D3f) 11
  (McNemar p < 0.0001), D3 25 (p = 0.0002). D5b also flags more harmless e-mails than D3f, 5.7% against 1.9%. At a
  threshold of 0.30 it would flag about as many as D3f (2.1%) and still find 41% against 13%. That threshold is read off the
  test data, so it describes the trade-off and is not a tuned setting.
- **Why secrets are missed.** The rules ask for a secret of 10 or more characters; most passwords of 1999-2002 have 5 to 8.
  D5b finds 24 of 28 short passwords that mix letters with digits, symbols or capitals, but 8 of 21 that are plain words. 18
  of the 22 personal numbers are US social security numbers, a type that is in no rule of D3 and in no training file; D5b
  finds 3 of them.
- Secrets are rare in ordinary mail (about 1 e-mail in 400 by this small sample), so for every detector nearly all flagged e-mails are
  false alarms.
- **Limits.** English work e-mails of one company, more than 20 years old; no attachments, no Lithuanian or Russian, and
  passwords shorter than today's. Labels by one AI annotator, not checked by a person. The
  annotator is itself a language model, so agreement with D4 may be too high; most
  e-mails were read in a shortened view (lines with digits or words such as "password", "login", "card"), so a secret in
  plain words could be overlooked. The search needs a keyword or a number shape, which favours D1 (it
  looks for the same words, and flags a fifth of all harmless e-mails), and secrets without either are missing. Some e-mails in the second sample are alike (nine
  come from two standard notices with new passwords), so the intervals are somewhat too narrow.

```bash
W=/tmp/emails; export HF_HUB_DISABLE_XET=1
.venv-train/bin/python thesis/exp1/real_emails/emails.py sample --work $W      # needs huggingface_hub
.venv-train/bin/python thesis/exp1/real_emails/emails.py second --work $W
.venv-models/bin/python thesis/exp1/real_emails/emails.py models --work $W     # D2b and D4, slow; the same with models2
python3 thesis/exp1/real_emails/emails.py evaluate --work $W                   # needs labels.csv and second_labels.csv in $W
```

### D5c: a later version with more kinds of passwords

All results above are for D5 and D5b, which are unchanged. D5c was made after them, and after the e-mails had been used, to
close one gap: D5b misses most notes that hold only a host, a login and a random password without a capital letter. The
reason was in its training files, where every random password had capitals. D5c is trained in the same way with five
styles of random passwords (`train_d5c.py`); it was the only variant trained. `test_d5c.py` compares the two versions
(all rows: `outputs/d5c/comparison.csv`):

| | D5b | D5c |
|---|---|---|
| Host, login, password on three lines; random password without a capital (500 made-up notes) | 23% | 84% |
| The same with blank lines, with a service name instead of the host, or with the login only | 18% | 80% |
| The same on one line | 3-5% | 31-37% |
| Word, digits and symbol as password, no host next to it | 94% | 82% |
| Pilot corpus: F1 (150 files, model that had not seen the kind) | 0.92 | 0.91 |
| Unseen file kinds: F1 (the same) | 0.84 | 0.81 |
| 250 held-out public documents flagged | 1.2% | 1.6% |
| 2,402 technical documents flagged (the half the app's rules were tuned on) | 4.2% | 4.4% |
| 2,378 technical documents flagged (the other half; run by the author of the app's content check) | 4.3% | 4.7% |
| Real e-mails: harmless ones flagged | 5.7% | 4.5% |
| Real e-mails: secrets found, of 85 | 48 | 47 |

- D5c finds `serveriai.txt` (0.28, threshold 0.18). Judged on real text the two versions are about equal, so D5c is the better
  choice for the app. It is a little weaker on the synthetic corpora: 2 and 4 fewer files found (not significant, McNemar
  p = 0.63 and 0.13).
- This compares two versions and is not an independent test of D5c: the gap, the documents and the e-mails were known when it
  was made. The password styles of the made-up notes are also in its training; the layouts are not copied from it.
- A hand-written rule for exactly this layout, next to D5b, was tried as well. It finds 87% and raised no false alarm, but
  only works when host, login and password stand on lines of their own, so it was not kept.

```bash
.venv-train/bin/python thesis/exp1/train_d5c.py --background /tmp/background
python3 thesis/exp1/test_d5c.py --background /tmp/background --emails /tmp/emails     # needs the label files
```

### Own files (optional)

`real_files/` holds a program for Windows with which a person can label up to 100 of their own files; only counts are
saved. No result depends on it. It would add what the e-mails lack: documents and tables, Lithuanian and Russian, and
today's passwords. See its README.

## Evaluation

```bash
python3 thesis/exp1/evaluate.py --corpus thesis/exp1/corpus/pilot
```

reads the manifest and every `outputs/pilot/D*.csv` and writes `outputs/pilot/results/`:
`table9_overall.csv` (TP/FP/FN/TN, precision, recall, F1 with 95% CI, F1 per language with CI,
median and mean seconds per file), `table10_per_class.csv` (recall on C1–C3 and false-positive rate
on C4–C6 with CI), `table11_paired.csv` (H1a: D3 vs D1 recall on C2; H1b: D3 vs D1, D2a and D2b
false-positive rate on C4–C5; H1c: D4 vs D3 F1; and F1 of every other
pair on all files) and `summary.md` (the same tables in Markdown, the source for Section 4.1).
Confidence intervals are percentile bootstrap intervals with 10,000 resamples of files (seed
20261219); both detectors of a pair are evaluated on the same resampled files. McNemar's test is
computed in its exact binomial form on the files where exactly one of the two detectors is correct.
The script uses only the standard library and takes about 15 seconds.

## Size of the full corpus (power)

```bash
python3 thesis/exp1/power.py
```

reads `outputs/pilot/results/table11_paired.csv` and writes `outputs/pilot/results/power.md`: the
power of the exact McNemar test (alpha 0.05, 4,000 simulated corpora per size, seed 20261220) for
the H1a, H1b and H1c comparisons at 150–900 files, using the discordant-pair proportions of the pilot
and the class proportions of Table 2, and the half-width of a 95% Wilson interval for a recall of
0.70 per class and language. The pilot gives a power of 0.45 for D3 vs D2a on C4–C5 at 150 files,
0.85 at 300 and 0.97 at 450, so Section 4.2 names 450 files as the size a conclusive test needs (150 per
language). H1c has a power of only 0.36 even at 900 files, because D3 and D4 have
almost the same F1; it is judged by its confidence interval. The pilot discordant counts
are small (7 / 1), so this is a rough guide, not a formal sample-size calculation.
