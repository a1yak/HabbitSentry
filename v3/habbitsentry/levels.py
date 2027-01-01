"""
User level per domain (Beginner / Intermediate / Expert) by fuzzy inference.

A Mamdani system (Mamdani & Assilian, 1975) for each of the four domains:
  1. fuzzification: a count or a timeout belongs to neighbouring sets to a degree
     between 0 and 1; on/off settings stay crisp;
  2. if-then rules: AND = minimum; the rules of a domain are complete and do not overlap;
  3. aggregation = maximum, defuzzification = centroid on a 0-100 scale;
  4. the level is the output set to which the centroid belongs most.

The system reads the scan features directly. It does not use or change the
fixed-weight hygiene score in core.py, so the two can be compared on the same scans.

The sets and rules are the author's proposal. They have not been derived from or
confirmed by experts. To change them, edit VARIABLES and RULE_BASE only.
"""

import math

MODEL_ID = "mamdani-author-v1"
LEVELS = ["Beginner", "Intermediate", "Expert"]
NOT_ENOUGH = "Not enough data"
INF = math.inf


def trapezoid(x, a, b, c, d):
    """Membership that rises from a to b, is 1 from b to c and falls from c to d."""
    if b <= x <= c:
        return 1.0
    if x <= a or x >= d:
        return 0.0
    return (x - a) / (b - a) if x < b else (d - x) / (d - c)


# Output sets on the 0-100 competency scale: symmetric, adjacent sets cross at 35 and 65.
OUTPUT = {
    "Beginner": (-INF, 0, 20, 50),
    "Intermediate": (20, 50, 50, 80),
    "Expert": (50, 80, 100, INF),
}


def _around(threshold):
    """Sets for an indicator whose baseline rule has a threshold t: fully 'low' up to t,
    'mid' peaks at 2t, fully 'high' from 3t. The hard limit becomes a gradual change, and
    a value that the baseline rule accepts never lowers the level."""
    t = threshold
    return {"low": (-INF, 0, t, 2 * t), "mid": (t, 2 * t, 2 * t, 3 * t), "high": (2 * t, 3 * t, INF, INF)}


# Sets for a count whose baseline rule fires from the first item: 'few' peaks at 1, 'many' is full at 5.
_COUNT = {"none": (-INF, 0, 0, 1), "few": (0, 1, 1, 5), "many": (1, 5, INF, INF)}

# name -> (sets, or None for an on/off setting; best value, used when the check could not be collected)
VARIABLES = {
    "firewall": (None, True),
    "encryption": (None, True),
    "lock_timeout": (_around(900), 0),        # seconds; 900 s is the limit of the baseline rule
    "safe_browsing": (None, True),
    "extensions": (_around(8), 0),
    "credential_files": (_COUNT, 0),
    "sensitive_files": (_COUNT, 0),           # Desktop + Downloads
    "archives": (_COUNT, 0),
    "desktop_files": (_around(100), 0),
    "password_manager": (None, True),
    "http_logins": (_COUNT, 0),
    "reused_usernames": (_COUNT, 0),
    "old_passwords": (_COUNT, 0),
}

# Domain -> rules (conditions, level, reason shown to the user). Several sets of one
# variable joined with "|" mean their union. A variable that is not named may have any value.
RULE_BASE = {
    "OS & Device Posture": [
        ({"firewall": False}, "Beginner", "the firewall is off"),
        ({"firewall": True, "encryption": False, "lock_timeout": "high"}, "Beginner",
         "the disk is not encrypted and the screen locks late or never"),
        ({"firewall": True, "encryption": False, "lock_timeout": "low|mid"}, "Intermediate",
         "the disk is not encrypted"),
        ({"firewall": True, "encryption": True, "lock_timeout": "mid|high"}, "Intermediate",
         "the screen could lock sooner"),
        ({"firewall": True, "encryption": True, "lock_timeout": "low"}, "Expert",
         "no weak device setting was found"),
    ],
    "Browser Security": [
        ({"safe_browsing": False, "extensions": "mid|high"}, "Beginner",
         "Safe Browsing is off and many extensions are installed"),
        ({"safe_browsing": False, "extensions": "low"}, "Intermediate",
         "Safe Browsing is off in at least one profile"),
        ({"safe_browsing": True, "extensions": "mid|high"}, "Intermediate",
         "many browser extensions are installed"),
        ({"safe_browsing": True, "extensions": "low"}, "Expert",
         "Safe Browsing is on and there are few extensions"),
    ],
    "File Organization": [
        ({"credential_files": "few|many"}, "Beginner", "passwords seem to be kept in plain files"),
        ({"credential_files": "none", "sensitive_files": "many"}, "Beginner",
         "many sensitive documents are on the Desktop or in Downloads"),
        ({"credential_files": "none", "sensitive_files": "few"}, "Intermediate",
         "a few sensitive documents are on the Desktop or in Downloads"),
        ({"credential_files": "none", "sensitive_files": "none", "archives": "many"}, "Intermediate",
         "many archives are kept on the Desktop or in Downloads"),
        ({"credential_files": "none", "sensitive_files": "none", "archives": "none|few",
          "desktop_files": "high"}, "Intermediate", "the Desktop holds a very large number of files"),
        ({"credential_files": "none", "sensitive_files": "none", "archives": "none|few",
          "desktop_files": "low|mid"}, "Expert", "no exposed sensitive files were found"),
    ],
    "Password Management": [
        ({"password_manager": False, "http_logins": "few|many"}, "Beginner",
         "there is no password manager and some saved logins use unencrypted sites"),
        ({"password_manager": False, "http_logins": "none", "reused_usernames": "many"}, "Beginner",
         "there is no password manager and many user names repeat across sites"),
        ({"password_manager": False, "http_logins": "none", "reused_usernames": "none|few"},
         "Intermediate", "no password manager was found"),
        ({"password_manager": True, "http_logins": "few|many"}, "Intermediate",
         "some saved logins use unencrypted sites"),
        ({"password_manager": True, "http_logins": "none", "reused_usernames": "many"},
         "Intermediate", "many user names repeat across sites"),
        ({"password_manager": True, "http_logins": "none", "reused_usernames": "none|few",
          "old_passwords": "many"}, "Intermediate", "many saved passwords are old"),
        ({"password_manager": True, "http_logins": "none", "reused_usernames": "none|few",
          "old_passwords": "none|few"}, "Expert", "a password manager is used"),
    ],
}


def inputs_from_features(f):
    """Scan features -> {variable: value, or None when the check could not be collected}.
    Files found by the optional content check are added to those found by their names."""
    def files(*names):
        if any(f.get(n) is None for n in names):
            return None
        return sum(f[n] + (f.get("content_" + n.replace("plaintext_", "")) or 0) for n in names)

    lock = f.get("screen_lock_timeout_seconds")
    if lock == -1:
        lock = None
    elif lock == 0:                            # never locks
        lock = INF
    browsers = f.get("browser_profiles_count") or 0
    return {
        "firewall": f.get("firewall_enabled"),
        "encryption": f.get("disk_encryption_enabled"),
        "lock_timeout": lock,
        "safe_browsing": (f.get("safe_browsing_disabled_profiles_count", 0) == 0) if browsers else None,
        "extensions": f.get("total_extensions_discovered") if browsers else None,
        "credential_files": files("plaintext_credential_files_count"),
        "sensitive_files": files("sensitive_files_desktop_count", "sensitive_files_downloads_count"),
        "archives": f.get("unencrypted_archives_count"),
        "desktop_files": f.get("desktop_file_count"),
        "password_manager": f.get("password_manager_detected"),
        "http_logins": f.get("insecure_http_passwords_count"),
        "reused_usernames": f.get("reused_usernames_count"),
        "old_passwords": f.get("stale_passwords_count"),
    }


def _membership(variable, wanted, value):
    sets = VARIABLES[variable][0]
    if sets is None:
        return 1.0 if value is wanted else 0.0
    return min(1.0, sum(trapezoid(value, *sets[s]) for s in wanted.split("|")))


def _centroid(strengths):
    num = den = 0.0
    for i in range(201):
        x = i / 2
        mu = max(min(w, trapezoid(x, *OUTPUT[level])) for level, w in strengths.items())
        num += x * mu
        den += mu
    return num / den


def memberships(value):
    """Degree to which a 0-100 value belongs to each level; the degrees add up to 1."""
    return {level: round(trapezoid(value, *OUTPUT[level]), 3) for level in LEVELS}


def _level_of(value):
    # max() keeps the first of equal memberships, so a tie gives the lower level
    return max(LEVELS, key=lambda level: trapezoid(value, *OUTPUT[level]))


def infer_domain(domain, inputs):
    """Level of one domain. An uncollected check takes its best value, so it never
    lowers the level; with fewer than half of the checks there is no level."""
    rules = RULE_BASE[domain]
    variables = list(dict.fromkeys(v for conditions, _, _ in rules for v in conditions))
    known = [v for v in variables if inputs.get(v) is not None]
    result = {"level": NOT_ENOUGH, "fuzzy_score": None, "memberships": None, "reason": "",
              "checks_used": len(known), "checks_total": len(variables)}
    if 2 * len(known) < len(variables):
        return result

    values = {v: inputs[v] if v in known else VARIABLES[v][1] for v in variables}
    strengths = dict.fromkeys(LEVELS, 0.0)
    fired = []
    for conditions, level, reason in rules:
        w = min(_membership(v, wanted, values[v]) for v, wanted in conditions.items())
        strengths[level] = max(strengths[level], w)
        fired.append((w, level, reason))
    value = _centroid(strengths)
    result["level"] = _level_of(value)
    result["fuzzy_score"] = round(value, 1)
    result["memberships"] = memberships(value)
    result["reason"] = max((x for x in fired if x[1] == result["level"]), key=lambda x: x[0])[2]
    return result


def infer_levels(features):
    """Levels of all domains and the overall level. The overall level follows the unweighted
    mean of the assessed domains, but is at most one step above the weakest domain."""
    inputs = inputs_from_features(features)
    domains = {d: infer_domain(d, inputs) for d in RULE_BASE}
    values = [r["fuzzy_score"] for r in domains.values() if r["fuzzy_score"] is not None]
    enough = 2 * len(values) >= len(domains)
    mean = sum(values) / len(values) if enough else None
    overall, reason = NOT_ENOUGH, "fewer than half of the areas could be checked"
    if enough:
        weakest = min((d for d in domains if domains[d]["level"] in LEVELS),
                      key=lambda d: LEVELS.index(domains[d]["level"]))
        by_mean, cap = LEVELS.index(_level_of(mean)), LEVELS.index(domains[weakest]["level"]) + 1
        overall = LEVELS[min(by_mean, cap)]
        reason = "average of the checked areas"
        if cap < by_mean:
            reason = "at most one step above your weakest area, %s" % weakest
    return {
        "model": MODEL_ID,
        "domains": domains,
        "overall": {"level": overall, "reason": reason,
                    "fuzzy_score": round(mean, 1) if enough else None,
                    "domains_used": len(values), "domains_total": len(domains)},
    }
