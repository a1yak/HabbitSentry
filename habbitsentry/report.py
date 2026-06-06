"""Final report assembly.

Turns the populated ``FindingsCollector`` plus collected metrics into the
serialisable behaviour report. The competency portfolio and upskilling plan
are both derived here so the scanner pipeline stays a thin orchestrator.
"""

from datetime import datetime, timezone

from habbitsentry.config import ENGINE_VERSION, SEVERITY_ORDER

_PRIVACY_NOTE = (
    "Local-only scan. Only aggregate counts are stored. "
    "Usernames, origins, and file names are read transiently and "
    "never persisted. Password values are never read."
)


def build_report(ctx, findings, browser_metrics):
    """Assemble the final report dict from scan state."""
    domain_scores = findings.domain_scores
    overall = round(sum(domain_scores.values()) / len(domain_scores))

    upskilling_plan = [{
        "competency_gap": gap,
        "recommended_module": f"Introduction to {gap}",
        "estimated_time_investment": "20-30 min",
    } for gap in sorted(findings.competency_gaps)]

    anomalies = sorted(
        findings.anomalies,
        key=lambda a: SEVERITY_ORDER.index(a["risk_level"]))

    return {
        "meta": {
            "engine_version": ENGINE_VERSION,
            "scan_timestamp_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "target_os": ctx.os_type,
            "elevated_privileges": ctx.elevated,
            "privacy_note": _PRIVACY_NOTE,
            "uncollected_checks": ctx.uncollected_checks,
        },
        "discovered_environments": browser_metrics["detected_browsers_and_profiles"],
        "competency_portfolio": {
            "domain_scores": domain_scores,
            "overall_behavioral_hygiene_score": overall,
        },
        "anomalies": anomalies,
        "upskilling_plan": upskilling_plan,
    }
