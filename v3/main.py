"""
HabbitSentry entry point.

    HabbitSentry            -> participant app (window)
    HabbitSentry --cli      -> print the full report as JSON
    HabbitSentry --diagnose -> print raw probe results (for checking a new machine)
    HabbitSentry --cli --check-contents -> also check inside files (optional content check)
    HabbitSentry --cli --check-contents thorough -> the same with the large model, downloaded once
    HabbitSentry --home DIR -> scan a seeded test folder instead of the real home
"""

import argparse
import json
import sys

from habbitsentry import config, gliner_detector
from habbitsentry.core import Scanner


def main():
    ap = argparse.ArgumentParser(prog=config.APP_NAME)
    ap.add_argument("--cli", action="store_true", help="run without a window and print the report")
    ap.add_argument("--diagnose", action="store_true", help="print raw probe values and diagnostics")
    ap.add_argument("--home", help="scan this folder as if it were the user's home (testing)")
    ap.add_argument("--check-contents", nargs="?", const="quick", choices=["quick", "thorough"],
                    help="with --cli or --diagnose: also open text and office files and count those with "
                         "login details or personal numbers; 'thorough' downloads a model of about "
                         "410 MB the first time")
    args = ap.parse_args()

    if args.cli or args.diagnose:
        detector = {None: None, "quick": config.CONTENT_DETECTOR, "thorough": config.THOROUGH_DETECTOR}[args.check_contents]
        if detector == config.THOROUGH_DETECTOR and not gliner_detector.downloaded():
            gliner_detector.download()
        report = Scanner(home_override=args.home, check_contents=detector).scan()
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
