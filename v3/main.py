"""
HabbitSentry entry point.

    HabbitSentry            -> participant app (window)
    HabbitSentry --cli      -> print the full report as JSON
    HabbitSentry --diagnose -> print raw probe results (for checking a new machine)
    HabbitSentry --cli --check-contents -> also check inside files (optional content check)
    HabbitSentry --home DIR -> scan a seeded test folder instead of the real home
"""

import argparse
import json
import sys

from habbitsentry import config
from habbitsentry.core import Scanner


def main():
    ap = argparse.ArgumentParser(prog=config.APP_NAME)
    ap.add_argument("--cli", action="store_true", help="run without a window and print the report")
    ap.add_argument("--diagnose", action="store_true", help="print raw probe values and diagnostics")
    ap.add_argument("--home", help="scan this folder as if it were the user's home (testing)")
    ap.add_argument("--check-contents", action="store_true",
                    help="with --cli or --diagnose: also open text and office files and count those with "
                         "login details or personal numbers")
    args = ap.parse_args()

    if args.cli or args.diagnose:
        report = Scanner(home_override=args.home, check_contents=args.check_contents).scan()
        if args.diagnose:
            out = {"meta": report["meta"], "features": report["features"],
                   "diagnostics": report["diagnostics"]}
        else:
            out = report
        print(json.dumps(out, indent=2, ensure_ascii=False))
        return 0

    try:
        from habbitsentry.gui import run
    except ImportError as exc:  # no Tk available
        print("Window mode is unavailable (%s). Use --cli." % exc, file=sys.stderr)
        return 1
    run(home_override=args.home)
    return 0


if __name__ == "__main__":
    sys.exit(main())
