"""D2: off-the-shelf PII detection (thesis Section 2.3).

Planned: Presidio (Microsoft) and a GLiNER model with their default entity types; a file is flagged
when a credential or personal-identifier entity is found. In this environment only Presidio could be
installed (GLiNER models and the local language model of D4 are downloaded from huggingface.co, which
the network policy of the build environment blocks; see STATE.md, task T12). D2 is therefore
"Presidio only" until GLiNER can be installed.

Presidio is used exactly with its defaults: AnalyzerEngine() with the default spaCy model
(en_core_web_lg), the default recognizers, language "en" (the only language for which the default
recognizers are registered) and the default score threshold. A file is flagged when Presidio finds
at least one entity of the identifier or credential types below. Contact data, names, places,
dates, URLs, IP/MAC addresses and UUIDs do not count, because Table 2 of the thesis does not treat
them as sensitive on their own. The set was fixed before D2 was run on any corpus.

Needs the packages in requirements-d2.txt (run with a Python that has them installed).
"""

from presidio_analyzer import AnalyzerEngine

IDENTIFIER_ENTITIES = {
    "CREDIT_CARD", "CRYPTO", "IBAN_CODE", "MEDICAL_LICENSE", "UK_NHS", "US_BANK_NUMBER",
    "US_DRIVER_LICENSE", "US_ITIN", "US_PASSPORT", "US_SSN",
}

_ENGINE = None


def _engine():
    global _ENGINE
    if _ENGINE is None:
        _ENGINE = AnalyzerEngine()
    return _ENGINE


def d2_presidio(path, name, text):
    res = _engine().analyze(text=text, language="en")
    hits = sorted({(r.entity_type, round(r.score, 2)) for r in res if r.entity_type in IDENTIFIER_ENTITIES})
    return bool(hits), " ".join("%s:%.2f" % h for h in hits[:8])
