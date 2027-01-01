"""
Show the user levels and the upskilling plan for data files that were saved earlier.

    python tools/show_plan.py <file.json> [<file.json> ...]

Works with participant data files of any version and with full personal reports.
Nothing is written. Keep participant files outside the public repository.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from habbitsentry.core import build_report  # noqa: E402


def report_from_file(path):
    d = json.loads(Path(path).read_text(encoding="utf-8"))
    os_type = (d.get("os") or {}).get("family") or (d.get("meta") or {}).get("target_os")
    browsers = d.get("browsers_detected") or d.get("discovered_environments") or []
    return build_report(dict(d["features"], browsers_detected=browsers), os_type, [], {})


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    for path in sys.argv[1:]:
        try:
            report = report_from_file(path)
        except (OSError, ValueError, KeyError, TypeError) as exc:
            print("skipped %s: %r" % (path, exc))
            continue
        portfolio = report["competency_portfolio"]
        levels = portfolio["user_levels"]
        print("=== %s\nOverall: %s" % (Path(path).name, levels["overall"]["level"]))
        for domain, res in levels["domains"].items():
            print("  %-20s score %3d/100  %-15s %s" % (domain, portfolio["domain_scores"][domain],
                                                       res["level"], res["reason"]))
        for step in report["upskilling_plan"]:
            print("%2d. [%s] %s (priority %.0f)" % (step["priority"], step["risk_level"],
                                                    step["competency_gap"], step["priority_score"]))
            print("      why:   " + step["why"])
            for action in step["actions"]:
                print("      do:    " + action)
            for res in step["resources"]:
                print("      learn: %s (%s, match %.0f)\n             %s\n             %s"
                      % (res["title"], res["provider"], res["match"], res["why"], res["url"]))
        print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
