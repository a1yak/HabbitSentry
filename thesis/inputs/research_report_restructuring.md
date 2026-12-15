# Restructuring the HabbitSentry Thesis into an AI Research Study: Literature, Methods and Research Design

The literature supports one change: keep HabbitSentry as the measurement instrument, and build the thesis around three falsifiable experiments. The first compares content-aware local NLP with keyword rules for credential detection. The second validates competency scores against an independent expert panel, with expert-derived (AHP/BWM) weights and an exploratory static-versus-temporal comparison. The third measures how much an "attacker" LLM can infer about a user from scan-based prompts under different privacy-preserving pipelines. Each of these can be done on a CPU laptop within a semester. Each also has a published benchmark protocol to copy: SecretBench and the Basak et al. tool comparison for secret detection, Koo and Li's ICC guidance for expert agreement, and Staab et al.'s attribute-inference set-up with the SynthPAI dataset for LLM privacy.

## TL;DR

- **Detection (A):** Keyword and regex tools fail in both directions. In a benchmark of nine secret scanners, Basak et al. found that no tool achieved both high precision and high recall; the best precision was 75% (GitHub Secret Scanner), and recall for that tool was only 6%. Off-the-shelf PII models such as Presidio and GLiNER also produce many false positives. The thesis should test a hybrid local pipeline (entropy/regex candidates, then a GLiNER-type NER model, then a small local LLM or fine-tuned classifier for "contains" versus "about") on a synthetic, labelled, Lithuanian/Russian/English corpus that includes hard negatives.
- **Validity (B, C, D):** Self-report is not a valid ground truth. In a six-week study of 122 people, Wash et al. found non-zero self-report/behaviour correlations only for a small number of behaviours (the strongest was r = 0.31, for self-reported good passwords against measured password entropy). Across 131 monitored home machines, Forget et al. found that users with greater security engagement did not necessarily have more secure computer states. Use two separate expert panels: panel A supplies AHP/BWM weights (consistency ratio < 0.10), and panel B blind-rates scan profiles and recommendations. Measure agreement with ICC/weighted kappa, and compare static and static+temporal features with paired tests.
- **GenAI privacy (E):** LLMs already infer personal attributes from text at up to 85% top-1 accuracy (Staab et al., ICLR 2024). A local-model-as-proxy design (PAPILLON) kept response quality on 85.5% of queries with 7.5% leakage. Reuse the SynthPAI-style protocol: synthetic personas with known attributes, an attacker LLM, and top-1/top-3 inference accuracy plotted against expert-rated recommendation utility across pipelines (raw, minimised, locally anonymised, split sessions, mixed-user sessions).

## Key Findings

1. **The supervisor's poster (DAMSS 2026, ID IV-08)** is by Faustas Litvinaitis and Simona Ramanauskaitė: "Structuring Cybersecurity Hygiene Indicators: Automated Assessment Complexity, Data Privacy and Indicator Prioritisation". It was presented in Poster Session IV ("Applied Data Science, Optimization and Security") on 27 November 2026.\[1\] **I could not retrieve the poster PDF.** The fetch tool rejected the URL, and neither web search nor the student's Google Drive returned the file. So I cannot confirm its MCDM technique, criteria, expert numbers or evaluation; the student must read it directly. The title alone indicates that it classifies hygiene indicators on three axes: how hard each is to assess automatically, how privacy-invasive its collection is, and its priority. That maps directly onto HabbitSentry's 16 features (see Topic 4).
2. **Keyword or regex detection is a known weak baseline, not a straw man.** Basak et al. found that the best open-source scanner (Gitleaks) reached 88% recall but only 46% precision. They traced errors to generic regexes and incomplete rulesets.\[2\]\[3\]
3. **Off-the-shelf PII detectors are imprecise on real text.** In the PII-TRACE benchmark (2026 preprint), Presidio reached character-level precision of 0.045 at recall of 0.762.\[4\] Fine-tuning a GLiNER model on 2,849 clinical-note instances raised precision to 0.979 and micro-F1 to 0.980, and the model ran on a standard laptop without a dedicated GPU (Shivaprakash et al., preprint arXiv:2510.19346). **Domain-specific fine-tuning or a contextual second stage is what moves precision.**
4. **Self-report is not a trustworthy ground truth.** In a six-week field study of 122 people, Wash, Rader and Fennell found non-zero self-report/behaviour correlations only for a small number of behaviours, mostly regular, specific actions; the strongest, r = 0.31, was between self-reported good-password use and measured password entropy. In a survey of 3,500 participants from seven countries, Sawaya et al. found that actual knowledge influenced behaviour much less than users' self-confidence in their security knowledge.
5. **Behavioural, temporal data has predictive value, but the evidence is mixed.** Canali et al. predicted users' risk class with up to 87% accuracy from three months of browsing telemetry covering more than 100,000 users. In Forget et al.'s Security Behavior Observatory (data from 131 participant machines by March 2016), participants with greater security engagement did not necessarily have more secure computer states. Whether temporal data improves on a snapshot is therefore an open, testable question, which suits a thesis.
6. **LLM profiling is an empirically measured threat with ready-made protocols.** Staab et al. showed LLMs inferring location, income, sex and other attributes at up to 85% top-1 and 95.8% top-3 accuracy, at 100× lower cost and 240× less time than humans. SynthPAI (NeurIPS 2024 Datasets and Benchmarks) supplies 300 synthetic profiles and more than 7,800 labelled comments as a privacy-safe template.\[5\]\[6\]\[7\]
7. **Recommendation quality must be rated by experts on defined axes.** Redmiles et al. evaluated 374 advice imperatives with 1,586 users and 41 professional security experts, on comprehensibility, perceived actionability and perceived efficacy. Chen et al. found that ChatGPT and Bard wrongly supported popular security misconceptions at an average error rate of 21.3%.\[8\]\[9\]

## Supervisor's reference: DAMSS 2026 poster (point C)

**Reference (APA 7):**
Litvinaitis, F., & Ramanauskaitė, S. (2026, November 27). *Structuring cybersecurity hygiene indicators: Automated assessment complexity, data privacy and indicator prioritisation* [Poster presentation, ID IV-08]. 17th Conference on Data Analysis Methods for Software Systems (DAMSS 2026), Druskininkai, Lithuania. https://www.mii.lt/damss/files/posters_2026/id_4-08.pdf \[1\]

**Possibly also citable:** the DAMSS 2026 abstract book (ed. J. Bernatavičienė, Vilnius University Proceedings, reported DOI 10.15388/DAMSS.17.2026).\[10\] It likely contains a short abstract of IV-08. My subagent took this DOI from the Vilnius University journals landing page; I did not open the PDF.

**What can and cannot be said:** The method, criteria, MCDM technique and evaluation are **not verified**. The student should download the PDF and extract four things:
- the indicator list;
- the scoring scales for "automated assessment complexity" and "data privacy";
- the prioritisation method (for example AHP, BWM or TOPSIS) and how many experts took part;
- any consistency or validation statistics.

For context only: earlier work co-authored by Ramanauskaitė (Kaušpadienė, Ramanauskaitė & Čenys) weighted ISO/IEC 27001 control domains with AHP pairwise comparisons and a consistency-ratio threshold of 0.1.\[11\] This suggests that AHP-style expert weighting is a method the supervisor will recognise, but it is not evidence about IV-08.

**How to use it:** Re-describe each of HabbitSentry's 16 features on the poster's three axes:
1. Automation complexity: is it directly measurable, inferable, or only measurable with elevation?
2. Privacy cost: does it use metadata only, file names, file content, or credential stores?
3. Expert priority.

The two expert panels described below can then supply priorities.

## Topic 1 — Local NLP/ML for sensitive-data and credential detection

### Key sources
- **Basak, S. K., Neil, L., Reaves, B., & Williams, L. (2023).** SecretBench: A dataset of software secrets. In *2023 IEEE/ACM 20th International Conference on Mining Software Repositories (MSR)* (pp. 347–351). IEEE. https://doi.org/10.1109/MSR59073.2023.00053 \[12\]
  SecretBench contains 97,479 candidate secrets, manually labelled, from 818 public GitHub repositories. Only 15,084 are true secrets (about 15%). It covers 49 languages and 311 file types.\[13\] The candidates were produced by Gitleaks and TruffleHog, so the benchmark is biased toward those tools.\[14\] The low true-positive share is itself evidence of the false-positive problem.
- **Basak, S. K., Cox, J., Reaves, B., & Williams, L. (2023).** A comparative study of software secrets reporting by secret detection tools. In *2023 ACM/IEEE International Symposium on Empirical Software Engineering and Measurement (ESEM)*. IEEE. https://doi.org/10.1109/ESEM56168.2023.10304853 \[3\]
  The authors evaluated nine tools on SecretBench. By precision, the best were GitHub Secret Scanner (75%), Gitleaks (46%) and Commercial X (25%). By recall, the best were Gitleaks (88%), SpectralOps (67%) and TruffleHog (52%). GitHub Secret Scanner's recall was only 6%. They attribute errors to generic regexes and incomplete rulesets, which mirrors the supervisor's "serveriai.txt" critique.\[2\]\[3\]\[15\]
- **Basak, S. K., Neil, L., Reaves, B., & Williams, L. (2022).** What are the practices for secret management in software artifacts? In *2022 IEEE Secure Development Conference (SecDev)*. IEEE. https://doi.org/10.1109/SecDev53368.2022.00026 \[16\]
  A grey-literature review of secret-management practices, such as environment variables and secret managers.\[17\] Useful as the source of "correct behaviour" for the learning modules.
- **Basak, S. K., et al. (2024).** *AssetHarvester: A static analysis tool for detecting secret-asset pairs in software artifacts* (arXiv:2403.19072). https://doi.org/10.48550/arXiv.2403.19072 *(full author list to be copied from arXiv)*
  The tool detects which asset (for example a database host) a secret protects, reaching 97% precision, 90% recall and 94% F1 on 1,791 secret–asset pairs.\[2\] This is the closest published analogue to the supervisor's "hostname + login + password" pattern: co-occurrence of a host, an identity and a secret is a stronger signal than any single token.
- **Meli, M., McNiece, M. R., & Reaves, B. (2019).** How bad can it git? Characterizing secret leakage in public GitHub repositories. In *Proceedings of the Network and Distributed System Security Symposium (NDSS 2019)*.\[18\] Internet Society. https://doi.org/10.14722/ndss.2019.23418
  A six-month real-time scan plus a snapshot of 13% of public repositories found leakage in more than 100,000 repositories; the search collection gathered a median of 4,258 and 1,793 unique candidate secrets per day. The authors used pattern matching followed by validation filters (entropy, word and pattern heuristics). This is the classic "candidate generation, then filtering" architecture.
- ***Secret breach detection in source code with large language models* (2025).** arXiv:2504.18784 *(author list to be copied from arXiv)*. This paper evaluates LLM-based secret detection and reviews earlier ML approaches: regex-derived datasets with entropy and character-pattern features, deep learning for textual passwords, and contextual embeddings for secrets in issue reports.\[17\] Treat it as a preprint.
- **Knowledgator. (2025).** *gliner-pii-base-v1.0* [Model card]. Hugging Face. https://huggingface.co/knowledgator/gliner-pii-base-v1.0
  The vendor reports precision/recall/F1 for edge, small, base and large variants: 78.96/72.34/75.50 (edge), 79.28/82.78/80.99 (base) and 87.42/79.4/83.25 (large). urchade/gliner_multi_pii-v1, a multilingual model, scores 79.19/74.67/76.86.\[19\] These are vendor numbers, not peer-reviewed.
- ***GLiNER2-PII: A multilingual model for personally identifiable information extraction* (2026).** arXiv:2605.09973. On the legal and medical subsets of a benchmark, it reaches recall of 0.722 and 0.681 respectively, against 0.308–0.431 for other GLiNER variants. The multilingual GLiNER PII model had the highest precision (about 0.48–0.52) but the lowest recall (about 0.31).\[20\] The precision/recall trade-off between models is large.
- ***PII-TRACE: A benchmark for context-aware PII detection in multi-turn LLM conversations* (2026).** arXiv:2609.22200. At character level, Presidio scored P=0.045 and R=0.762, GLiNER2-PII P=0.211 and R=0.475, and NVIDIA GLiNER-PII P=0.261 and R=0.785. Consistent detection of repeated mentions collapses as the number of mentions grows.\[4\] In short, off-the-shelf PII models over-flag heavily.\[21\]
- **Shivaprakash, P., Shukla, L., Mukherjee, A., Chand, P., & Murthy, P. (2025).** *Local obfuscation by GLiNER for impartial context aware lineage: Development and evaluation of PII removal system* (arXiv:2510.19346). The authors fine-tuned a modern-gliner-bi-large-v1.0 model on 2,849 instances of clinical notes from a psychiatric hospital. On 376 test instances it reached precision 0.979 and recall 0.981 (overall micro-F1 0.980), against Presidio (0.134/0.655), Azure (0.391/0.702) and zero-shot Llama-3.3-70B (0.779/0.776), and it ran on a standard laptop without a dedicated GPU. **A small, locally deployable model with modest in-domain fine-tuning beats rule-based Presidio and zero-shot LLMs.**
- ***OpenAI Privacy Filter: A cross-lingual, cross-domain PII evaluation across 32 benchmarks* (2026).** arXiv:2608.02616. Reports that roughly 100–500 labelled examples is the point at which fine-tuning overtakes zero-shot on synthetic PII, and that **non-Latin scripts cause failure** of that filter. This matters for Russian (Cyrillic) text. Presidio's spaCy-based NER struggles with culturally variable entities such as PERSON and ADDRESS.\[22\]
- **Microsoft. (n.d.).** *Presidio* [Computer software]. https://github.com/microsoft/presidio. An open-source framework combining regex recognisers with spaCy NER. It is a reasonable baseline, but see the precision figures above.

### Reusable methods and metrics
- **Architecture for the supervisor's example.**
  - Stage 1 generates candidates with high recall: Gitleaks/detect-secrets-style regexes, a Shannon-entropy threshold on tokens, and patterns for hostnames, URLs and emails. The string "kskgs98d7&^%asfdlsdkjf" has high entropy, and "karambola.serveriai.lt" is an FQDN.
  - Stage 2 is a **co-occurrence feature**, as in AssetHarvester: a host, an identifier-like token and a high-entropy token appearing within k lines of each other.
  - Stage 3 is a **contextual classifier** that labels a whole file "contains credential" or "discusses credentials". Options are a fine-tuned small multilingual encoder (for example XLM-R-base or a GLiNER variant) or a 1–8B local LLM via Ollama, prompted with a strict JSON output schema.
  - The "about passwords" false positive (a password-policy document) is exactly what stage 3 is for. Build explicit **hard negatives** for it: policy documents, tutorials and password-generator outputs inside how-to text.
- **Dataset.** Generate about 600–1,000 synthetic files in English, Lithuanian and Russian, using templates plus a local LLM, then hand-verify the labels. Balance the classes:
  - true credentials with no keywords;
  - credentials with keywords;
  - documents about credentials;
  - benign high-entropy text (hashes, UUIDs);
  - ordinary documents.
  Add a SecretBench subset only for the code/config slice. Report file-level and span-level P/R/F1, plus a PR-AUC curve.
- **Feasibility on a CPU.** Regex, entropy and GLiNER-small or base run easily on a CPU. Fine-tuning a roughly 200M-parameter encoder on about 1,000 short files is feasible on a CPU in hours, or for free on Colab. A 4-bit quantised 3–8B model in Ollama runs at a few tokens per second on a CPU. That is acceptable for classifying about 1,000 short files overnight if outputs are capped at a short JSON label. Keep everything local: this is part of the privacy argument.
- **Multilingual.** spaCy provides Lithuanian and Russian pipelines. GLiNER multi-PII models are multilingual but weakly evaluated on Lithuanian. Report results **per language**, because the OpenAI Privacy Filter evaluation found failures on non-Latin scripts.\[22\] Lithuanian-specific resources are emerging (for example, DAMSS 2026 posters on benchmarking LLMs in Lithuanian and on a Lithuanian E5 embedding model), which supports Lithuanian as a stated contribution.

## Topic 2 — Measuring competency and behaviour: self-report versus actual behaviour

### Key sources
- **Egelman, S., & Peer, E. (2015).** Scaling the security wall: Developing a Security Behavior Intentions Scale (SeBIS). In *Proceedings of the 33rd Annual ACM Conference on Human Factors in Computing Systems (CHI '15)* (pp. 2873–2882). ACM. https://doi.org/10.1145/2702123.2702249 \[23\]
  SeBIS has 16 items in four sub-scales (device securement, password generation, proactive awareness, updating), on a 5-point never–always scale. It was built from the most common expert advice.\[24\]\[25\]\[26\] It measures **intentions**, which is why it is useful as a comparison instrument, not as ground truth.
- **Egelman, S., Harbach, M., & Peer, E. (2016).** Behavior ever follows intention? A validation of the Security Behavior Intentions Scale (SeBIS). In *Proceedings of the 2016 CHI Conference on Human Factors in Computing Systems*.\[27\] ACM. https://doi.org/10.1145/2858036.2858265 \[23\]
  Three experiments correlated the SeBIS sub-scales with relevant observed behaviours and found that SeBIS predicts *certain* behaviours.\[23\]\[27\]\[28\]
- **Parsons, K., Calic, D., Pattinson, M., Butavicius, M., McCormac, A., & Zwaans, T. (2017).** The Human Aspects of Information Security Questionnaire (HAIS-Q): Two further validation studies. *Computers & Security, 66*, 40–51.\[29\] https://doi.org/10.1016/j.cose.2017.01.004 \[30\]
  In 112 students, higher HAIS-Q scores went with better performance in a lab phishing task (convergent validity). Factor analysis in 505 working Australians supported construct validity.\[31\]\[32\] HAIS-Q covers seven focus areas, including password management, internet use and information handling.\[29\]
- **Wash, R., Rader, E., & Fennell, C. (2017).** Can people self-report security accurately? Agreement between self-report and behavioral measures. In *Proceedings of the 2017 CHI Conference on Human Factors in Computing Systems* (pp. 2228–2232).\[33\] ACM. https://doi.org/10.1145/3025453.3025911
  A six-week field study of 122 subjects. Only a small number of behaviours, mostly regular and specific actions, had non-zero self-report/behaviour correlations; the strongest was r = 0.31, between self-reported "use good passwords" and measured average password entropy. Several important security behaviours were not salient enough to self-report accurately. **This is the citation for the supervisor's point C.**
- **Sawaya, Y., Sharif, M., Christin, N., Kubota, A., Nakarai, A., & Yamada, A. (2017).** Self-confidence trumps knowledge: A cross-cultural study of security behavior.\[27\] In *Proceedings of the 2017 CHI Conference on Human Factors in Computing Systems* (pp. 2202–2214). ACM. https://doi.org/10.1145/3025453.3025926
  In a SeBIS-based survey of 3,500 participants from seven countries (500 per country), actual knowledge influenced behaviour much less than self-confidence in one's security knowledge. This supports the supervisor's "novices rate themselves as experts" concern.
- **Bitton, R., et al. (2019/2020).** *Evaluating the information security awareness of smartphone users* (arXiv:1906.10229). https://arxiv.org/abs/1906.10229 *(also published at CHI 2020; verify the final DOI)*
  This is the closest methodological template for HabbitSentry. Experts use **AHP** to weight measurable criteria for each attack class, and a framework then **measures the criteria on the user's device** to compute an awareness score.\[34\] In other words: expert weights + measured behaviour = score.

### Reusable methods and metrics
- Administer SeBIS (16 items, about 3 minutes) and optionally HAIS-Q, **only as a secondary comparison**. The hypothesis is that the correlation between self-report and the scan-based score will be weak and that expert ratings will agree with the scan better than self-report does. That turns the supervisor's concern into a measured result.
- **Competency frameworks to structure the "portfolio" (cite the official documents and verify the DOIs):**
  - DigComp 2.2 (Vuorikari, Kluzer & Punie, 2022, JRC). Competence area 4, "Safety": 4.1 protecting devices, 4.2 protecting personal data and privacy, plus proficiency levels.
  - ENISA's European Cybersecurity Skills Framework (ECSF, 2022). Professional role profiles; less suited to citizens.
  - NIST SP 800-181r1, the NICE Framework (2020). Task/knowledge/skill statements.
  The recommendation is to map HabbitSentry's four domains to DigComp 4.1 and 4.2 and to report proficiency bands rather than a 0–100 number. (These framework documents were not retrieved in this research session; verify the references in the official repositories.)

## Topic 3 — Longitudinal measurement and static versus dynamic data

### Key sources
- **Forget, A., Pearman, S., Thomas, J., Acquisti, A., Christin, N., Cranor, L. F., Egelman, S., Harbach, M., & Telang, R. (2016).** Do or do not, there is no try: User engagement may not improve security outcomes. In *Twelfth Symposium on Usable Privacy and Security (SOUPS 2016)* (pp. 97–111). USENIX Association. https://www.usenix.org/system/files/conference/soups2016/soups2016-paper-forget.pdf \[35\]
  The Security Behavior Observatory (SBO) collected machine configurations and behaviour from participants' home computers, combined with interviews. With data from 131 participant machines (as of March 2016), participants with greater engagement in security and maintenance **did not necessarily have** more secure computer states. *Note: this paper is from SOUPS 2016, not 2019.*
- **Forget, A., Komanduri, S., Acquisti, A., Christin, N., Cranor, L. F., & Telang, R. (2014).** *Security Behavior Observatory: Infrastructure for long-term monitoring of client machines* (Technical Report CMU-CyLab-14-009). Carnegie Mellon University. The SBO was a client–server design for collecting data from a panel of hundreds of participants over several years.\[36\] It is the architectural precedent for repeated HabbitSentry scans.
- **Canali, D., Bilge, L., & Balzarotti, D. (2014).** On the effectiveness of risk prediction based on users browsing behavior. In *Proceedings of the 9th ACM Symposium on Information, Computer and Communications Security (ASIA CCS '14)* (pp. 171–182). ACM. https://doi.org/10.1145/2590296.2590347 \[37\]
  Three months of antivirus telemetry covering more than 100,000 users. Machine learning predicted the risk class from browsing behaviour alone with up to 87% accuracy. The more a user browses, the higher the risk.\[37\]\[38\]
- **Lévesque, F. L., et al. (2014).** Risk prediction of malware victimization based on user behavior. *(Data from 50 users over four months; 12 features; neural network up to 80% accuracy at predicting infection likelihood.\[38\] Seen only as a secondary snippet; verify the venue, MALWARE 2014, and the DOI before citing.)*
- **Sharif, M., et al. (2018).** Predicting impending exposure to malicious content from user behavior. In *Proceedings of the ACM SIGSAC Conference on Computer and Communications Security (CCS '18)*.\[39\] *(Seen in reference lists; verify the DOI.)* Short-window behavioural sequences predicted imminent exposure. This is the strongest evidence that **temporal features add signal**.

### Reusable methods and metrics
- **Dynamic features from repeated scans:** a per-feature change indicator Δ; time-to-remediation, in days from a finding until it is fixed; volatility (how many state flips); trend (slope of the domain score); recurrence (whether a fixed issue reappears); and a "hygiene half-life". Keep them interpretable.
- **Test of whether dynamic data is worth the effort.** Fit the same model (for example ordinal logistic regression or a small gradient-boosted model) with static features and with static+dynamic features, predicting **expert-panel ratings** (Topic 5). Compare the paired per-subject errors (Wilcoxon signed-rank), or compare the agreement statistics using bootstrap confidence intervals of the difference. Report the effect size, not only p-values.
- **Feasibility.** Real longitudinal data for 4 weeks with about 10–20 volunteers is a pilot, not a definitive result. Complement it with **simulated trajectories**: scripted synthetic environments where firewall, encryption and file states change according to defined "persona dynamics" (improver, decliner, oscillator). In those, the ground truth is known by construction. State clearly that real-user effects are exploratory.

## Topic 4 — MCDM and fuzzy logic for security scoring

### Key sources
- **Bitton et al. (2019/2020)** (above): AHP weights per attack class, combined with on-device measured criteria.\[34\] The direct template.
- **Rezaei, J. (2015).** Best-worst multi-criteria decision-making method. *Omega, 53*, 49–57. https://doi.org/10.1016/j.omega.2014.11.009
  BWM needs only 2n−3 comparisons, against n(n−1)/2 for AHP, and reports its own consistency ratio. It is better for busy experts when criteria are numerous: 16 features means 120 AHP comparisons but only 29 BWM comparisons.
- **Sun, S., Pu, H., & Tian, S. (2012).** Risk assessment of information system security based on fuzzy multiple criteria group AHP.\[40\] In *Lecture Notes in Electrical Engineering* (Springer). https://link.springer.com/content/pdf/10.1007/978-3-642-29387-0_58
  Triangular fuzzy pairwise judgements, aggregating the opinions of several experts by the fuzzy Delphi method. An example of a group fuzzy AHP for security.\[40\]
- ***Cyber security criteria: Fuzzy AHP approach*** (CEUR-WS Vol. 3529, short paper 7). https://ceur-ws.org/Vol-3529/short_7.pdf
  Compares crisp AHP with three fuzzy AHP variants and reports CR values (for example 0.044). "Data/password leak" ranked highest across all variants, which is a useful sanity check for the password domain's weight.\[41\] *(Author list to be copied from the PDF.)*
- **Fuzzy AHP security-readiness frameworks (MDPI, 2026).** For example, *A fuzzy AHP-based framework for assessing cybersecurity readiness in smart circular economy systems aligned with ISO/IEC 27001* (*Information, 17*(5), 429, https://doi.org/10.3390/info17050429). It illustrates reporting of fuzzy geometric means, crisp and normalised weights, and sensitivity and robustness analysis.\[42\]

### Reusable methods and metrics
- **Elicitation:** Saaty 1–9 scale; consistency ratio CR < 0.10 per expert (Saaty's rule).\[43\] Re-ask or exclude inconsistent experts.
- **Aggregation:** the geometric mean of individual judgements (AIJ) when the panel acts as one group, or aggregation of individual priorities (AIP) when experts act as individuals. Buckley's fuzzy geometric mean is the fuzzy-AHP equivalent.\[44\]
- **Sensitivity:** perturb the weights by ±10–20% and report rank stability (Spearman ρ between rankings).
- **If staying rule-based:** replace the fixed deductions (30/18/10/5) with a **Mamdani fuzzy inference system** per domain. Fuzzify the inputs (for example screen-lock timeout: short/medium/long; credential reuse: none/some/widespread), use expert-written IF–THEN rules, and defuzzify by centroid. Implement it with scikit-fuzzy, which runs trivially on a CPU. AHP/BWM tooling is available in Python (for example pyDecision) or a spreadsheet.
- **Practical recommendation:** use **BWM or AHP for the domain-level weights** (4 domains means 6 AHP comparisons, which is easy for experts), and BWM within domains. Validate the result against independent expert ratings (Topic 5), not against the same experts.

## Topic 5 — Expert-based validation methodology

### Key sources
- **Koo, T. K., & Li, M. Y. (2016).** A guideline of selecting and reporting intraclass correlation coefficients for reliability research. *Journal of Chiropractic Medicine, 15*(2), 155–163. https://doi.org/10.1016/j.jcm.2016.02.012
  ICC interpretation bands: below 0.5 poor, 0.5–0.75 moderate, 0.75–0.9 good, above 0.9 excellent. The paper says to report the model, type and definition (for example ICC(2,1), absolute agreement). It recommends at least 30 heterogeneous samples and at least 3 raters as a rule of thumb.
- **Classic agreement references (standard citations, not retrieved in this session; verify via Crossref):** Cohen (1968) on weighted kappa (*Psychological Bulletin*); Hayes and Krippendorff (2007), "Answering the call for a standard reliability measure for coding data" (*Communication Methods and Measures*); and Kendall's W for concordance of rankings.
- **Wash et al. (2017), Parsons et al. (2017):** precedents for validating a measure against an external behavioural criterion rather than self-report.\[32\]

### Reusable methods and metrics
- **Design that avoids circularity:**
  - **Panel A** (3–5 experts) supplies the AHP/BWM weights and the fuzzy rules.
  - **Panel B** (3–5 different experts) independently rates about 30–40 scan profiles. Use synthetic environments plus consenting pilot users, presented as anonymised scan summaries. Panel B gives an ordinal competency level per domain (for example 1–5) and ranks the recommendations, **blind** to the system's score.
  - If only a few experts are available, use a **split-sample** design: experts provide weights on criteria in the abstract, then rate concrete cases weeks later without seeing the model output. Report this as a limitation.
- **Metrics:**
  - Inter-rater reliability within panel B: ICC(2,k), Krippendorff's α (ordinal), and Kendall's W for rankings.
  - System–expert agreement: the system's banded output against panel B's consensus, using quadratic-weighted Cohen's κ and Spearman ρ, with bootstrap 95% confidence intervals.
  - The ceiling is panel B's own inter-rater ICC. The system cannot be expected to agree with experts more than experts agree with each other.
- **Comparison conditions:** (i) the current fixed weights; (ii) AHP/BWM weights; (iii) Mamdani fuzzy; (iv) +temporal features. Test differences in agreement with a paired bootstrap on per-profile absolute errors, or Wilcoxon signed-rank.

## Topic 6 — LLM privacy inference and privacy-preserving pipelines

### Key sources
- **Staab, R., Vero, M., Balunović, M., & Vechev, M. (2024).** Beyond memorization: Violating privacy via inference with large language models. In *The Twelfth International Conference on Learning Representations (ICLR 2024)*.\[45\] https://openreview.net/forum?id=kmnOBhQk7p \[46\]
  On real Reddit profiles, LLMs inferred personal attributes (location, income, sex and others) at up to 85% top-1 and 95.8% top-3 accuracy, at 100× lower cost and 240× less time than human labellers. The authors found that most models did not filter privacy-invasive prompts, and that the mitigations they tested (client-side anonymisation, model alignment) were insufficient. They also formalised a threat model in which a chatbot steers conversation to extract attributes, which is directly relevant to "GenAI builds a profile".\[5\]\[47\]
- **Staab, R., Vero, M., Balunović, M., & Vechev, M. (2025).** Large language models are advanced anonymizers.\[48\] In *The Thirteenth International Conference on Learning Representations (ICLR 2025)*. https://openreview.net/forum?id=82p8VHRsaK \[49\]
  An adversarial, iterative LLM anonymiser rewrites text until an inference adversary fails. It outperformed traditional span-based anonymisers on the privacy–utility trade-off. **Use the "adversarial anonymisation" loop with a local model.**
- **Yukhymenko, H., Staab, R., Vero, M., & Vechev, M. (2024).** A synthetic dataset for personal attribute inference. In *Advances in Neural Information Processing Systems (NeurIPS 2024), Datasets and Benchmarks Track*. https://proceedings.neurips.cc/paper_files/paper/2024/file/daa1816b84ca2d5051c87fb4d37dd540-Paper-Datasets_and_Benchmarks_Track.pdf \[6\]\[50\]
  LLM agents seeded with 300 synthetic profiles produced more than 7,800 comments with human-verified attribute labels. Eight attributes are covered: age, education, income, location, occupation, place of birth, relationship status and sex. Each label has hardness and certainty scores from 1 to 5. Humans distinguished real from synthetic comments only at about chance (about 50%). The authors benchmarked 18 LLMs.\[6\]\[51\]\[52\] **This is the methodological template for synthetic personas with known attributes.**
- **Siyan, L., Raghuram, V. C., Khattab, O., Hirschberg, J., & Yu, Z. (2025).** PAPILLON: Privacy preservation from Internet-based and local language model ensembles. In *Proceedings of NAACL 2025* (Long Papers). Association for Computational Linguistics. https://doi.org/10.18653/v1/2025.naacl-long.173 \[53\]
  "Privacy-conscious delegation": a local Llama-3.1-8B rewrites the query for GPT-4o-mini and then composes the final answer locally. Response quality was kept on 85.5% of queries with 7.5% leakage, measured on the PUPA benchmark (PII-containing prompts from WildChat). It defines two metrics: quality preservation relative to the API-only baseline, and leakage rate.\[54\]\[55\] *(Author names follow the ACL Anthology "Siyan et al." form; check them against the Anthology entry.)*
- ***Self-refining language model anonymizers via adversarial distillation* (SEAL, 2025).** arXiv:2506.01420. Distils anonymisation ability into small local models for privacy-sensitive, compute-constrained settings.\[56\] Relevant for a CPU-only anonymiser.
- ***Automated profile inference with language model agents* (2025)** (arXiv:2505.12402) and ***Profiling for pennies: Unveiling the privacy iceberg of LLM agents* (2026)** (arXiv:2605.06232).\[52\]\[57\] Agentic profiling studies showing that profiling becomes cheaper and more automated.\[49\] Preprints; use them for motivation only.

### Reusable methods and metrics (experiment E design)
- **Personas:** generate 30–60 synthetic personas with ground-truth attributes. These should be attributes plausibly leaked by scan data: country or language (from Lithuanian/Russian file names), occupation or employer (from the file-name tokens and HTTP origins visible in credential metadata), age band, technical expertise, OS and hardware class, and hobbies or financial institutions (from the domains in the credential store). Render each persona into a HabbitSentry-style scan report.
- **Pipelines:**
  - P0: raw report to the cloud LLM.
  - P1: data-minimised, with only the 16 aggregated features and no tokens or domains.
  - P2: locally anonymised, using Presidio/GLiNER redaction plus a local-LLM adversarial rewrite, in the style of Staab et al. (2025).
  - P3: split, with domains sent to separate sessions or tools and recombined locally (a PAPILLON-like local aggregator).
  - P4: a mixed-user session, where k users' reports are interleaved in one session. Measure the attacker's ability to attribute attributes to the right user.
- **Attacker:** a separate LLM (cloud and/or local) is prompted to infer each attribute with top-3 guesses, as in Staab et al. 2024.
  - Privacy metric: top-1/top-3 accuracy against a majority-class baseline, per attribute.
  - Utility metric: expert-rated relevance and actionability of the recommendations produced (Topic 7), plus nDCG@k against an expert ideal ranking.
  - Plot the privacy–utility frontier.
- **Statistics:** each persona is scored under every pipeline, so use Cochran's Q or pairwise McNemar for correct/incorrect inference, Friedman tests plus Wilcoxon for utility, and Holm correction.
- **Feasibility:** cloud API costs are small (about 60 personas × 5 pipelines × a few attributes). A local 3–8B attacker on CPU is slow but works overnight. Use only synthetic data in the cloud, so ethics approval is simple.

## Topic 7 — Evaluating personalised security recommendations

### Key sources
- **Redmiles, E. M., Warford, N., Jayanti, A., Koneru, A., Kross, S., Morales, M., Stevens, R., & Mazurek, M. L. (2020).** A comprehensive quality evaluation of security and privacy advice on the web. In *29th USENIX Security Symposium (USENIX Security 20)* (pp. 89–108). USENIX Association. https://www.usenix.org/conference/usenixsecurity20/presentation/redmiles \[58\]
  From 1,264 web documents the authors extracted 374 unique advice imperatives and rated them with 1,586 users and 41 professional experts on three axes: comprehensibility, perceived actionability and perceived efficacy. Most advice was rated actionable and 89% was rated accurate, but the authors diagnose "a crisis of advice prioritization".\[9\]\[59\]\[60\] **Reuse the three axes as rating scales**; prioritisation is exactly what a personalised plan should fix.
- **Chen, Y., Arunasalam, A., & Celik, Z. B. (2023).** Can large language models provide security & privacy advice? Measuring the ability of LLMs to refute misconceptions. In *Proceedings of the 39th Annual Computer Security Applications Conference (ACSAC '23)* (pp. 366–378). ACM. https://doi.org/10.1145/3627106.3627196 \[61\]
  ChatGPT and Bard wrongly supported popular security and privacy misconceptions at an average error rate of 21.3%, and often cited invalid or irrelevant URLs.\[8\]\[62\] This justifies expert-verified ground truth for any GenAI recommendation step.

### Reusable methods and metrics
- **Ground truth:** for each test profile, panel B produces (a) a binary relevant/not-relevant label per module and (b) an ideal top-k ordering. Compute **Precision@k**, **nDCG@k** (Järvelin & Kekäläinen, 2002, ACM TOIS) and coverage of the critical findings, meaning recall of modules addressing CRITICAL/HIGH findings.
- **Per-recommendation ratings:** 5-point actionability, efficacy and comprehensibility, following Redmiles et al., and a binary "contains incorrect advice" flag following Chen et al.
- **Comparison conditions:** rule-based mapping; LLM-generated recommendations from the raw report; and LLM-generated recommendations under the privacy pipelines (P1–P4). This links experiment E's utility axis to point D. The planned LightGBM LambdaRank model can be dropped: with about 40 labelled profiles it would be under-identified. Say so explicitly and keep it as future work.

## Topic 8 — Statistics for small-sample model comparison and synthetic evaluation data

### Key sources (classics; bibliographic details from the subagent's knowledge, verify via Crossref)
- **Dietterich, T. G. (1998).** Approximate statistical tests for comparing supervised classification learning algorithms. *Neural Computation, 10*(7), 1895–1923. https://doi.org/10.1162/089976698300017197. Recommends **McNemar's test** when an algorithm can be run only once, and 5×2-fold cross-validation (5×2cv) for repeated runs; warns that the resampled t-test has an elevated Type I error.
- **Demšar, J. (2006).** Statistical comparisons of classifiers over multiple data sets. *Journal of Machine Learning Research, 7*, 1–30. https://www.jmlr.org/papers/v7/demsar06a.html. Recommends the Wilcoxon signed-rank test for two classifiers and Friedman with Nemenyi post-hoc for several. Applicable across language or category subsets.
- **SecretBench (Basak et al., 2023), SynthPAI (Yukhymenko et al., 2024), PUPA (Siyan et al., 2025):** precedents for labelled or synthetic benchmarks. SynthPAI's human-verification step and its "real vs synthetic ≈ chance" check are the quality controls to copy for synthetic credential files.

### Reusable methods and metrics
- For the same files classified by two detectors: **McNemar's test** (exact binomial if the discordant counts are below about 25), plus **bootstrap 95% confidence intervals** for F1 (resample files, 10,000 iterations, percentile or BCa intervals).
- For per-language or per-category F1 across more than two detectors: Friedman, then Wilcoxon with Holm correction.
- For agreement statistics (ICC, κ): bootstrap the confidence interval of the *difference* between conditions on the same profiles.
- **Synthetic data hygiene:** generate from templates and a local LLM, hand-verify every label (two annotators on a 20% subset, and report Cohen's κ), keep a held-out set never used in prompt or rule tuning, and include adversarial hard negatives. Report the composition of the dataset.
- Do power analysis honestly. With about 40 profiles, only large differences in agreement (for example Δκ ≥ 0.2) are detectable, so frame the pilot as an estimate of effect sizes.

## Recommended research design

**Reframed thesis aim:** to evaluate whether local AI methods improve the *validity* (detection accuracy and agreement with experts) and *privacy* of automated personal cybersecurity competency profiling, using HabbitSentry as the measurement instrument.

**RQ1 — Content-aware sensitive-data detection (point A).**
*Does a local hybrid detector (entropy/regex candidates + co-occurrence features + a small contextual classifier) achieve higher file-level F1 than the current file-name/keyword rules, specifically on keyword-free credentials and "about-credentials" hard negatives, in English, Lithuanian and Russian?*
- H1a: Hybrid recall on keyword-free credentials is at least 0.25 higher than the keyword baseline (McNemar, p < .05).
- H1b: Hybrid precision on hard negatives is significantly higher than for keyword and Presidio baselines.
- H1c: The local small LLM classifier (3–8B, Ollama) is not significantly better than a fine-tuned small encoder, but is much slower. This tests whether an LLM is worth it on a CPU.
- Effort: about 6–8 weeks. This is the most "AI experiment"-like component and directly answers the supervisor's example.

**RQ2 — Valid competency estimation: expert weights and static versus dynamic (points B and C).**
*Do competency scores from expert-derived weights (BWM/AHP) or Mamdani fuzzy rules agree with an independent expert panel's blind ratings better than the current fixed weights? Does adding temporal features from repeated scans increase that agreement?*
- H2a: Weighted κ (system vs. panel B) is higher for AHP/BWM or fuzzy than for fixed weights.
- H2b: Static+dynamic agrees better than static-only on simulated trajectories. This effect is exploratory on 4-week real pilot data.
- H2c: Self-report (SeBIS) correlates weakly (ρ < 0.3) with panel-B ratings, empirically confirming why it is not used as ground truth.
- Effort: about 6 weeks, but it depends on recruiting 6–10 experts. Start recruitment now.

**RQ3 — Privacy-preserving GenAI personalisation (points D and E).**
*How accurately can an attacker LLM infer personal attributes from scan-derived prompts, and how much do minimisation, local anonymisation, split sessions and mixed-user sessions reduce that inference, at what cost to expert-rated recommendation utility (actionability, nDCG@5)?*
- H3a: Attribute inference from raw reports is well above the majority-class baseline.
- H3b: Local adversarial anonymisation (P2) and split delegation (P3) reduce top-1 inference to near baseline while keeping nDCG@5 within 10% of P0.
- Effort: about 5–6 weeks. It can run mostly in parallel with RQ2, because the same panel B ratings serve both.

**If time forces a cut,** keep RQ1 and RQ2 as core, and make RQ3 a smaller "privacy add-on" with 2–3 pipelines.

**4-week pilot plan:**
- **Week 1:**
  - Read the IV-08 poster and align the feature taxonomy to its three axes.
  - Build 150 synthetic files (50 per language), including 30 hard negatives and 30 keyword-free credentials.
  - Recruit experts (target: 3 for panel A and 3–5 for panel B).
  - Prepare an ethics note: local-only processing, synthetic data for any cloud LLM.
- **Week 2:**
  - Implement the stage 1–2 detectors, a GLiNER baseline and an Ollama classifier.
  - Run them on the pilot set and compute McNemar and bootstrap F1. This yields a first quantitative result.
  - Send panel A a BWM questionnaire for the 4 domains and within-domain features.
- **Week 3:**
  - Create 20 synthetic scan profiles, including 5 scripted temporal trajectories.
  - Panel B blind-rates competency and ranks modules.
  - Compute ICC/κ for fixed vs. BWM weights.
  - Start daily scans on 5–10 consenting volunteers.
- **Week 4:**
  - Run 10 synthetic personas × 3 pipelines (P0, P1, P2) through a cloud LLM and an attacker LLM, and compute inference accuracy.
  - Write the pilot report with effect sizes to plan sample sizes for the semester.

## Caveats

- **The DAMSS poster content is unverified.** Every statement above about its method is inferred from the title; the student must read the PDF before citing specifics.
- **Several 2025–2026 sources are arXiv preprints**: PII-TRACE, GLiNER2-PII, the GLiNER PII-removal study, the OpenAI Privacy Filter evaluation, LLM secret detection, Profiling for Pennies and SEAL. Several are recent and unreviewed, and some of the reported numbers involve models such as "GPT-5.6" or "Claude Opus 4.8" that cannot be independently checked.\[4\] Use them for motivation and baseline ideas, not as settled evidence. Vendor model-card numbers (Knowledgator GLiNER-PII) are not peer-reviewed.
- **Author lists marked "to be copied" and DOIs marked "verify"** were not fully captured in this research. Complete them from arXiv or Crossref before submission, as the user asked. The classic statistics and agreement references (Dietterich, Demšar, Koo & Li, Cohen, Hayes & Krippendorff, Järvelin & Kekäläinen) are standard, but their DOIs were not fetched in this session.
- **Correction to the brief:** "Do or do not, there is no try" is Forget et al., **SOUPS 2016**, not 2019. Chen et al.'s LLM security-advice study is **ACSAC 2023**, not CODASPY.\[35\]\[61\]
- **Small samples:** with 6–10 experts and about 40 profiles, the thesis can estimate effect sizes and show feasibility. It cannot establish population-level validity. Say so; the supervisor's request is for a trustworthy *method*, which this design provides.
- **Hand-set thresholds:** the student's own rules.py hard-codes thresholds such as "screen-lock timeout > 900 s" and "≥ 8 browser extensions".\[63\] That is precisely the kind of unvalidated parameter that the expert-weighting and fuzzy approach in RQ2 should replace or justify.

## Sources

1. [Program – DAMSS](https://damss.lt/program/)
2. [A Comparative Study of Software Secrets Reporting by Secret Detection Tools](https://par.nsf.gov/biblio/10505647)
3. [A Comparative Study of Software Secrets Reporting by Secret Detection Tools](https://bradreaves.net/publication/bcrw23/)
4. [PII-TRACE: A Benchmark for Context-Aware PII Detectionin Multi-Turn LLM Conversations](https://arxiv.org/html/2609.22200v1)
5. [Beyond Memorization: Violating Privacy Via Inference with Large Language Models](https://www.sri.inf.ethz.ch/publications/staab2023beyond)
6. [A Synthetic Dataset for Personal Attribute Inference](https://proceedings.neurips.cc/paper_files/paper/2024/file/daa1816b84ca2d5051c87fb4d37dd540-Paper-Datasets_and_Benchmarks_Track.pdf)
7. [(PDF) A Synthetic Dataset for Personal Attribute Inference](https://www.researchgate.net/publication/381318420_A_Synthetic_Dataset_for_Personal_Attribute_Inference)
8. [\[2310.02431\] Can Large Language Models Provide Security & Privacy Advice? Measuring the Ability of LLMs to Refute Misconceptions](https://arxiv.org/abs/2310.02431)
9. [A Comprehensive Quality Evaluation of Security and Privacy Advice on the Web](https://www.usenix.org/conference/usenixsecurity20/presentation/redmiles)
10. [17th Conference on Data Analysis Methods for Software Systems | Vilnius University Proceedings](https://www.journals.vu.lt/proceedings/en/article/view/49743)
11. [\*Corresponding author. E-mail: simona.ramanauskaite@vgtu.lt This is an Open](https://gs.elaba.lt/object/elaba:41107034/41107034.pdf)
12. [GitHub - setu1421/SecretBench: SecretBench is a dataset consisting of different secret types collected from public open-source repositories. · GitHub](https://github.com/setu1421/SecretBench)
13. [arxiv.org](https://arxiv.org/abs/2303.06729v1)
14. [A Comparative Study of Software Secrets Reporting by Secret Detection Tools](https://arxiv.org/html/2307.00714)
15. [\[2307.00714\] A Comparative Study of Software Secrets Reporting by Secret Detection Tools](https://ar5iv.labs.arxiv.org/html/2307.00714)
16. [(PDF) What are the Practices for Secret Management in Software Artifacts?](https://www.researchgate.net/publication/363484957_What_are_the_Practices_for_Secret_Management_in_Software_Artifacts)
17. [Secret Breach Detection in Source Code with Large Language Models](https://arxiv.org/pdf/2504.18784)
18. [How Bad Can It Git? Characterizing Secret Leakage in Public GitHub Repositories](https://bradreaves.net/publication/mmr19/)
19. [knowledgator/gliner-pii-base-v1.0 · Hugging Face](https://huggingface.co/knowledgator/gliner-pii-base-v1.0)
20. [GLiNER2-PII: A Multilingual Model for Personally Identifiable Information Extraction](https://arxiv.org/pdf/2605.09973)
21. [Building PII Redaction That Reasons, Not Just Recognises](https://www.advancinganalytics.co.uk/blog/building-pii-redaction-that-reasons-not-just-recognises)
22. [OpenAI Privacy Filter: A Cross-Lingual, Cross-Domain PII Evaluation Across 32 Benchmarks](https://arxiv.org/pdf/2608.02616)
23. [Behavior Ever Follows Intention?](https://dl.acm.org/doi/10.1145/2858036.2858265)
24. [Predicting privacy and security attitudes](https://scispace.com/pdf/predicting-privacy-and-security-attitudes-2h8lq3bphg.pdf)
25. [Scaling the Security Wall: Developing a Security Behavior Intentions Scale (SeBIS) (CHI ’15)](https://blues.cs.berkeley.edu/blog/2015/01/21/scaling-the-security-wall-developing-a-security-behavior-intentions-scale-sebis-chi-15/)
26. [Security Behavior Intentions Scale, SeBIS](https://psytests.org/cyber/sebisen.html)
27. [\[PDF\] Behavior Ever Follows Intention?: A Validation of the Security Behavior Intentions Scale (SeBIS)](https://www.semanticscholar.org/paper/Behavior-Ever-Follows-Intention:-A-Validation-of-Egelman-Harbach/f721cff16b2baa8e628947c46ea5e10b19310adc)
28. [Behavior Ever Follows Intention?: A Validation of the Security Behavior Intentions Scale (SeBIS)](https://www.researchgate.net/publication/301935612_Behavior_Ever_Follows_Intention_A_Validation_of_the_Security_Behavior_Intentions_Scale_SeBIS)
29. [(PDF) A Reliable Measure of Information Security Awareness and the Identification of Bias in Responses](https://www.researchgate.net/publication/321349520_A_Reliable_Measure_of_Information_Security_Awareness_and_the_Identification_of_Bias_in_Responses)
30. [The Human Aspects of Information Security Questionnaire (HAIS-Q): Two further validation studies - ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0167404817300081)
31. [The Human Aspects of Information Security Questionnaire (HAIS-Q)](https://dl.acm.org/doi/abs/10.1016/j.cose.2017.01.004)
32. [Vision: Developing a Broad Usable Security & Privacy Questionnaire](https://dl.acm.org/doi/pdf/10.1145/3481357.3481526)
33. [dblp: Rick Wash](https://dblp.uni-trier.de/pid/20/5611.html)
34. [Evaluating the Information Security Awareness of Smartphone Users](https://arxiv.org/pdf/1906.10229)
35. [A Promise Is A Promise](https://dl.acm.org/doi/10.1145/3290605.3300834)
36. [Figure 2 from Security Behavior Observatory: Infrastructure for Long-term Monitoring of Client Machines (CMU-CyLab-14-009)](https://www.semanticscholar.org/paper/Security-Behavior-Observatory%3A-Infrastructure-for-Forget-Komanduri/2e1bd6af57a5717e84b56109d6c618cdaba67cc7/figure/1)
37. [On the effectiveness of risk prediction based on users browsing behavior](https://dl.acm.org/doi/10.1145/2590296.2590347)
38. [(PDF) Risk prediction of malware victimization based on user behavior](https://www.researchgate.net/publication/278410638_Risk_prediction_of_malware_victimization_based_on_user_behavior)
39. [What breach? Measuring online awareness of security incidents by studying real-world browsing behavior](https://arxiv.org/pdf/2010.09843)
40. [Risk Assessment of Information System Security Based on Fuzzy Multiple Criteria Group AHP](https://link.springer.com/content/pdf/10.1007/978-3-642-29387-0_58)
41. [Cyber Security Criteria: Fuzzy AHP approach](https://ceur-ws.org/Vol-3529/short_7.pdf)
42. [A Fuzzy AHP-Based Framework for Assessing Cybersecurity Readiness in Smart Circular Economy Systems Aligned with ISO/IEC 27001](https://doi.org/10.3390/info17050429)
43. [(PDF) Application of Multicriteria Methods for Improvement of Information Security Metrics](https://www.researchgate.net/publication/370860657_Application_of_Multicriteria_Methods_for_Improvement_of_Information_Security_Metrics)
44. [Measuring the Information Security Maturity of Enterprises ...](https://www.mecs-press.org/ijitcs/ijitcs-v10-n4/IJITCS-V10-N4-2.pdf)
45. [Robin Staab - Google Scholar](https://scholar.google.com/citations?user=0xUUn1kAAAAJ&hl=de)
46. [PrivacyLens: Evaluating Privacy Norm Awareness of Language Models in Action](https://arxiv.org/pdf/2409.00138)
47. [Published as a conference paper at ICLR 2024 BEYOND MEMORIZATION: VIOLATING](https://proceedings.iclr.cc/paper_files/paper/2024/file/9028b8a3ca98f58e373f0c1497a17448-Paper-Conference.pdf)
48. [DP-Fusion: Token-Level Differentially Private Inference for Large Language Models](https://arxiv.org/pdf/2507.04531)
49. [Large-scale online deanonymization with LLMs](https://dl.acm.org/doi/10.5555/3857392.3857491)
50. [A Synthetic Dataset for Personal Attribute Inference](https://www.sri.inf.ethz.ch/publications/yukhymenko2024synthetic)
51. [SynthPAI: A Synthetic Dataset for Personal Attribute Inference](https://neurips.cc/media/neurips-2024/Slides/97872_hqZKlce.pdf)
52. [Automated Profile Inference with Language Model Agents](https://arxiv.org/pdf/2505.12402)
53. [PAPILLON: Privacy Preservation from Internet-based and Local Language Model Ensembles - ACL Anthology](https://aclanthology.org/2025.naacl-long.173/)
54. [PAPILLON](https://arxiv.org/pdf/2410.17127)
55. [Beyond Direct Identifiers: Probabilistic Privacy Risk Estimation for Privacy-Conscious LLM Query Delegation](https://arxiv.org/pdf/2608.09140)
56. [Self-Refining Language Model Anonymizers via Adversarial Distillation](https://arxiv.org/pdf/2506.01420)
57. [Profiling for Pennies: Unveiling the Privacy Iceberg of LLM Agents](https://arxiv.org/pdf/2605.06232)
58. [A Comprehensive Quality Evaluation of Security and Privacy Advice on the Web](https://seclab.cs.georgetown.edu/bibliography/DBLP_conf/uss/RedmilesWJKKMSM20.html)
59. [A Comprehensive Quality Evaluation of Security and ...](https://www.usenix.org/system/files/sec20-redmiles.pdf)
60. [A Comprehensive Quality Evaluation of Security and Privacy Advice on the Web](https://www.usenix.org/system/files/sec20_slides_redmiles.pdf)
61. [Can Large Language Models Provide Security & Privacy Advice? Measuring the Ability of LLMs to Refute Misconceptions](https://dl.acm.org/doi/10.1145/3627106.3627196)
62. [Accepted to the Annual Computer Security Applications Conference (ACSAC), 2023 \[1ex\] Can Large Language Models Provide Security & Privacy Advice? Measuring the Ability of LLMs to Refute Misconceptions](https://arxiv.org/pdf/2310.02431)
63. Google Drive
