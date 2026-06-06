"""Command-line entry point for PrivaCoach."""

import argparse

from habbitsentry.scanner import PrivaCoachScanner


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="PrivaCoach local-only behavioural security scanner.")
    parser.add_argument("-o", "--output", default="scan_results.json",
                        help="Path for the JSON report (default: scan_results.json)")
    args = parser.parse_args(argv)

    PrivaCoachScanner(output_file=args.output).run()


if __name__ == "__main__":
    main()
