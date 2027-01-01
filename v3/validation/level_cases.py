"""
Checks for the user levels, the upskilling plan and the participant ID.

    python validation/level_cases.py

Run by run_validation.py as well. The expected levels state what the proposed rule
base should do; they are not expert judgements.
"""

import itertools
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from habbitsentry import participant  # noqa: E402
from habbitsentry.core import RULES, SEVERITY_IMPACT, build_report  # noqa: E402
from habbitsentry.levels import INF, LEVELS, NOT_ENOUGH, RULE_BASE, infer_domain, infer_levels  # noqa: E402
from habbitsentry.plan import SEVERITY_ORDER, MATCH_POINTS, build_plan, load_catalogue, rank_resources  # noqa: E402

OS, BROWSER, FILES, PASSWORDS = RULE_BASE
CLEAN = {
    "firewall_enabled": True, "disk_encryption_enabled": True, "screen_lock_timeout_seconds": 300,
    "browser_profiles_count": 1, "safe_browsing_disabled_profiles_count": 0, "total_extensions_discovered": 2,
    "plaintext_credential_files_count": 0, "sensitive_files_desktop_count": 0,
    "sensitive_files_downloads_count": 0, "unencrypted_archives_count": 0, "desktop_file_count": 10,
    "total_saved_passwords": 0, "insecure_http_passwords_count": 0, "stale_passwords_count": 0,
    "reused_usernames_count": 0, "password_manager_detected": True,
}
B, I, E = LEVELS

# (domain, changes to CLEAN, expected level)
CASES = [
    (OS, {}, E),
    (OS, {"firewall_enabled": False}, B),
    (OS, {"disk_encryption_enabled": False}, I),
    (OS, {"disk_encryption_enabled": False, "screen_lock_timeout_seconds": 0}, B),
    (OS, {"screen_lock_timeout_seconds": 0}, I),
    (OS, {"screen_lock_timeout_seconds": 900}, E),
    (OS, {"screen_lock_timeout_seconds": 1800}, I),
    (OS, {"disk_encryption_enabled": None}, E),                      # unknown does not lower the level
    (OS, {"disk_encryption_enabled": None, "screen_lock_timeout_seconds": -1}, NOT_ENOUGH),
    (BROWSER, {}, E),
    (BROWSER, {"total_extensions_discovered": 7}, E),
    (BROWSER, {"total_extensions_discovered": 16}, I),
    (BROWSER, {"safe_browsing_disabled_profiles_count": 1}, I),
    (BROWSER, {"safe_browsing_disabled_profiles_count": 1, "total_extensions_discovered": 16}, B),
    (BROWSER, {"browser_profiles_count": 0}, NOT_ENOUGH),
    (FILES, {}, E),
    (FILES, {"plaintext_credential_files_count": 1}, B),
    (FILES, {"sensitive_files_desktop_count": 1}, I),
    (FILES, {"sensitive_files_desktop_count": 2, "sensitive_files_downloads_count": 3}, B),
    (FILES, {"unencrypted_archives_count": 6}, I),
    (PASSWORDS, {}, E),
    (PASSWORDS, {"password_manager_detected": False}, I),
    (PASSWORDS, {"password_manager_detected": False, "insecure_http_passwords_count": 1}, B),
    (PASSWORDS, {"password_manager_detected": False, "reused_usernames_count": 5}, B),
    (PASSWORDS, {"insecure_http_passwords_count": 1}, I),
]

# Values from best to worst, to check that a worse value never raises the level.
_GRID = {
    "firewall": [True, False], "encryption": [True, False], "safe_browsing": [True, False],
    "password_manager": [True, False], "lock_timeout": [60, 900, 1000, 1200, 1350, 1500, 1800, 2000, 2250, 2700, INF],
    "extensions": [0, 7, 8, 9, 10, 11, 12, 13, 14, 16, 18, 20, 24, 30], "desktop_files": [0, 100, 120, 150, 180, 200, 250, 300, 400],
}
_COUNTS = [0, 1, 2, 3, 4, 5, 9]


def _check_rule_bases(errors):
    for domain, rules in RULE_BASE.items():
        names = list(dict.fromkeys(v for conditions, _, _ in rules for v in conditions))
        grid = [_GRID.get(n, _COUNTS) for n in names]
        level = {}
        for idx in itertools.product(*(range(len(g)) for g in grid)):
            try:
                res = infer_domain(domain, {n: g[i] for n, g, i in zip(names, grid, idx)})
            except ZeroDivisionError:
                errors.append("%s: no rule fires for %s" % (domain, idx))
                return
            level[idx] = LEVELS.index(res["level"])
        for idx, lev in level.items():
            for k in range(len(idx)):
                worse = idx[:k] + (idx[k] + 1,) + idx[k + 1:]
                if level.get(worse, -1) > lev:
                    errors.append("%s: a worse %s raises the level at %s" % (domain, names[k], idx))


def _check_levels_match_findings(errors):
    """A level below Expert must come with a finding, so the plan has something to offer."""
    values = {
        "firewall_enabled": [True, False], "disk_encryption_enabled": [True, False],
        "screen_lock_timeout_seconds": [0, 60, 900, 901], "safe_browsing_disabled_profiles_count": [0, 1],
        "total_extensions_discovered": [0, 7, 8], "plaintext_credential_files_count": [0, 1],
        "sensitive_files_desktop_count": [0, 1], "sensitive_files_downloads_count": [0, 1],
        "unencrypted_archives_count": [0, 1], "desktop_file_count": [0, 100, 101],
        "password_manager_detected": [True, False], "insecure_http_passwords_count": [0, 1],
        "stale_passwords_count": [0, 1], "reused_usernames_count": [0, 1],
    }
    for name, options in values.items():
        for value in options:
            report = build_report(dict(CLEAN, **{name: value}), "Windows", [], {})
            found = {f["domain"] for f in report["anomalies"]}
            for domain, res in report["competency_portfolio"]["user_levels"]["domains"].items():
                if res["level"] != E and domain not in found:
                    errors.append("%s is %s without a finding (%s=%s)" % (domain, res["level"], name, value))


def _check_plan(errors):
    catalogue = load_catalogue()
    if not catalogue:
        errors.append("the learning catalogue could not be read")
        return
    gaps = {rule[2] for rule in RULES.values()}
    for e in catalogue:
        for gap in [e["gap"]] + e["also"]:
            if gap not in gaps:
                errors.append("catalogue %s: unknown competency gap %r" % (e["id"], gap))
    for gap in sorted(gaps):
        if not rank_resources(catalogue, gap, {B: 1.0}, "Windows", ["Google Chrome"]):
            errors.append("no Windows resource for the gap %r" % gap)

    worst = dict(CLEAN, firewall_enabled=False, disk_encryption_enabled=False, screen_lock_timeout_seconds=0,
                 safe_browsing_disabled_profiles_count=1, total_extensions_discovered=20,
                 plaintext_credential_files_count=2, sensitive_files_desktop_count=3,
                 sensitive_files_downloads_count=3, unencrypted_archives_count=6, desktop_file_count=300,
                 total_saved_passwords=9, insecure_http_passwords_count=1, stale_passwords_count=6,
                 reused_usernames_count=5, password_manager_detected=False)
    for os_type, other in (("Windows", "linux"), ("Linux", "windows")):
        report = build_report(dict(worst, browsers_detected=["Google Chrome"]), os_type, [], {})
        plan = report["upskilling_plan"]
        ranks = [SEVERITY_ORDER.index(p["risk_level"]) for p in plan]
        if ranks != sorted(ranks) or [p["priority"] for p in plan] != list(range(1, len(plan) + 1)):
            errors.append("%s: the plan is not ordered by severity" % os_type)
        for p in plan:
            matches = [r["match"] for r in p["resources"]]
            if matches != sorted(matches, reverse=True) or not p["why"]:
                errors.append("%s: step %d is not ranked or explained" % (os_type, p["priority"]))
            for r in p["resources"]:
                if abs(sum(r["match_points"].values()) - r["match"]) > 0.05 or not r["why"]:
                    errors.append("%s: the match of %s is not explained by its points" % (os_type, r["id"]))
        if len(report["anomalies"]) != len(RULES) or {p["competency_gap"] for p in plan} != gaps:
            errors.append("%s: the plan does not cover every gap once" % os_type)
        platform = {e["id"]: e["platform"] for e in catalogue}
        for p in plan:
            for r in p["resources"]:
                named = platform[r["id"]]
                if other in named and os_type.lower() not in named:
                    errors.append("%s: %s is for another system" % (os_type, r["id"]))

    def row(ident, level, platform="any", partial=False):
        return {"id": ident, "title": ident, "provider": "", "gap": "G", "also": [], "url": "https://x",
                "level": level, "translations": {}, "languages": ["EN"], "platform": platform,
                "minutes": 5, "partial": partial}
    rows = [row("adv", 2), row("mid", 1), row("part", 0, partial=True), row("beg", 0), row("mac", 0, "macos")]
    for degrees, expected in (({B: 1.0}, ["beg", "part"]), ({I: 1.0}, ["mid", "adv"]), ({E: 1.0}, ["adv", "mid"]),
                              ({B: 0.6, I: 0.4}, ["beg", "mid"]), (None, ["beg", "part"])):
        got = [r["id"] for r in rank_resources(rows, "G", degrees, "Linux", [])]
        if got != expected:
            errors.append("resources for %s: expected %s, got %s" % (degrees, expected, got))
    if sum(MATCH_POINTS.values()) != 100:
        errors.append("the match points do not add up to 100")
    # The ranker promise: a more serious finding stays above a less serious one, whatever
    # the levels of the two areas are, and also when one of them has no level.
    scores = {}
    for rule_id, (domain, severity, gap, remediation) in RULES.items():
        for fuzzy in (None, 18.4, 50.0, 81.6):
            finding = {"id": rule_id, "domain": domain, "risk_level": severity, "competency_gap": gap,
                       "remediation": remediation, "score_impact": -SEVERITY_IMPACT[severity]}
            level = {"domains": {domain: {"level": NOT_ENOUGH, "fuzzy_score": fuzzy, "memberships": None}}}
            scores.setdefault(severity, []).append(
                build_plan([finding], level, "Windows", [], [])[0]["priority_score"])
    for a, b in zip(SEVERITY_ORDER, SEVERITY_ORDER[1:]):
        if min(scores[a]) <= max(scores[b]):
            errors.append("a %s finding can rank below a %s one" % (a, b))
    report = build_report(dict(CLEAN, firewall_enabled=False, disk_encryption_enabled=None,
                               screen_lock_timeout_seconds=-1, password_manager_detected=False,
                               insecure_http_passwords_count=1, reused_usernames_count=5), "Windows", [], {})
    ranks = [SEVERITY_ORDER.index(p["risk_level"]) for p in report["upskilling_plan"]]
    if ranks != sorted(ranks):
        errors.append("an area without a level breaks the order by severity")


def _check_participant_id(errors):
    with tempfile.TemporaryDirectory() as home:
        first = participant.new_id()
        if participant.load_id(home) is not None:
            errors.append("an ID exists before it was saved")
        participant.keep_id(first, home)
        if participant.load_id(home) != first:
            errors.append("the saved ID is not read back")
        participant.id_file(home).write_text("someone@example.com", encoding="utf-8")
        if participant.load_id(home) is not None:
            errors.append("a damaged ID file is accepted")
        if not participant.forget_id(home) or participant.id_file(home).exists():
            errors.append("the ID is not deleted")


def run(verbose=True):
    errors = []
    for domain, changes, expected in CASES:
        got = infer_levels(dict(CLEAN, **changes))["domains"][domain]["level"]
        if got != expected:
            errors.append("%s %s: expected %s, got %s" % (domain, changes, expected, got))
    for changes, expected in (({}, E), ({"plaintext_credential_files_count": 1}, I)):
        got = infer_levels(dict(CLEAN, **changes))["overall"]["level"]
        if got != expected:
            errors.append("overall %s: expected %s, got %s" % (changes, expected, got))
    _check_rule_bases(errors)
    _check_levels_match_findings(errors)
    _check_plan(errors)
    _check_participant_id(errors)
    if verbose:
        print("Level, plan and ID checks: %s (%d level cases)"
              % ("all passed" if not errors else "%d FAILED" % len(errors), len(CASES)))
        for e in errors:
            print("  WRONG", e)
    return errors


if __name__ == "__main__":
    sys.exit(1 if run() else 0)
