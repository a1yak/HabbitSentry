# GOAL — MRW3 milestone (written by Anton, changed only by Anton)
 
## 1. Context
- Thesis: "Automated Cybersecurity Competency Portfolio and Upskilling Plan Building, Based on Personal Computer Security Scanning Results" (VILNIUS TECH, MSc Engineering of AI).
- The app is called **HabbitSentry**.
- **Starting point: my MRW2 report**, In this Project's Context. It has the introduction, Chapter 1 (literature review) and Chapter 2 (prototype and tool evaluation).
- MRW3 turns this report into a research thesis. All work is done on a working copy, `thesis/MRW3_AntonAliaksandrau.docx`. The original is never changed.
- Inputs in Project Context and `inputs/`:
  - `supervisor_feedback.md` (the main driver of this milestone);
  - `MRW2_AntonAliaksandrau.docx` (literature and research design, with sources);
  - `HabbitSentry_v3_changes.md` (what changed in the tool after MRW2);
 
 
## 2. Deadline
- Written paper due: **[2027-01-10]** (2 days before the assessment).
- The agent stops starting new feature work 3 days before the paper deadline. After that it does only consistency, proofreading and build checks.
 
## 3. Agreed research direction
The supervisor's verdict: the engineering is fine, but the research component is missing. The tool must become the measuring instrument, and the thesis must answer research questions with experiments.
 
- **RQ1. Detection:** does local, content-aware NLP find credentials and sensitive data in personal files better than keyword rules? Includes files with credentials but no keywords, and documents that only discuss passwords. Files in EN, LT and RU.
- **RQ2. Profile validity:**
  - Does scoring with expert-derived weights (AHP) or fuzzy inference agree better with an independent expert panel than the current fixed weights?
  - Do repeated scans over time add value?
  - Self-assessment is used only as a comparison, never as ground truth.
- **RQ3. GenAI privacy:** how much can an LLM infer about a person from scan-based prompts? How do privacy-preserving pipelines (minimisation, local anonymisation, split sessions, mixed-user sessions) change that inference and the usefulness of the recommendations?
- The planned LightGBM ranker moves to future work, because there are too few labelled profiles to train it.
 
## 4. Definition of done
MRW3 is done when every item below is checked and Anton has accepted it in STATE.md.
 
**D1. Report (.docx)**
- [ ] Structure:
  - Introduction: relevance, problem, object, aim, objectives, RQs, novelty, practical value, structure.
  - Related work: the MRW2 Chapter 1, kept, plus new sections for RQ1–RQ3.
  - Methodology: research design, hypotheses, three experiments, statistics, ethics, threats to validity.
  - Technical part: the MRW2 Chapter 2, reworked into "research instrument" and updated to v3.
  - Research results.
  - Conclusions.
  - Bibliography.
- [ ] Chapter "Research results" contains real pilot results of Experiment 1 (see D2). Experiments 2–3 appear only as designs in the Methodology chapter; chapters and sections that have no results yet are left out (intermediate defence).
- [ ] The report contains no `[TBD]` markers, placeholders, plans, dates, schedules or future-work wording. It reads as a finalized thesis whose chapters are ready to defend and connect smoothly to each other. (Anton's answer to Q14, 2026-12-20; replaces "every remaining [TBD] is marked planned for semester 4".)
- [ ] Every in-text citation has a bibliography entry, and every bibliography entry is cited.
- [ ] Every new reference has been checked to exist: the DOI or URL resolves, and the authors and year are correct.
- [ ] Length: at most about 35 pages before the bibliography. Expand only with substance, never filler. Further cuts only by condensing the Chapter 1 literature review (Q15, 2026-12-20).
- [ ] Formatting is the original document's: its styles, fonts, heading numbering, "Table N." captions above tables, "Fig. N." captions below figures, APA 7, plain impersonal wording. New paragraphs copy the formatting of existing paragraphs of the same kind.
- [ ] The working copy opens without errors, and the rendered PDF was visually checked page by page.
 
**D2. Experiment 1 pilot (code + data + results)**
- [ ] Synthetic corpus of at least 150 files, in EN/LT/RU, covering classes C1–C6, with a manifest of labels. The classes are defined in the Methodology chapter.
- [ ] Detectors D0 (file-name rules), D1 (content keywords) and D3 (candidates and co-occurrence) are implemented. The model-based detectors (Presidio, GLiNER, local LLM) are added only if they can be installed. If they cannot, record that as a BLOCKER; never fake their results.
- [ ] Metrics are computed by script: P/R/F1 overall and per class and language, the McNemar test, and bootstrap confidence intervals.
- [ ] Everything is committed under `thesis/exp1/`, with a README explaining how to reproduce it.
 
**D3. Learning Materials** The work requires to compile a learning catalogue of upskilling materials for all the competency gaps. Compile such catalogue for later expert's labelling.

**D4. Presentation:** 10–12 slides for the MRW3 defence, plus a speech script of about 1 minute per slide.
 
**D5. Defence preparation:** 15 likely committee questions, each with a short answer grounded in the report.
 
## 5. Hard rules (never break)
1. **Never invent data, results, participants, experts or citations.** If something cannot be done honestly, leave it out of the report and add a BLOCKER to STATE.md (no `[TBD]` in the report, Q14).
2. Never modify anything in `thesis/inputs/`. Edit only the working copy.
3. Keep the existing MRW1/MRW2 wording unless a task requires changing it. When it must change, edit the sentence; do not rewrite whole sections.
4. Do not send anything to anyone. Do not contact the supervisor or experts, and do not post anywhere.
5. As the first point mentions not to invent data, however, it means not to imagine and put the fake numbers or anything like that in the work. If the situation asks for the data/results, create an synthetic environment, run scripts there and collect the real results from there.
6. Every change goes in a commit whose message names the task ID. The commit should be done in separate branch and pull request opened to main and the user must be notified. Branch must be created, of course, from the latest version of main, by fetching/pulling, like in standard software engineering teams.
 
## 6. Things only Anton can do (the agent lists them, never attempts them)
- Put the original files into `thesis/inputs/` (prerequisite task H00).
- Accept the restructuring outline (gate T02) before the chapters are rewritten.
- Recruit experts (Panel A ≥10 respondents, Panel B ≥3 practitioners). Collect participant scans.
- Confirm whether ethics approval is needed. Decide whether to email the supervisor the new research direction.
- Check the 20% label sample of the pilot corpus.
- Final acceptance of each deliverable.