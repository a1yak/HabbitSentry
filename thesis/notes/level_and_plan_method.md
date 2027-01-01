# User level and ranked upskilling plan: method as built

Source for the report section. It describes HabbitSentry 3.1.0 (`v3/habbitsentry/levels.py`, `v3/habbitsentry/plan.py`).
The code is authoritative: fuzzy sets and rules are in `VARIABLES`, `OUTPUT` and `RULE_BASE`, ranking weights in
`MATCH_POINTS`. Version 3.2.0 adds the optional content check: `content_check_method.md`.

**Status of the numbers.** The fuzzy sets, the rules and the ranking weights are the author's proposal. They have not been
derived from or confirmed by experts, and the levels have not been compared with expert judgement. No model is trained
and no language model is used.

## Level (fuzzy inference)
- One Mamdani system (Mamdani & Assilian, 1975) per domain. Inputs are the scan features, not the hygiene score.
  The fixed-weight score S0 is unchanged and is still shown, so both can be computed for the same scan.
- Inputs with a baseline threshold *t* (screen lock 900 s, 8 extensions, 100 Desktop files): fully *low* up to *t*,
  *mid* peaks at 2*t*, fully *high* from 3*t*. Counts that the baseline flags from the first item: *none* at 0, *few*
  peaks at 1, *many* from 5. Firewall, disk encryption, Safe Browsing and password manager are on/off.
- 22 rules: 5 device, 4 browser, 6 files, 7 passwords. Within a domain they are complete and do not overlap.
- AND = minimum, aggregation = maximum, defuzzification = centroid on 0-100. Output sets: Beginner (full to 20, zero
  at 50), Intermediate (peak at 50), Expert (zero at 50, full from 80). The level is the set with the highest
  membership at the centroid, and the memberships are kept. The centroid ranges from 18.4 to 81.6, not 0 to 100,
  which matters if it is mapped to the five expert levels of Experiment 2.
- A check that could not be collected takes its best value, as in S0. With fewer than half of the checks of a domain the
  result is "Not enough data".
- Overall level: unweighted mean of the domains, at most one level above the weakest domain.

## Ranker
- One step per competency gap. Priority (0-100) = severity weight of the most serious finding x (1 + need) / 60 x 100,
  with the S0 weights 30, 18, 10, 5 and need = 1 - centroid / 100 (0.5 when
  the domain has no level). Severity always dominates; the need orders gaps of
  equal severity.
- Two resources per step, by match (0-100): level 45, topic 25, language 20, browser 5, length 5. The level part weights
  the distance between resource level and user level by the fuzzy memberships. Resources for another operating system
  are left out. The catalogue's "Advanced" is the app's "Expert".

## Explainer
- For each level: the strongest rule behind it and the memberships. For each step: why it has its place. For each
  resource: why it was chosen. The sentences are generated from the values used in the calculation, and the points are
  stored in the report.

## Checks (`v3/validation/level_cases.py`, run with every build)
- 25 level cases and 2 overall cases give the level that the rule base is meant to give.
- On a grid of input values, making one input worse never raises the level.
- Changing one feature at a time, a level below Expert always comes with a finding in that domain.
- Findings and S0 scores of the sixteen automated scenarios are the same as in version 3.0.1.
- These checks show that the calculation works as specified. They do not show that the levels are right.

## Limits
- A level describes the settings and habits on one computer, not all of a person's knowledge.
- Password reuse is inferred from repeated user names, because passwords are never read.

## Participant ID and data file
- The random ID is stored in the user profile when a data file is saved, and is reused by later scans. "Use a new ID" on
  the last screen deletes it. Consent text 1.1, data file schema v2 (adds `user_levels`).
- Report text that no longer matches: Section 3.2 says the ID is created anew at every start, and Sections 3.4 and 3.7
  describe a generic module per gap.
