# MRW3 defence: 15 likely committee questions with short answers (task T21, GOAL D5)

Every answer is grounded in the working copy of the report (`thesis/MRW3_AntonAliaksandrau.docx`, state after T18e,
2026-12-19; section numbers updated after T25/T26 on 2026-12-20); section and table numbers refer to it. Numbers are copied from the report, not recomputed.
T27 (2026-12-20): answers aligned with the finalized report (no pending items or plans).
2027-01-01: updated for the GLiNER and language-model results, the label check and the new table numbers, and for the
report wording after Anton's review (no "pilot"; Experiments 2 and 3 are described as designs).
Plain names are used as on the slides; the report's codes are given in brackets for follow-up questions.

---

**1. What is the research contribution, if HabbitSentry already existed after MRW2?**
The tool is now the measuring instrument, not the result. The thesis tests three assumptions the prototype made:
that keyword rules find sensitive files, that fixed weights on one scan reflect competency, and that sending scan
results to GenAI is harmless. Each is turned into a research question with its own experiment and an independent
reference (Introduction; Section 2.1; Table 2).

**2. Why a synthetic corpus instead of real files?**
No labelled corpus of personal documents in Lithuanian, Russian and English was found, and real files with
credentials cannot be collected or shared without exposing their owners (Section 2.3, Section 1.8). Synthetic files
give labels known by construction. The cost is lower realism, which is listed as a threat to validity (Section 2.8).

**3. You wrote both the corpus templates and the context detector. Is the comparison not biased?**
It can favour the context detector (D3), and the report says so (Sections 2.8 and 4.2). Three measures reduce the
risk: the templates were written before the detectors were tuned, D3's thresholds were set on a separate development
set with a different seed, and the 150 files were used only for evaluation. Every file was checked by script against
the rules of its class, and I read a sample of 30 files and found no wrong label; the labels were visible to me,
so this confirms them but is not an independent annotation (Section 4.1). On real files the F1 is expected to be lower.

**4. Part of the keyword-free result is built into the corpus. Why is H1a still meaningful?**
The class "password without any keyword" (C2) is defined by the absence of the instrument's keywords, so keyword
search finding 0 of 30 is by design. The test therefore measures the size of this blind spot, which exists in real
notes (host, login and password on separate lines), and shows that a context detector closes it: 28 of 30 found,
difference 0.93 with a lower bound of 0.83 against a threshold of 0.25 fixed in advance (Section 4.1; Table 10).

**5. What exactly does the context detector do?**
It finds high-recall candidates with patterns and token entropy (host names, e-mail addresses, identifier-like and
high-entropy tokens) and flags a file when a host or service, an identifier and a secret-like token occur within a
few lines of each other, or when a structured identifier with valid check digits is found (Section 2.3). The idea
follows the secret–asset pairing of AssetHarvester (Basak et al., 2025).

**6. Did you test a trained AI model, and why not simply use one?**
Yes, two, both running on the computer's own processor. GLiNER (D2b) reached F1 0.78: it found most sensitive files
but flagged all 24 documents that only discuss passwords. A small local language model (D4, Qwen3-4B) reached F1 0.87,
the same as the context detector, but in the opposite way: it found every sensitive file (recall 1.00) and raised more
false alarms (precision 0.77 against 0.97). It needs about 1.9 s per file, about 8,000 times more than the context
detector. So the context detector suits a first scan with few false alarms, and the language model a slower check where
a missed file is worse than a false alarm. Only one small model and one prompt were tested (Sections 4.1 and 4.2, Table 8).

**7. With 150 files, how much can Experiment 1 show?**
Only large differences. With 5–12 files per class and language, one recall value has a 95% interval of about
±0.25, so per-class and per-language results are estimates, not tests (Sections 2.3 and 4.2). The comparisons
with keyword search and GLiNER already have a power close to 1. A simulation from the discordant pairs gives power 0.45 at 150 files, 0.85 at 300 and 0.97 at 450
for the comparison with Presidio, which explains why that one result is inconclusive (Section 4.2).

**8. Why McNemar's test and bootstrap intervals?**
All comparisons are paired: the detectors run on the same files. McNemar's test uses only the files on which two
methods disagree, and the percentile bootstrap (10,000 resamples of files) keeps the pairing when estimating
intervals of F1 and of differences (Section 2.6). A non-significant result is read as inconclusive, not as equality.

**9. Why is the result against Presidio "inconclusive" if the interval excludes zero?**
On the tricky files the false-alarm rate was 0.05 for the context detector and 0.21 for Presidio; the bootstrap
interval of the difference excludes zero, but McNemar's test on 7 against 1 discordant files gives p = 0.07. Because
the hypotheses were tested with McNemar's test as fixed in advance, the honest reading is inconclusive (Section 4.1).

**10. Why not use self-assessment as the reference for the competency profile?**
Self-reports of security behaviour agree poorly with observed behaviour, and less knowledgeable users may rate
themselves highly (Section 1.9). Self-assessment is therefore only a comparison condition (hypothesis H2c); the
reference is the blind median rating of an independent practitioner panel (Sections 2.1 and 2.4).

**11. Why two expert panels, and are three raters enough?**
Separating the panel that sets the weights and fuzzy rules (panel A, at least 10) from the panel that rates profiles
(panel B, at least 3 practitioners) avoids judging a model by its own authors. 30–40 profiles and at least three raters
follow the guideline of Koo and Li (2016) for reliability studies; the panel's own agreement (ICC) is reported because
no model can agree with the experts better than they agree with each other (Section 2.4).

**12. Why AHP for domains but BWM for features, and how is consistency handled?**
Four domains need only six AHP comparisons; within domains BWM needs fewer comparisons than AHP (Rezaei, 2015).
Judgements with a consistency ratio above 0.10 are returned or excluded (Saaty, 2008), the share excluded is
reported, and the rest are aggregated with the geometric mean (Section 2.4).

**13. How is privacy protected for volunteers and for the GenAI experiment?**
Only Experiment 2 uses real data. Volunteers accept a consent screen; the scan runs locally and offline and stores
only counts and findings, with no file contents, names, passwords, web addresses or user names; the participant sees
the full data file before sharing and can withdraw by a random ID (Section 2.7; Section 3.6). Experiment 3 sends
only synthetic personas to cloud models.

**14. How is the privacy–utility trade-off of Experiment 3 measured?**
An attacker model guesses persona attributes from what each set-up sends (full report, minimised, anonymised on the
device, split sessions, mixed users); privacy is top-1 and top-3 accuracy against the majority-class baseline. Utility
is rated by panel B (actionability, efficacy, comprehensibility; incorrect advice flagged) and measured as nDCG@5. The
set-ups are compared with paired tests, Cochran's Q and McNemar with Holm correction (Sections 2.5 and 2.6).

**15. What happened to the learning-to-rank recommender planned in MRW2?**
It is not part of the research design, because too few labelled profiles are available to train it. The upskilling plan
uses methods that need no training data: a fuzzy system sets the user's level in each area, a ranker orders the problems
by severity and the learning resources by fit to that level, and an explainer gives the reason for each choice
(Section 3.8, Table A3). The resources come from a catalogue of 47 items for all twelve competency gaps (Section 3.7,
Table 7). The fuzzy rules and weights are my proposal. They are separate from the fuzzy variant S2 of Experiment 2, whose
rules are agreed with experts (Section 2.4).

---

### Facts to have ready
- Instrument re-validation (Section 3.5.6, Table 5): 33/0/0 (found / false alarms / missed) in 20 environments;
  26/0/0 in the 16 file, browser and password environments (Linux) and 7/0/0 in the 4 device-posture environments
  (Windows 11 virtual machine, administrator rights); 48/48 file names. BitLocker was not active in the virtual
  machine, so the four environments test the disk-encryption finding only for a disk without active protection.
- Experiment 1 F1: context detector 0.87 [0.80, 0.92]; local language model 0.87 [0.82, 0.92]; GLiNER 0.78 [0.70, 0.84];
  keyword search 0.50; Presidio 0.49; file-name rules 0.32 (Table 8). Context detector: precision 0.97, recall 0.79; F1 0.86 / 0.87 / 0.87 in EN / LT / RU.
- What counts as sensitive (Section 2.3): passwords and other credentials, and identifiers that can be misused directly
  (personal code, passport, bank account, card number). Names, contact details, a login without its password, UUIDs,
  serial numbers and hashes do not count on their own.
- Severity weights 30 / 18 / 10 / 5; screen-lock threshold 900 s (Sections 2.8 and 3.4).
