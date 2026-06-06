"""PrivaCoach: Local-Only Behavioral Cybersecurity Risk Scanner.

Master's Thesis Prototype (Vilnius Tech) -- "Automated Cybersecurity
Competency Portfolio and Upskilling Plan Building, Based on Personal
Computer Security Scanning Results" by Anton Aliaksandrau.

Package layout (each file maps to one responsibility):

    config.py            immutable configuration constants
    system.py            SystemContext: OS facts + safe command/token helpers
    findings.py          FindingsCollector: anomalies, scoring, competency gaps
    collectors/          one feature-extractor per behavioural domain
        os_posture.py        OS & Device Posture
        browser.py           Browser Security
        files.py             File Organization
        passwords.py         Password Management
    rules.py             rule-based inference (raw features -> findings)
    report.py            assembles the final JSON report
    scanner.py           PrivaCoachScanner orchestrator (the pipeline)
    cli.py               argparse entry point

Design principles (mapped to thesis objectives):
  * Local-only, privacy-by-design : nothing leaves the device; only AGGREGATE
    counts are written. Raw usernames / origins / file names are read
    transiently in memory and never persisted. Password *value* bytes are
    never read or decrypted. (Objective 3 + ethics chapter)
  * Rule-based & explainable        : every finding carries an id, domain,
    severity, plain-language finding, remediation, and a deterministic
    score_impact derived solely from severity. (Objectives 2 & 4)
  * Four behavioural domains         : OS & Device Posture, Browser Security,
    File Organization, Password Management. (Objective 1 + thesis title)
  * Zero external dependencies       : standard library only.
"""

from habbitsentry.scanner import PrivaCoachScanner

__all__ = ["PrivaCoachScanner"]
__version__ = "2.0.0"
