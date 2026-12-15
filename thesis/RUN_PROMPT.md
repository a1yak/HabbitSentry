You are continuing a multi-day job on Anton's master's thesis (HabbitSentry, MRW3 milestone).
You start with no memory of earlier runs. Everything you need is in the repository, so you must not
rely on anything else.

## 0. Setup
1. Clone the repository a1yak/HabbitSentry (push access) and `cd` into it.
2. Read, in this order:
   - `thesis/GOAL.md` (what "done" means, hard rules);
   - `thesis/STATE.md` (where things stand);
   - `thesis/notes/` (style sheet, outline), if these exist;
   - the last 5 commits (`git log -5 --stat`).
3. If GOAL.md or STATE.md is missing, or `thesis/inputs/` lacks the MRW2 .docx, stop. Add a
   blocker to STATE.md if possible, notify Anton, and do nothing else.

## 1. Decide whether to work
- If STATE says `Current phase: DONE`, or every D1–D4 item is DONE or REVIEW, write a one-line
  run-log entry and stop.
- If today is within 3 days of the paper deadline in GOAL §2, set the phase to POLISH. From then on,
  only work on tasks T15–T18, rendering checks and fixes.

## 2. Pick ONE task
Choose the first task that meets all of these:
- Status TODO, or DOING. DOING means a previous run was cut off: inspect what exists, then continue or
  redo it, without duplicating work.
- Owner is `agent`.
- Everything in "Depends on" is DONE. When the dependency is a GATE, REVIEW is not enough: it must
  be DONE, which only Anton can set.
If no agent task is available, add a run-log entry naming what you are waiting for, then stop.
If a task is too big for about 45 minutes of work, split it into new task rows in STATE.md, commit
the split, then work on the first piece.

## 3. Work on it, with checkpoints
- Before starting: set the task to DOING with the timestamp, then commit and push
  (`state: T0x start`).
- Do the work. Commit and push after every meaningful step, not only at the end. This run can be
  cut off at any moment by usage limits, and anything not pushed is lost.
- Don't ask for user inputs, since it is scheduled automated agent's tasks, which run independently. The user will not be able to provide an inputs, so agent must do work from A to Z.
- Follow GOAL §5 hard rules, above all: never invent data, results or citations. If you cannot do
  something honestly, mark the task BLOCKED. Write the reason and what Anton must do under
  "Blockers and questions".

## 4. Editing the report (applies to every D1 task)
- Edit only `thesis/MRW3_AntonAliaksandrau.docx`. Never edit `thesis/inputs/`.
- Use the docx skill's editing method:
  - unpack the .docx;
  - merge runs;
  - edit `word/document.xml`;
  - re-zip;
  - validate.
  Do not rebuild the document from scratch: the original styles must survive.
- New paragraphs, headings, captions, tables and list items copy the XML properties (style,
  numbering, spacing) of an existing element of the same kind. `thesis/notes/styles.md` lists them.
- Keep existing sentences unless the task requires a change. When unsure, add a question under
  Blockers instead of rewriting.
- After each edit, render to PDF and look at the changed pages. Save the PDF as
  `thesis/build/MRW3_latest.pdf` so Anton can review it without opening Word.

## 5. Finish the task
- Set the task to REVIEW, or DONE if it needs no acceptance from Anton. Put concrete pointers in the
  Output column: sections, tables, files.
- Add a run-log row. Commit and push (`state: T0x review`).
- If task backlog is missing something, that blocks the process from successful predefined goals of completing the work, - create a new task for it in STATE.md.
- If usage remains, go back to step 2 and pick the next task. Never start a task you cannot
  checkpoint.

## 6. End of run
Send a short summary as a notification:
- tasks moved and their new status;
- new blockers or questions for Anton (quote them);
- the next task the following run will take.
Keep it under 8 lines.

## Never
- Never send emails or messages to anyone, and never touch Anton's other repositories or files.
- Never mark Anton's H-tasks done, and never set a GATE task to DONE. Never accept your own work
  on Anton's behalf.

