# Future-work material from the old Section 3.7 (removed from Chapter 3 in T06b2)

Old 3.7 "Towards an AI-based recommendation model" (MRW2 Section 2.7) was removed from the
instrument chapter in T06b2, as the outline says (move and condense into Conclusions → Future work).
The full original wording stays in `inputs/MRW2_AntonAliaksandrau.docx`, Section 2.7.
T07 inserts a condensed paragraph into "Future work". Proposed text (one paragraph, keep or trim):

> The learned recommendation model planned in the previous stage is left for future work, because
> too few labelled profiles are available to train it. The design remains as planned:
> gradient-boosted decision trees such as LightGBM with a learning-to-rank objective, trained on
> (finding, candidate resource) pairs described by the posture features, the severity of the finding
> and the attributes of the resource, with relevance labels from experts; topic filtering by
> competency gap precedes ranking, and experience is approximated by proxy features already in the
> scan, such as a password manager or the number of controls in place. It would be validated by
> ranking measures such as Precision@k and nDCG@k against expert labels, with the rule baseline as
> the comparison. The learning catalogue of D3 provides the candidate resources and their labels.
> Two extensions of measurement planned in the previous stage also remain future work: a
> behaviour-logging module that records how security-relevant actions change over time, and
> richer file-structure features, such as clustering of file content within folders and similarity
> between file titles.

Dropped (now covered elsewhere): the self-assessment validation idea (now H2c in Experiment 2,
as a comparison only) and the descriptive statistics of collected vectors (Chapter 4 reports the
data actually collected).
