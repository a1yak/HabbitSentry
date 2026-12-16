# Experiment 1: sensitive-data detection (pilot)

This folder holds the code and data of the Experiment 1 pilot described in Section 2.3 of the
thesis (`thesis/MRW3_AntonAliaksandrau.docx`). Everything runs locally with Python 3.9+ and the
standard library; the generator also imports the HabbitSentry v3 keyword lists from `v3/` in this
repository.

Status: the corpus generator (T08), the pilot corpus, the development set and the 20% label-check
sample (T09), and detectors D0 and D1 (T10) are ready. D3 (T11), the model-based detectors D2/D4
(T12) and the evaluation script (T13) follow; this README is extended by each of those tasks.

## Data

| Folder | Seed | Files | Use |
|---|---|---|---|
| `corpus/pilot/` | 20261216 | 150 (50 per language; Table 2 counts) | evaluation only |
| `corpus/dev/` | 20261217 | 60 (`--scale 0.4`: 20 per language) | D3 thresholds and the D4 prompt; never used for reported results |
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

D0 and D1 call the v3 code in `v3/habbitsentry/core.py` directly, so they use its keyword lists and
matching rules unchanged; nothing is tuned on the pilot. Text extraction (`detectors.extract_text`)
reads text files as UTF-8 and .docx files paragraph by paragraph.

```bash
python3 thesis/exp1/run_detectors.py --corpus thesis/exp1/corpus/pilot --detectors D0,D1
```

writes `outputs/pilot/D0.csv` and `outputs/pilot/D1.csv` (`id`, `prediction`, `seconds` = median of
3 timed runs, `evidence` = matched keywords) and `outputs/pilot/run_info.json` (Python version and
machine). The detectors receive only the path, name and content of a file, never the manifest.

Note for the analysis: class C2 is defined as "no credential keyword of v3", so D1 cannot find C2
files through credential keywords by construction; D1 can only flag a C2 file through a sensitive
keyword. This is intended (C2 measures what keyword rules miss) and must be stated when D1's recall
on C2 is reported.
