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
