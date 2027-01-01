#!/usr/bin/env python3
"""T24: export the MRW3 references for import into Mendeley Reference Manager.

Writes, next to this script:
  mrw3_new_references.ris / .bib      the 36 references added in MRW3 (26 checked in T15, 10 on 2027-01-01)
  mrw2_corrected_references.ris / .bib the 9 MRW2 references whose details were corrected in T16b
  citation_map.md                     where each of them is cited in the working copy, and whether the
                                      citation is plain text or a Mendeley Cite content control

The metadata below is copied from the Bibliography of thesis/MRW3_AntonAliaksandrau.docx, which was
checked in T15/T16b (thesis/notes/reference_check.md). No new reference and no new detail is added.
check() fails if a title, DOI/URL or first-author surname of an entry is not found in the report's
Bibliography, so the export cannot drift from the report.

Usage: python3 thesis/references/build_reference_exports.py [path/to/report.docx]
Standard library only.
"""
import html
import re
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOCX = HERE.parent / "MRW3_AntonAliaksandrau.docx"

# kind: article | paper (conference paper) | book | software | report | statute | poster
NEW = [
    dict(key="Basak2023", kind="paper",
         authors=["Basak, S. K.", "Cox, J.", "Reaves, B.", "Williams, L."], year="2023",
         title="A comparative study of software secrets reporting by secret detection tools",
         container="2023 ACM/IEEE International Symposium on Empirical Software Engineering and Measurement (ESEM)",
         pages="1-12", publisher="IEEE", doi="10.1109/ESEM56168.2023.10304853",
         cite=[r"Basak et al\.(?:,| \()\s?2023"]),
    dict(key="Basak2025", kind="paper",
         authors=["Basak, S. K.", "English, K. V.", "Ogura, K.", "Kambara, V.", "Reaves, B.", "Williams, L."],
         year="2025",
         title="AssetHarvester: A static analysis tool for detecting secret-asset pairs in software artifacts",
         container="2025 IEEE/ACM 47th International Conference on Software Engineering (ICSE)",
         pages="1-13", publisher="IEEE", doi="10.1109/ICSE55347.2025.00067",
         cite=[r"Basak et al\.(?:,| \()\s?2025"]),
    dict(key="Canali2014", kind="paper", authors=["Canali, D.", "Bilge, L.", "Balzarotti, D."], year="2014",
         title="On the effectiveness of risk prediction based on users browsing behavior",
         container="Proceedings of the 9th ACM Symposium on Information, Computer and Communications Security (ASIA CCS '14)",
         pages="171-182", publisher="ACM", doi="10.1145/2590296.2590347",
         cite=[r"Canali et al\.(?:,| \()\s?2014"]),
    dict(key="Chen2023", kind="paper", authors=["Chen, Y.", "Arunasalam, A.", "Celik, Z. B."], year="2023",
         title="Can large language models provide security & privacy advice? Measuring the ability of LLMs to refute misconceptions",
         container="Proceedings of the 39th Annual Computer Security Applications Conference (ACSAC '23)",
         pages="366-378", doi="10.1145/3627106.3627196",
         cite=[r"Chen et al\.(?:,| \()\s?2023"]),
    dict(key="Cohen1968", kind="article", authors=["Cohen, J."], year="1968",
         title="Weighted kappa: Nominal scale agreement provision for scaled disagreement or partial credit",
         container="Psychological Bulletin", volume="70", issue="4", pages="213-220", doi="10.1037/h0026256",
         cite=[r"Cohen(?:,| \()\s?1968"]),
    dict(key="Conneau2020", kind="paper",
         authors=["Conneau, A.", "Khandelwal, K.", "Goyal, N.", "Chaudhary, V.", "Wenzek, G.", "Guzmán, F.",
                  "Grave, E.", "Ott, M.", "Zettlemoyer, L.", "Stoyanov, V."], year="2020",
         title="Unsupervised cross-lingual representation learning at scale",
         container="Proceedings of the 58th Annual Meeting of the Association for Computational Linguistics",
         pages="8440-8451", doi="10.18653/v1/2020.acl-main.747",
         cite=[r"Conneau et al\.(?:,| \()\s?2020"]),
    dict(key="Efron1994", kind="book", authors=["Efron, B.", "Tibshirani, R. J."], year="1994",
         title="An introduction to the bootstrap", publisher="Chapman and Hall/CRC",
         doi="10.1201/9780429246593",
         cite=[r"Efron (?:&|and) Tibshirani(?:,| \()\s?1994"]),
    dict(key="Egelman2015", kind="paper", authors=["Egelman, S.", "Peer, E."], year="2015",
         title="Scaling the security wall: Developing a Security Behavior Intentions Scale (SeBIS)",
         container="Proceedings of the 33rd Annual ACM Conference on Human Factors in Computing Systems (CHI '15)",
         pages="2873-2882", doi="10.1145/2702123.2702249",
         cite=[r"Egelman (?:&|and) Peer(?:,| \()\s?2015"]),
    dict(key="GDPR2016", kind="statute",
         authors=["European Parliament", "Council of the European Union"], corporate=True, year="2016",
         date="2016/04/27",
         title="Regulation (EU) 2016/679 of the European Parliament and of the Council of 27 April 2016 on the "
               "protection of natural persons with regard to the processing of personal data and on the free "
               "movement of such data, and repealing Directive 95/46/EC (General Data Protection Regulation)",
         container="Official Journal of the European Union", volume="L 119", pages="1-88",
         cite=[r"European Parliament (?:&|and) Council of the European Union(?:,| \()\s?2016"]),
    dict(key="Forget2016", kind="paper",
         authors=["Forget, A.", "Pearman, S.", "Thomas, J.", "Acquisti, A.", "Christin, N.", "Cranor, L. F.",
                  "Egelman, S.", "Harbach, M.", "Telang, R."], year="2016",
         title="Do or do not, there is no try: User engagement may not improve security outcomes",
         container="Twelfth Symposium on Usable Privacy and Security (SOUPS 2016)", pages="97-111",
         publisher="USENIX Association",
         url="https://www.usenix.org/conference/soups2016/technical-sessions/presentation/forget",
         cite=[r"Forget et al\.(?:,| \()\s?2016"]),
    dict(key="Ke2017", kind="paper",
         authors=["Ke, G.", "Meng, Q.", "Finley, T.", "Wang, T.", "Chen, W.", "Ma, W.", "Ye, Q.", "Liu, T.-Y."], year="2017",
         title="LightGBM: A highly efficient gradient boosting decision tree",
         container="Advances in Neural Information Processing Systems 30 (NIPS 2017)", pages="3146-3154",
         url="https://proceedings.neurips.cc/paper/2017/file/6449f44a102fde848669bdd9eb6b76fa-Paper.pdf",
         cite=[r"Ke et al\.(?:,| \()\s?2017"]),
    dict(key="Klimt2004", kind="paper", authors=["Klimt, B.", "Yang, Y."], year="2004",
         title="The Enron corpus: A new dataset for email classification research",
         container="Machine Learning: ECML 2004", pages="217-226", publisher="Springer",
         doi="10.1007/978-3-540-30115-8_22", cite=[r"Klimt (?:&|and) Yang(?:,| \()\s?2004"]),
    dict(key="Koo2016", kind="article", authors=["Koo, T. K.", "Li, M. Y."], year="2016",
         title="A guideline of selecting and reporting intraclass correlation coefficients for reliability research",
         container="Journal of Chiropractic Medicine", volume="15", issue="2", pages="155-163",
         doi="10.1016/j.jcm.2016.02.012",
         cite=[r"Koo (?:&|and) Li(?:,| \()\s?2016"]),
    dict(key="Li2025", kind="paper",
         authors=["Li, S.", "Raghuram, V. C.", "Khattab, O.", "Hirschberg, J.", "Yu, Z."], year="2025",
         title="PAPILLON: Privacy preservation from Internet-based and local language model ensembles",
         container="Proceedings of the 2025 Conference of the Nations of the Americas Chapter of the Association "
                   "for Computational Linguistics: Human Language Technologies (Volume 1: Long Papers)",
         pages="3371-3390", doi="10.18653/v1/2025.naacl-long.173",
         cite=[r"Li et al\.(?:,| \()\s?2025"]),
    dict(key="Litvinaitis2026", kind="poster", authors=["Litvinaitis, F.", "Ramanauskaitė, S."], year="2026",
         date="2026/11",
         title="Structuring cybersecurity hygiene indicators: Automated assessment complexity, data privacy and "
               "indicator prioritisation",
         container="17th Conference on Data Analysis Methods for Software Systems (DAMSS 2026)",
         place="Druskininkai, Lithuania", url="https://www.mii.lt/damss/files/posters_2026/id_4-08.pdf",
         cite=[r"Litvinaitis (?:&|and) Ramanauskaitė(?:,| \()\s?2026"]),
    dict(key="Mamdani1975", kind="article", authors=["Mamdani, E. H.", "Assilian, S."], year="1975",
         title="An experiment in linguistic synthesis with a fuzzy logic controller",
         container="International Journal of Man-Machine Studies", volume="7", issue="1", pages="1-13",
         doi="10.1016/S0020-7373(75)80002-2",
         cite=[r"Mamdani (?:&|and) Assilian(?:,| \()\s?1975"]),
    dict(key="McNemar1947", kind="article", authors=["McNemar, Q."], year="1947",
         title="Note on the sampling error of the difference between correlated proportions or percentages",
         container="Psychometrika", volume="12", issue="2", pages="153-157", doi="10.1007/BF02295996",
         cite=[r"McNemar(?:,| \()\s?1947"]),
    dict(key="Meli2019", kind="paper", authors=["Meli, M.", "McNiece, M. R.", "Reaves, B."], year="2019",
         title="How bad can it git? Characterizing secret leakage in public GitHub repositories",
         container="Proceedings of the Network and Distributed System Security Symposium (NDSS 2019)",
         publisher="Internet Society", doi="10.14722/ndss.2019.23418",
         cite=[r"Meli et al\.(?:,| \()\s?2019"]),
    dict(key="Presidio", kind="software", authors=["Presidio"], corporate=True, year="",
         title="Presidio: Data protection and de-identification SDK", version="2.2.366", publisher="GitHub",
         url="https://github.com/data-privacy-stack/presidio",
         cite=[r"Presidio(?:,| \()\s?n\.d\."]),
    dict(key="Redmiles2020", kind="paper",
         authors=["Redmiles, E. M.", "Warford, N.", "Jayanti, A.", "Koneru, A.", "Kross, S.", "Morales, M.",
                  "Stevens, R.", "Mazurek, M. L."], year="2020",
         title="A comprehensive quality evaluation of security and privacy advice on the web",
         container="29th USENIX Security Symposium (USENIX Security 20)", pages="89-108",
         publisher="USENIX Association",
         url="https://www.usenix.org/conference/usenixsecurity20/presentation/redmiles",
         cite=[r"Redmiles et al\.(?:,| \()\s?2020"]),
    dict(key="Rezaei2015", kind="article", authors=["Rezaei, J."], year="2015",
         title="Best-worst multi-criteria decision-making method", container="Omega", volume="53",
         pages="49-57", doi="10.1016/j.omega.2014.11.009",
         cite=[r"Rezaei(?:,| \()\s?2015"]),
    dict(key="Saaty2008", kind="article", authors=["Saaty, T. L."], year="2008",
         title="Decision making with the analytic hierarchy process",
         container="International Journal of Services Sciences", volume="1", issue="1", pages="83-98",
         doi="10.1504/IJSSCI.2008.017590",
         cite=[r"Saaty(?:,| \()\s?2008"]),
    dict(key="Sawaya2017", kind="paper",
         authors=["Sawaya, Y.", "Sharif, M.", "Christin, N.", "Kubota, A.", "Nakarai, A.", "Yamada, A."],
         year="2017", title="Self-confidence trumps knowledge: A cross-cultural study of security behavior",
         container="Proceedings of the 2017 CHI Conference on Human Factors in Computing Systems",
         pages="2202-2214", doi="10.1145/3025453.3025926",
         cite=[r"Sawaya et al\.(?:,| \()\s?2017"]),
    dict(key="Staab2024", kind="paper", authors=["Staab, R.", "Vero, M.", "Balunović, M.", "Vechev, M."],
         year="2024", title="Beyond memorization: Violating privacy via inference with large language models",
         container="The Twelfth International Conference on Learning Representations (ICLR 2024)",
         url="https://proceedings.iclr.cc/paper_files/paper/2024/file/9028b8a3ca98f58e373f0c1497a17448-Paper-Conference.pdf",
         cite=[r"Staab et al\.(?:,| \()\s?2024"]),
    dict(key="Wash2017", kind="paper", authors=["Wash, R.", "Rader, E.", "Fennell, C."], year="2017",
         title="Can people self-report security accurately? Agreement between self-report and behavioral measures",
         container="Proceedings of the 2017 CHI Conference on Human Factors in Computing Systems",
         pages="2228-2232", doi="10.1145/3025453.3025911",
         cite=[r"Wash et al\.(?:,| \()\s?2017"]),
    dict(key="Wilcoxon1945", kind="article", authors=["Wilcoxon, F."], year="1945",
         title="Individual comparisons by ranking methods", container="Biometrics Bulletin", volume="1",
         issue="6", pages="80-83", doi="10.2307/3001968",
         cite=[r"Wilcoxon(?:,| \()\s?1945"]),
    dict(key="Yukhymenko2024", kind="paper",
         authors=["Yukhymenko, H.", "Staab, R.", "Vero, M.", "Vechev, M."], year="2024",
         title="A synthetic dataset for personal attribute inference",
         container="Advances in Neural Information Processing Systems 37 (NeurIPS 2024), Datasets and Benchmarks Track",
         url="https://proceedings.neurips.cc/paper_files/paper/2024/file/daa1816b84ca2d5051c87fb4d37dd540-Paper-Datasets_and_Benchmarks_Track.pdf",
         cite=[r"Yukhymenko et al\.(?:,| \()\s?2024"]),
    dict(key="Zaratiana2024", kind="paper",
         authors=["Zaratiana, U.", "Tomeh, N.", "Holat, P.", "Charnois, T."], year="2024",
         title="GLiNER: Generalist model for named entity recognition using bidirectional transformer",
         container="Proceedings of the 2024 Conference of the North American Chapter of the Association for "
                   "Computational Linguistics: Human Language Technologies (Volume 1: Long Papers)",
         pages="5364-5376", doi="10.18653/v1/2024.naacl-long.300",
         cite=[r"Zaratiana et al\.(?:,| \()\s?2024"]),
    # added 2027-01-01: sources of Table 1 and the model of detector D4
    dict(key="Bitwarden", kind="report", authors=["Bitwarden"], corporate=True, year="",
         title="Vault health reports", url="https://bitwarden.com/help/reports/", accessed="2027/01/01",
         cite=[r"Bitwarden(?:,| \()\s?n\.d\."]),
    dict(key="GoogleSafety", kind="report", authors=["Google"], corporate=True, year="",
         title="Manage Chrome safety and security", publisher="Google Chrome Help",
         url="https://support.google.com/chrome/answer/10468685", accessed="2027/01/01",
         cite=[r"Google(?:,| \()\s?n\.d\."]),
    dict(key="Harrington2025", kind="report", authors=["Harrington, L."], year="2025", date="2025/10/03",
         title="From scale to impact: How adaptive learning pathways elevate security awareness", publisher="Proofpoint",
         url="https://www.proofpoint.com/us/blog/security-awareness-training/adaptive-learning-pathways-elevate-security-awareness",
         cite=[r"Harrington(?:,| \()\s?2025"]),
    dict(key="HelpNetSecurity2018", kind="report", authors=["Help Net Security"], corporate=True, year="2018",
         date="2018/11/05", title="Netflix releases desktop versions of device security app Stethoscope",
         url="https://www.helpnetsecurity.com/2018/11/05/netflix-stethoscope/",
         cite=[r"Help Net Security(?:,| \()\s?2018"]),
    dict(key="KnowBe4", kind="report", authors=["KnowBe4"], corporate=True, year="",
         title="KnowBe4 AI-native security awareness training",
         url="https://www.knowbe4.com/products/security-awareness-training", accessed="2027/01/01",
         cite=[r"KnowBe4(?:,| \()\s?n\.d\."]),
    dict(key="Microsoft2026", kind="report", authors=["Microsoft"], corporate=True, year="2026",
         title="Get started using Attack simulation training", publisher="Microsoft Learn",
         url="https://learn.microsoft.com/en-us/defender-office-365/attack-simulation-training-get-started",
         cite=[r"Microsoft(?:,| \()\s?2026"]),
    dict(key="OnePassword2026", kind="report", authors=["1Password"], corporate=True, year="2026",
         title="Use Watchtower to find account details you need to change", publisher="1Password Support",
         url="https://support.1password.com/watchtower/", cite=[r"1Password(?:,| \()\s?2026"]),
    dict(key="Yang2025", kind="report", authors=["Yang, A.", "Li, A.", "Yang, B.", "Zhang, B.", "Hui, B.", "Zheng, B.", "Yu, B.", "Gao, C.", "Huang, C.", "Lv, C.",
                  "Zheng, C.", "Liu, D.", "Zhou, F.", "Huang, F.", "Hu, F.", "Ge, H.", "Wei, H.", "Lin, H.", "Tang, J.",
                  "Qiu, Z."], year="2025",  # first 19 and last of 60+ authors
         title="Qwen3 technical report", publisher="arXiv", url="https://doi.org/10.48550/arXiv.2505.09388",
         cite=[r"Yang et al\.(?:,| \()\s?2025"]),
]

# MRW2 entries whose metadata was corrected in T16b; the Mendeley library still holds the old versions.
FIXED = [
    dict(key="Verizon2024", kind="report", authors=["Verizon Business"], corporate=True, year="2024",
         title="2024 data breach investigations report", publisher="Verizon",
         was='"2024 Data Breach Investigations Report. (n.d.)" (title used as author, no year)',
         cite=[r"Verizon Business(?:,| \()\s?2024"]),
    dict(key="IBM2025", kind="report", authors=["IBM"], corporate=True, year="2025",
         title="Cost of a data breach report 2025", url="https://www.ibm.com/reports/data-breach",
         accessed="2025/12/03",
         was='"Cost of a data breach 2025 | IBM. (n.d.)" (title used as author, no year)',
         cite=[r"IBM(?:,| \()\s?2025"]),
    dict(key="ENISA2019", kind="report", authors=["ENISA"], corporate=True, year="2019",
         title="Cybersecurity culture guidelines: Behavioural aspects of cybersecurity",
         publisher="European Union Agency for Cybersecurity",
         url="https://www.enisa.europa.eu/publications/cybersecurity-culture-guidelines-behavioural-aspects-of-cybersecurity",
         was='"Cybersecurity Culture Guidelines ... | ENISA. (n.d.)" (title used as author, no year)',
         cite=[r"ENISA(?:,| \()\s?2019"]),
    dict(key="Herley2009", kind="paper", authors=["Herley, C."], year="2009",
         title="So long, and no thanks for the externalities: The rational rejection of security advice by users",
         container="Proceedings of the 2009 Workshop on New Security Paradigms (NSPW '09)", pages="133-144",
         publisher="ACM", doi="10.1145/1719030.1719050",
         was="Herley (2010) without venue; year changed to 2009",
         cite=[r"(?<!& )(?<!and )Herley(?:,| \()\s?2009"]),
    dict(key="Kirlappos2014", kind="paper", authors=["Kirlappos, I.", "Parkin, S.", "Sasse, M. A."],
         year="2014",
         title="Learning from \u201cshadow security\u201d: Why understanding non-compliant behaviors provides the "
               "basis for effective security",
         container="Proceedings 2014 Workshop on Usable Security (USEC 2014)", publisher="Internet Society",
         doi="10.14722/USEC.2014.23007", was="Kirlappos et al. (2014) without venue",
         cite=[r"Kirlappos et al\.(?:,| \()\s?2014"]),
    dict(key="Krombholz2017", kind="paper",
         authors=["Krombholz, K.", "Mayer, W.", "Schmiedecker, M.", "Weippl, E."], year="2017",
         title="\u201cI have no idea what I\u2019m doing\u201d \u2013 On the usability of deploying HTTPS",
         container="26th USENIX Security Symposium (USENIX Security 17)", pages="1339-1356",
         publisher="USENIX Association",
         url="https://www.usenix.org/conference/usenixsecurity17/technical-sessions/presentation/krombholz",
         was='Krombholz et al. (n.d.) with a stray author "Research, S." and no venue',
         cite=[r"Krombholz et al\.(?:,| \()\s?2017"]),
    dict(key="Chawande2024", kind="article", authors=["Chawande, S."], year="2024",
         title="The role of artificial intelligence in cybersecurity",
         container="World Journal of Advanced Engineering Technology and Sciences", volume="11", issue="2",
         pages="683-696", doi="10.30574/wjaets.2024.11.2.0014",
         was='"Corresponding author" text in the title field, issue "2024(02)"',
         cite=[r"Chawande(?:,| \()\s?2024"]),
    dict(key="Ofusori2025", kind="article", authors=["Ofusori, L.", "Bokaba, T.", "Mhlongo, S."], year="2025",
         title="Explainability and interpretability of artificial intelligence use in cybersecurity",
         container="Discover Computing", volume="28", issue="1", article="241",
         doi="10.1007/s10791-025-09760-6",
         was='journal "Discover Computing 2025 28:1", page "241-"',
         cite=[r"Ofusori et al\.(?:,| \()\s?2025"]),
    dict(key="Zeijlemaker2025", kind="article",
         authors=["Zeijlemaker, S.", "Lemiesa, Y. K.", "Schröer, S. L.", "Abhishta, A.", "Siegel, M."],
         year="2025", title="How does AI transform cyber risk management?", container="Systems", volume="13",
         issue="10", article="835", doi="10.3390/systems13100835",
         was='journal "Systems 2025, Vol. 13, Page 835"',
         cite=[r"Zeijlemaker et al\.(?:,| \()\s?2025"]),
]

RIS_TYPE = dict(article="JOUR", paper="CPAPER", book="BOOK", software="COMP", report="RPRT",
                statute="STAT", poster="GEN")
BIB_TYPE = dict(article="article", paper="inproceedings", book="book", software="misc", report="techreport",
                statute="misc", poster="misc")


# ---------------------------------------------------------------- RIS
def ris(e):
    lines = [f"TY  - {RIS_TYPE[e['kind']]}", f"ID  - {e['key']}"]
    for a in e["authors"]:
        lines.append(f"AU  - {a}")
    if e.get("year"):
        lines.append(f"PY  - {e['year']}")
    if e.get("date"):
        lines.append(f"DA  - {e['date']}")
    lines.append(f"TI  - {e['title']}")
    if e.get("container"):
        lines.append(f"T2  - {e['container']}")
    if e["kind"] == "poster":
        lines.append("M3  - Poster presentation")
    if e.get("place"):
        lines.append(f"CY  - {e['place']}")
    if e.get("volume"):
        lines.append(f"VL  - {e['volume']}")
    if e.get("issue"):
        lines.append(f"IS  - {e['issue']}")
    if e.get("pages"):
        sp, ep = e["pages"].split("-")
        lines += [f"SP  - {sp}", f"EP  - {ep}"]
    if e.get("article"):
        lines.append(f"SP  - {e['article']}")
        lines.append(f"M1  - Article {e['article']}")
    if e.get("version"):
        lines.append(f"ET  - Version {e['version']}")
    if e.get("publisher"):
        lines.append(f"PB  - {e['publisher']}")
    if e.get("doi"):
        lines.append(f"DO  - {e['doi']}")
        lines.append(f"UR  - https://doi.org/{e['doi']}")
    if e.get("url"):
        lines.append(f"UR  - {e['url']}")
    if e.get("accessed"):
        lines.append(f"Y2  - {e['accessed']}")
    lines.append("ER  - ")
    return "\n".join(lines)


# ---------------------------------------------------------------- BibTeX
def bib_escape(s):
    return s.replace("&", r"\&").replace("%", r"\%").replace("_", r"\_")


def bib(e):
    f = {}
    if e.get("corporate"):
        f["author"] = " and ".join("{" + bib_escape(a) + "}" for a in e["authors"])
    else:
        f["author"] = " and ".join(e["authors"])
    title = bib_escape(e["title"])
    # protect capitals that APA sentence case must keep (acronyms, names) by bracing the whole title
    f["title"] = "{" + title + "}"
    if e.get("year"):
        f["year"] = e["year"]
    k = e["kind"]
    if e.get("container"):
        if k == "article":
            f["journal"] = bib_escape(e["container"])
        elif k == "paper":
            f["booktitle"] = bib_escape(e["container"])
        elif k == "statute":
            f["journal"] = bib_escape(e["container"])
        else:
            f["howpublished"] = bib_escape(e["container"])
    for name in ("volume", "issue"):
        if e.get(name):
            f["number" if name == "issue" else name] = e[name]
    if e.get("pages"):
        f["pages"] = e["pages"].replace("-", "--")
    if e.get("article"):
        f["pages"] = e["article"]
        f["note"] = f"Article {e['article']}"
    if e.get("publisher"):
        f["institution" if k == "report" else "publisher"] = bib_escape(e["publisher"])
    if e.get("version"):
        f["version"] = e["version"]
        f["note"] = "[Computer software]"
    if k == "poster":
        f["note"] = "[Poster presentation], " + e["place"]
        f["month"] = "nov"
    if e.get("date") and k == "statute":
        f["month"] = "apr"
    if e.get("doi"):
        f["doi"] = e["doi"]
    if e.get("url"):
        f["url"] = e["url"]
    if e.get("accessed"):
        f["urldate"] = e["accessed"].replace("/", "-")
    body = ",\n".join(f"  {name} = {{{val}}}" for name, val in f.items())
    return f"@{BIB_TYPE[k]}{{{e['key']},\n{body}\n}}"


# ---------------------------------------------------------------- report access
def norm(s):
    s = html.unescape(s)
    s = s.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    s = s.replace("\u2013", "-").replace("\u2014", "-")
    return re.sub(r"\s+", " ", s).strip().lower()


TOKEN = re.compile(r'<w:sdt>|<w:sdt\s[^>]*>|</w:sdt>|<w:tag w:val="([^"]*)"/>|<w:t(?:\s[^>]*)?>([^<]*)</w:t>'
                   r'|<w:pStyle w:val="([^"]*)"/>')


def read_paragraphs(docx):
    """Yield (style, text, mendeley_mask) per paragraph. mask[i] is True where character i is inside a
    Mendeley Cite citation content control."""
    xml = zipfile.ZipFile(docx).read("word/document.xml").decode("utf8")
    for p in re.findall(r"<w:p[ >].*?</w:p>", xml, flags=re.S):
        style, chars, mask, stack = "", [], [], []
        for m in TOKEN.finditer(p):
            tok = m.group(0)
            if tok.startswith("<w:sdt") and not tok.startswith("<w:sdtP") and not tok.startswith("<w:sdtC"):
                stack.append(False)
            elif tok == "</w:sdt>":
                if stack:
                    stack.pop()
            elif m.group(1) is not None:
                if stack and "MENDELEY_CITATION" in m.group(1):
                    stack[-1] = True
            elif m.group(2) is not None:
                t = html.unescape(m.group(2))
                chars.append(t)
                mask += [any(stack)] * len(t)
            elif m.group(3) is not None:
                style = m.group(3)
        yield style, "".join(chars), mask


def check(entries, bib_text):
    errors = []
    for e in entries:
        if norm(e["title"]) not in bib_text:
            errors.append(f"{e['key']}: title not in the report's Bibliography")
        ident = e.get("doi") or e.get("url")
        if ident and norm(ident) not in bib_text:
            errors.append(f"{e['key']}: DOI/URL {ident} not in the report's Bibliography")
        surname = norm(e["authors"][0].split(",")[0])
        if surname not in bib_text:
            errors.append(f"{e['key']}: first author {surname} not in the report's Bibliography")
    return errors


def citation_map(entries, paras):
    rows, heading = [], ""
    for style, text, mask in paras:
        if style.startswith("Heading"):
            heading = text.strip()
            continue
        if style == "ThesisReference" or heading.lower().startswith(("table of contents", "contents")):
            continue
        for e in entries:
            for pat in e["cite"]:
                for m in re.finditer(pat, text):
                    inside = any(mask[m.start():m.end()])
                    a = max(0, m.start() - 70)
                    snippet = text[a:m.end() + 20].replace("|", "/").strip()
                    rows.append((e["key"], heading, snippet, inside))
    return rows


def main():
    docx = Path(sys.argv[1]) if len(sys.argv) > 1 else DOCX
    paras = list(read_paragraphs(docx))
    bib_text = norm(" ".join(t for s, t, _ in paras if s == "ThesisReference"))
    errors = check(NEW + FIXED, bib_text)
    if errors:
        print("\n".join(errors))
        sys.exit(1)

    header = ("This file was generated by thesis/references/build_reference_exports.py from the Bibliography "
              "of MRW3_AntonAliaksandrau.docx.")
    for name, entries in (("mrw3_new_references", NEW), ("mrw2_corrected_references", FIXED)):
        (HERE / f"{name}.ris").write_text("\n\n".join(ris(e) for e in entries) + "\n", encoding="utf8")
        (HERE / f"{name}.bib").write_text(f"% {header}\n\n" + "\n\n".join(bib(e) for e in entries) + "\n",
                                          encoding="utf8")

    rows = citation_map(NEW + FIXED, paras)
    keys_cited = {r[0] for r in rows}
    missing = [e["key"] for e in NEW + FIXED if e["key"] not in keys_cited]
    out = ["# Where the exported references are cited (T24)", "",
           "Generated by `build_reference_exports.py` from the working copy. \"Mendeley control\" = the citation "
           "text sits inside a Mendeley Cite citation content control (MRW2 citations); \"plain text\" = typed "
           "text that Mendeley Cite does not know about (all MRW3 citations). Section = the nearest heading above.",
           "", f"Citations found: {len(rows)} ({sum(1 for r in rows if not r[3])} plain text, "
           f"{sum(1 for r in rows if r[3])} inside Mendeley controls).", ""]
    for title, entries in (("References added in MRW3 (`mrw3_new_references.ris`)", NEW),
                           ("MRW2 references corrected in T16b (`mrw2_corrected_references.ris`)", FIXED)):
        out += [f"## {title}", "", "| Reference | Section | Text around the citation | Form |", "|---|---|---|---|"]
        for e in entries:
            for key, heading, snippet, inside in rows:
                if key == e["key"]:
                    form = "Mendeley control" if inside else "plain text"
                    out.append(f"| {key} | {heading} | …{snippet} | {form} |")
        out.append("")
    out += ["## What was wrong in the Mendeley library (MRW2 entries)", "", "| Reference | Before T16b |",
            "|---|---|"]
    out += [f"| {e['key']} | {e['was']} |" for e in FIXED]
    out.append("")
    if missing:
        out += ["Not found in the body text: " + ", ".join(missing), ""]
    (HERE / "citation_map.md").write_text("\n".join(out), encoding="utf8")
    print(f"{len(NEW)} new + {len(FIXED)} corrected references exported; {len(rows)} citations mapped; "
          f"not cited: {missing or 'none'}")


if __name__ == "__main__":
    main()
