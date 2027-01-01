# Reference verification (T15, 2026-12-17)

Scope: the 26 bibliography entries added in MRW3 (entries already in MRW2 are not re-checked here;
T16 checks citation/bibliography consistency for all entries). Sources: Crossref API records
(`api.crossref.org/works/<DOI>` and bibliographic queries), publisher/proceedings pages, arXiv,
PyPI metadata. "OK" = the DOI/URL resolves and title, authors, year, venue and pages match.

| Entry | Checked against | Result |
|---|---|---|
| Basak et al. (2023) ESEM | Crossref 10.1109/ESEM56168.2023.10304853 | OK; pages 1–12 added |
| Basak et al. (2025) AssetHarvester | arXiv 2403.19072; Crossref query → 10.1109/ICSE55347.2025.00067 | **Fixed**: arXiv link replaced by the ICSE 2025 DOI; pages 1–13 added (Crossref lists "01-13") |
| Canali et al. (2014) | Crossref query (direct DOI lookup failed) → 10.1145/2590296.2590347 | OK; pages 171–182 added |
| Chen et al. (2023) | Crossref 10.1145/3627106.3627196 | OK |
| Cohen (1968) | Crossref 10.1037/h0026256 | OK |
| Conneau et al. (2020) | Crossref 10.18653/v1/2020.acl-main.747 | OK (10 authors, order matches) |
| Efron & Tibshirani (1994) | Crossref 10.1201/9780429246593 | OK |
| Egelman & Peer (2015) | Crossref 10.1145/2702123.2702249 | OK |
| GDPR (2016) | EUR-Lex ELI page | Exists; title and date OK. "OJ L 119, 1–88" not shown on the fetched pages (not verified) |
| Forget et al. (2016) | USENIX SOUPS 2016 page | OK (9 authors, pp. 97–111) |
| Koo & Li (2016) | Crossref 10.1016/j.jcm.2016.02.012 | OK |
| Li et al. (2025) PAPILLON | Crossref 10.18653/v1/2025.naacl-long.173 | **Fixed**: first author is Siyan **Li**; entry was "Siyan, L." → "Li, S."; in-text "(Siyan et al., 2025)" → "(Li et al., 2025)" (2×); entry re-sorted |
| Litvinaitis & Ramanauskaitė (2026) | mii.lt poster PDF | OK (title, authors, XVII DAMSS) |
| Mamdani & Assilian (1975) | Crossref 10.1016/S0020-7373(75)80002-2 | OK |
| McNemar (1947) | Crossref 10.1007/BF02295996 | OK |
| Meli et al. (2019) | Crossref 10.14722/ndss.2019.23418 | OK |
| Presidio (n.d.) | GitHub, PyPI `presidio-analyzer` 2.2.366 | **Fixed**: the project moved from github.com/microsoft/presidio to github.com/data-privacy-stack/presidio, and the PyPI package (the version used in Exp 1) names "Presidio" as author. Entry changed from "Microsoft. (n.d.)" to "Presidio. (n.d.) … (Version 2.2.366) … https://github.com/data-privacy-stack/presidio"; in-text "Presidio (Microsoft, n.d.)" → "Presidio (n.d.)" (2×); entry re-sorted |
| Redmiles et al. (2020) | USENIX Security 2020 page | OK (8 authors, pp. 89–108) |
| Rezaei (2015) | Crossref query → 10.1016/j.omega.2014.11.009 | OK (Omega 53, 49–57) |
| Saaty (2008) | Crossref 10.1504/IJSSCI.2008.017590 | Exists; title/author/vol/issue OK; Crossref gives first page 83 only, end page 98 not verified (publisher page refused) |
| Sawaya et al. (2017) | Crossref 10.1145/3025453.3025926 | OK |
| Staab et al. (2024) | ICLR 2024 proceedings PDF | OK |
| Wash et al. (2017) | Crossref 10.1145/3025453.3025911 | Metadata OK. The wording of its finding in 1.14 is still not checked against the paper (ACM page not reachable) |
| Wilcoxon (1945) | Crossref 10.2307/3001968 | Exists; Crossref gives first page 80 only, end page 83 not verified (JSTOR refused) |
| Yukhymenko et al. (2024) | NeurIPS 2024 D&B PDF | OK (NeurIPS 2024 = Advances in NeurIPS 37) |
| Zaratiana et al. (2024) | Crossref 10.18653/v1/2024.naacl-long.300 | OK |

Open (need Anton or a library check): GDPR OJ page range, Saaty end page 98, Wilcoxon end page 83,
Wash et al. (2017) finding wording.

## T16b: APA clean-up of MRW2 entries (2026-12-17)

| Entry (before) | Checked against | Change |
|---|---|---|
| "2024 Data Breach Investigations Report. (n.d.)" | Verizon DBIR site (the 2024 report is in its archive; the landing page now shows the 2026 edition) | → "Verizon Business. (2024). *2024 data breach investigations report*. Verizon."; in-text "(Verizon Business, 2024)". No stable 2024 URL verified, so none given |
| "Cost of a data breach 2025 \| IBM. (n.d.)" | ibm.com/reports/data-breach (now shows the 2026 edition) | → "IBM. (2025). *Cost of a data breach report 2025*. Retrieved December 3, 2025, from …" (MRW2's retrieval date kept); in-text "(IBM, 2025)" |
| "Cybersecurity Culture Guidelines … \| ENISA. (n.d.)" | ENISA publication page: published 16 Apr 2019 | → "ENISA. (2019). *Cybersecurity culture guidelines: Behavioural aspects of cybersecurity*. European Union Agency for Cybersecurity. URL"; in-text "(ENISA, 2019)." (missing full stop after it added) |
| Herley (2010), no venue | Crossref 10.1145/1719030.1719050: NSPW 2009, pp. 133–144 | → Herley (2009) with venue, pages, DOI; in-text year 2010 → 2009 |
| Kirlappos et al. (2014), no venue | Crossref 10.14722/USEC.2014.23007 | venue "Proceedings 2014 Workshop on Usable Security (USEC 2014)", Internet Society added |
| Krombholz et al. (n.d.), stray author "Research, S." | USENIX Security 17 page: 4 authors (all SBA Research), pp. 1339–1356 | → (2017), stray author removed, venue and pages added; in-text n.d. → 2017 |
| Chawande (2024), "Corresponding author: …", "2024(02)" | Crossref 10.30574/wjaets.2024.11.2.0014: vol. 11(2), 683–696 | junk text removed, volume 11(2) |
| Ofusori et al. (2025), "Discover Computing 2025 28:1", "241-" | Crossref 10.1007/s10791-025-09760-6: 28(1), article 241 | → *Discover Computing*, 28(1), Article 241 |
| Zeijlemaker et al. (2025), "Systems 2025, Vol. 13, Page 835" | Crossref 10.3390/systems13100835: 13(10), article 835 | → *Systems*, 13(10), Article 835 |

Not changed: other MRW2 entries (title-case titles, venue strings like "Proceedings - IEEE Symposium …"
are APA-tolerable; left for T18 if Anton wants full sentence case).

**Mendeley:** the MRW2 in-text citations (38) and the whole Bibliography are Mendeley Cite content
controls (`MENDELEY_CITATION_v3`, `MENDELEY_BIBLIOGRAPHY`). The 26 new entries and all edits above are
plain text inside them. A Mendeley "Refresh" in Word would regenerate the bibliography from Mendeley's
library and drop or revert them. See Q9 in STATE.md.

## Added on 2027-01-01

Eight entries: seven product pages for Table 1 (Bitwarden; Google; Harrington, 2025, Proofpoint; Help Net
Security, 2018, Stethoscope; KnowBe4; Microsoft, 2026; 1Password, 2026), each opened through the web fetch
tool, and Yang et al. (2025), the Qwen3 technical report (arXiv 2505.09388), for detector D4. The ZenGuide
cell of Table 1 was reworded to what the Proofpoint page says. Pages without a date are cited as "n.d.".
The Bibliography now has 63 entries (`tools/check_citations.py`: 63 of 63 cited).

Later on 2027-01-01, two entries for the trained detector and the real e-mails: Ke et al. (2017), LightGBM, checked
against the NeurIPS proceedings metadata (authors, title, pages 3146–3154), and Klimt and Yang (2004), the Enron corpus,
checked against the SpringerLink page (book, editors, volume, DOI) and mlanthology.org (pages 217–226). Bibliography: 65
entries, 65 of 65 cited.
