"""
Ranked and explained upskilling plan: findings + fuzzy levels + learning catalogue.

Ranker. One step per competency gap, ordered by a priority from 0 to 100:
    priority = severity weight x (1 + need) / 60 x 100
    severity weight  the weight of the gap's most serious finding (30, 18, 10 or 5)
    need             1 - fuzzy score / 100 of the domain, so a weaker area comes first;
                     0.5 when the domain has no level
With the scores the fuzzy model can give (18-82), a more serious finding always stays
above a less serious one, and the need orders gaps of equal severity.

Inside a step, resources are ordered by a match from 0 to 100, the sum of MATCH_POINTS.
The level part uses the fuzzy memberships: a user who is 60% Beginner and 40%
Intermediate gets both kinds of material, in that proportion.

Explainer. Every sentence is built from the values that produced the order, and the
points are kept in the report, so each explanation can be checked. No model is trained
and no language model is used. The weights are the author's proposal.

The catalogue is thesis/learning_catalogue/catalogue.csv. It is read as data: new
rows and the experts' columns (expert_level, expert_keep_yes_no) need no code change.
"""

import csv
import sys
from pathlib import Path
from urllib.parse import quote, urlsplit

from .levels import LEVELS

SEVERITY_IMPACT = {"CRITICAL": 30, "HIGH": 18, "MEDIUM": 10, "LOW": 5}     # also the weights of the score
SEVERITY_ORDER = list(SEVERITY_IMPACT)
UNKNOWN_NEED = 0.5                      # an area without a level counts as average
MAX_PRIORITY_RAW = 60                   # severity weight 30 x (1 + need 1)
MATCH_POINTS = {"level": 45, "topic": 25, "language": 20, "browser": 5, "length": 5}
MAX_RESOURCES = 2
LONG_MINUTES = 60                       # courses score lower than short articles
# The catalogue calls the top level "Advanced".
_CATALOGUE_LEVELS = {"beginner": 0, "intermediate": 1, "advanced": 2, "expert": 2}
_OS_WORDS = {"Windows": "windows", "Linux": "linux", "Darwin": "macos"}


def catalogue_path():
    bundled = getattr(sys, "_MEIPASS", None)          # inside the PyInstaller executable
    if bundled:
        return Path(bundled) / "data" / "catalogue.csv"
    return Path(__file__).resolve().parents[2] / "thesis" / "learning_catalogue" / "catalogue.csv"


def _web_url(text):
    """A clickable web address, or None for an empty cell or a remark."""
    text = (text or "").strip()
    if text.endswith("(machine translation)"):
        text = text[: -len("(machine translation)")].strip()
    parts = urlsplit(text)
    if parts.scheme not in ("http", "https") or not parts.netloc:
        return None
    return quote(text, safe=":/?#[]@!$&'()*+,;=%~")


def _split(text):
    return [p.strip() for p in (text or "").split(";") if p.strip()]


def load_catalogue(path=None):
    """Usable catalogue rows; an unreadable file gives an empty catalogue, so the
    plan still shows what to do."""
    try:
        with open(path or catalogue_path(), newline="", encoding="utf-8-sig") as fh:
            rows = list(csv.DictReader(fh))
    except (OSError, UnicodeDecodeError, csv.Error):
        return []
    entries = []
    for row in rows:
        url = _web_url(row.get("url"))
        words = (row.get("expert_level") or row.get("level_proposed") or "").lower().split()
        rejected = (row.get("expert_keep_yes_no") or "").strip().lower() == "no"
        if not url or rejected or not words or words[0] not in _CATALOGUE_LEVELS:
            continue
        languages = [x for x in (row.get("languages_verified") or "").split("/") if x]
        minutes = (row.get("est_reading_minutes") or "").strip()
        entries.append({
            "id": row.get("id", ""), "title": row.get("title", ""), "provider": row.get("provider", ""),
            "gap": (row.get("competency_gap") or "").strip(), "also": _split(row.get("also_covers_gaps")),
            "url": url, "level": _CATALOGUE_LEVELS[words[0]],
            "translations": {lang: link for lang, link in (("LT", _web_url(row.get("url_lt"))),
                                                           ("RU", _web_url(row.get("url_ru"))))
                             if link and lang in languages},
            "languages": languages, "platform": (row.get("platform") or "").lower(),
            "minutes": int(minutes) if minutes.isdigit() else None,
            "partial": (row.get("fit_note") or "").strip().lower().startswith("partial"),
        })
    return entries


def _fits_os(entry, os_type):
    named = [w for w in _OS_WORDS.values() if w in entry["platform"]]
    return not named or _OS_WORDS.get(os_type) in named


def _fits_browser(entry, browsers):
    text = entry["platform"]
    if "all browsers" in text or not ("chrome" in text or "firefox" in text):
        return True
    has_firefox = any("firefox" in b.lower() for b in browsers)
    has_chromium = any("firefox" not in b.lower() for b in browsers)
    return ("firefox" in text and has_firefox) or ("chrome" in text and has_chromium)


def percent(degrees):
    """{'Beginner': 0.6, 'Intermediate': 0.4, ...} -> '60% Beginner and 40% Intermediate'."""
    full = [name for name, w in degrees.items() if w > 0.99]
    if full:
        return full[0]
    parts = [(w, name) for name, w in degrees.items() if round(100 * w) > 0]
    return " and ".join("%d%% %s" % (round(100 * w), name) for w, name in parts)


def _match(entry, gap, degrees, browsers):
    """Points per criterion and the sentence that explains them."""
    closeness = sum(w * (1 - abs(entry["level"] - LEVELS.index(name)) / 2) for name, w in degrees.items())
    primary = gap == entry["gap"]
    topic = (1.0 if not entry["partial"] else 0.5) if primary else (0.25 if not entry["partial"] else 0.0)
    english = "EN" in entry["languages"]
    browser = _fits_browser(entry, browsers)
    short = (entry["minutes"] or 0) <= LONG_MINUTES
    shares = {"level": closeness, "topic": topic, "language": float(english),
              "browser": float(browser), "length": float(short)}
    points = {k: round(MATCH_POINTS[k] * v, 1) for k, v in shares.items()}

    name = LEVELS[entry["level"]]
    if closeness > 0.99:
        why = ["%s material for your level" % name]
    else:
        why = ["%s material, and you are %s here" % (name, percent(degrees))]
    if primary:
        why.append("it covers part of this problem" if entry["partial"] else "it is about this problem")
    else:
        why.append("its main topic is %s, but it also covers this problem" % entry["gap"])
    if not english:
        why.append("it is not in English")
    if not browser:
        why.append("it is written for another browser")
    if not short:
        why.append("it is a long course")
    return points, "; ".join(why)


def rank_resources(catalogue, gap, degrees, os_type, browsers):
    """The MAX_RESOURCES best resources for one gap. degrees: the fuzzy memberships of
    the user's level, or None when there is no level (then as for a beginner)."""
    degrees = degrees or {"Beginner": 1.0}
    ranked = []
    for e in catalogue:
        if (gap != e["gap"] and gap not in e["also"]) or not _fits_os(e, os_type):
            continue
        points, why = _match(e, gap, degrees, browsers)
        ranked.append({
            "id": e["id"], "title": e["title"], "provider": e["provider"], "url": e["url"],
            "level": LEVELS[e["level"]], "minutes": e["minutes"], "languages": e["languages"],
            "translations": e["translations"], "match": round(sum(points.values()), 1),
            "match_points": points, "why": why,
        })
    ranked.sort(key=lambda r: -r["match"])          # stable: equal matches keep the catalogue order
    return ranked[:MAX_RESOURCES]


def _explain_step(step, previous, degrees):
    """Why a step has its place, from the values the ranker used."""
    level = "you are %s in %s" % (percent(degrees), step["domain"]) if degrees else \
        "your level in %s is not known" % step["domain"]
    text = "Its most serious finding is %s, and %s." % (step["risk_level"], level)
    if previous is None:
        return text
    n = previous["priority"]
    if previous["risk_level"] != step["risk_level"]:
        return text + " It comes after step %d, which is %s." % (n, previous["risk_level"])
    if previous["domain"] == step["domain"] or previous["priority_score"] == step["priority_score"]:
        return text + " Step %d has the same priority, so you can take either first." % n
    if step["level"] not in LEVELS or previous["level"] not in LEVELS:
        return text + " Step %d is equally serious; an area without a known level counts as average." % n
    return text + " Step %d is equally serious, but your level is lower there." % n


def build_plan(findings, levels, os_type, browsers, catalogue=None):
    """findings: core.evaluate_rules(); levels: levels.infer_levels()."""
    if catalogue is None:
        catalogue = load_catalogue()
    gaps = {}
    for f in findings:                              # already sorted, most serious first
        gaps.setdefault(f["competency_gap"], []).append(f)

    steps = []
    for gap, group in gaps.items():
        result = levels["domains"][group[0]["domain"]]
        fuzzy = result["fuzzy_score"]
        need = UNKNOWN_NEED if fuzzy is None else 1 - fuzzy / 100
        weight = SEVERITY_IMPACT[group[0]["risk_level"]]
        steps.append({
            "priority": 0,
            "priority_score": round(100 * weight * (1 + need) / MAX_PRIORITY_RAW, 1),
            "competency_gap": gap,
            "domain": group[0]["domain"],
            "level": result["level"],
            "risk_level": group[0]["risk_level"],
            "why": "",
            "finding_ids": [f["id"] for f in group],
            "actions": [f["remediation"] for f in group],
            "resources": rank_resources(catalogue, gap, result["memberships"], os_type, browsers),
        })
    steps.sort(key=lambda s: -s["priority_score"])  # stable: ties keep the order of the findings
    previous = None
    for number, step in enumerate(steps, 1):
        step["priority"] = number
        step["why"] = _explain_step(step, previous, levels["domains"][step["domain"]]["memberships"])
        previous = step
    return steps
