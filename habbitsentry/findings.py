"""Findings accumulation and deterministic scoring.

``FindingsCollector`` is the single place that turns a detected problem into
(1) an anomaly record, (2) a deterministic score deduction, and (3) a
competency gap. Keeping this logic in one class means the rules engine only
describes *what* is wrong, never *how* it is scored.
"""

from habbitsentry.config import (
    ALL_DOMAINS,
    DOMAIN_START_SCORE,
    SEVERITY_WEIGHTS,
)


class FindingsCollector:
    """Accumulates anomalies, per-domain scores, and competency gaps."""

    def __init__(self):
        self.anomalies = []
        self.competency_gaps = set()
        self.domain_scores = {d: DOMAIN_START_SCORE for d in ALL_DOMAINS}

    def add(self, fid, domain, severity, finding, remediation, competency):
        """Record one finding. ``score_impact`` is derived solely from
        severity so the scoring stays explainable."""
        impact = SEVERITY_WEIGHTS[severity]
        self.anomalies.append({
            "id": fid,
            "domain": domain,
            "risk_level": severity,
            "finding": finding,
            "remediation": remediation,
            "competency_gap": competency,
            "score_impact": -impact,
        })
        self.domain_scores[domain] = max(0, self.domain_scores[domain] - impact)
        self.competency_gaps.add(competency)
