"""PrivaCoachScanner -- the pipeline orchestrator.

Wires the pieces together: build a SystemContext, run each collector, apply the
rules engine, assemble the report, and write it out. Deliberately thin -- all
real logic lives in the focused modules it calls.
"""

import json

from habbitsentry.system import SystemContext
from habbitsentry.findings import FindingsCollector
from habbitsentry.report import build_report
from habbitsentry.rules import evaluate_rules
from habbitsentry import collectors


class PrivaCoachScanner:
    def __init__(self, output_file="scan_results.json"):
        self.output_file = output_file
        self.ctx = SystemContext()
        self.findings = FindingsCollector()
        self.raw_features = {}
        self.behavior_report = {}

    def collect(self):
        """Run every feature extractor, storing raw aggregate metrics."""
        ctx = self.ctx
        self.raw_features["os_posture"] = collectors.extract_os_posture(ctx)
        self.raw_features["browser_metrics"] = collectors.extract_browser_metrics(ctx)
        self.raw_features["file_organization"] = collectors.extract_file_organization(ctx)
        self.raw_features["password_manager"] = collectors.detect_password_managers(ctx)
        self.raw_features["password_indicators"] = collectors.extract_password_indicators(ctx)
        return self.raw_features

    def analyze(self):
        """Apply rules and assemble the report from collected features."""
        evaluate_rules(self.raw_features, self.findings)
        self.behavior_report = build_report(
            self.ctx, self.findings, self.raw_features["browser_metrics"])
        return self.behavior_report

    def write(self):
        with open(self.output_file, "w", encoding="utf-8") as f:
            json.dump(self.behavior_report, f, indent=4)

    def run(self):
        print("[*] Launching local-only behavioural extraction engine...")
        if not self.ctx.elevated:
            print("[i] Running without elevation: some posture checks may be marked 'unknown'.")

        self.collect()
        self.analyze()
        self.write()

        portfolio = self.behavior_report["competency_portfolio"]
        print(f"[+] Scan complete. Results saved to: {self.output_file}")
        print(f"[+] Environments: {self.behavior_report['discovered_environments'] or 'none detected'}")
        print(f"[+] Domain scores: {portfolio['domain_scores']}")
        print(f"[+] Overall behavioural hygiene score: "
              f"{portfolio['overall_behavioral_hygiene_score']}/100")

        return self.behavior_report
