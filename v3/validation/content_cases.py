"""
Checks for the optional content check: detectors, file formats, counts and privacy.

    python validation/content_cases.py

Run by run_validation.py as well. All secrets and numbers below are invented or are
published test values.
"""

import csv
import json
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from habbitsentry import config, contents  # noqa: E402
from habbitsentry.core import CONTENT_RULES, Scanner, build_export  # noqa: E402
from habbitsentry.detectors import CREDENTIAL, DETECTORS, PARAMS, PERSONAL, d3_cooccurrence  # noqa: E402

EXP1 = ROOT.parent / "thesis" / "exp1"
CRED, PERS = {CREDENTIAL}, {PERSONAL}
SECRET = "Gk7#pQz2!mWx"
CARD = "4111 1111 1111 1111"

# (text, kinds that the detector of the app should find)
TEXT_CASES = [
    ("Gmail: " + SECRET, CRED),
    ("- пароль от почты: " + SECRET, CRED),
    ("slaptažodis\t" + SECRET, CRED),
    ("DB_PASSWORD=" + SECRET, CRED),
    ("git.example.com\nanna_k\n" + SECRET, CRED),
    ("postgres://app:q8ZrT2vLm4@db.example.com/main", CRED),
    ("name,url,username,password\nForum,https://forum.example.com/,anna_k," + SECRET, CRED),    # browser export
    ("Card " + CARD, PERS),
    ("IBAN GB82 WEST 1234 5698 7654 32", PERS),
    ("asmens kodas 33309240064", PERS),
    ("name,code\nJonas,33309240064", PERS),
    ("СНИЛС 112-233-445 95", PERS),
    ("Gmail: %s\n%s" % (SECRET, CARD), CRED | PERS),
    # ordinary text that looks similar
    ("", set()),
    ("Website: https://www.example.com/Licenses/LICENSE-2.0", set()),
    ("postgres://user:password@localhost/main", set()),
    ("**Before:** the text\nsome-word and name: value", set()),
    ("File: Desktop/Downloads\nconfig_file: v3/habbitsentry/core.py", set()),
    ("Created: 2026-12-04T19:36:04+00:00", set()),
    ("count: safe_browsing_disabled_profiles_count", set()),
    ("requires: some-package@^1.3.3", set()),
    ("id: 123e4567-e89b-12d3-a456-426614174000", set()),
    ("not set (00000000-0000-0000-0000-000000000000)", set()),
    ("Order 4111 1111 1111 1112", set()),
    ("Time 1700000000000", set()),
    ("A strong password has at least 12 characters. Never share your password.", set()),
]


def _zip(path, parts):
    with zipfile.ZipFile(path, "w") as z:
        for name, text in parts.items():
            z.writestr(name, text)


def _docx(path, paragraphs):
    body = "".join('<w:p w:rsidR="00A1"><w:r><w:t>%s</w:t></w:r></w:p>' % p for p in paragraphs)
    _zip(path, {"word/document.xml": '<w:document xmlns:w="urn:w"><w:body>%s</w:body></w:document>' % body})


def _xlsx(path, rows):
    cells = [c for row in rows for c in row]
    shared = "".join("<si><t>%s</t></si>" % c for c in cells)
    numbers = iter(range(len(cells)))
    sheet = "".join("<row>%s</row>" % "".join('<c t="s"><v>%d</v></c>' % next(numbers) for _ in row) for row in rows)
    _zip(path, {"xl/sharedStrings.xml": '<sst xmlns="urn:x">%s</sst>' % shared,
                "xl/worksheets/sheet1.xml": '<worksheet xmlns="urn:x"><sheetData>%s</sheetData></worksheet>' % sheet})


def _ods(path, rows):
    table = "".join("<t:table-row>%s</t:table-row>" % "".join(
        "<t:table-cell><x:p>%s</x:p></t:table-cell>" % c for c in row) for row in rows)
    _zip(path, {"content.xml": '<o:d xmlns:o="urn:o" xmlns:t="urn:t" xmlns:x="urn:x"><t:table>%s</t:table></o:d>' % table})


def _check_experiment_detector(errors):
    """D3 in the app must decide as in the published pilot results."""
    if not EXP1.is_dir():
        return "skipped, thesis/exp1 is not here"
    if json.loads((EXP1 / "d3_params.json").read_text(encoding="utf-8"))["params"] != PARAMS:
        errors.append("the D3 parameters differ from thesis/exp1/d3_params.json")
    with open(EXP1 / "outputs" / "pilot" / "D3.csv", newline="", encoding="utf-8") as fh:
        published = {r["id"]: r["prediction"] == "1" for r in csv.DictReader(fh)}
    same = 0
    for ident, expected in published.items():
        path = next(p for p in (EXP1 / "corpus" / "pilot" / "files" / ident).iterdir())
        text = contents.read_text(path)
        if text is None or bool(d3_cooccurrence(text)) != expected:
            errors.append("D3 differs from the pilot results for file %s" % ident)
        else:
            same += 1
    return "%d/%d pilot files as published" % (same, len(published))


def _seed(home):
    desk, down, docs = home / "Desktop", home / "Downloads", home / "Documents"
    for folder in (desk, down, docs, desk / "sub"):
        folder.mkdir(parents=True)
    (desk / "notes.txt").write_text("Gmail: %s\n" % SECRET, encoding="utf-8")
    (desk / "passwords.txt").write_text("Gmail: %s\n" % SECRET, encoding="utf-8")       # found by its name already
    (desk / "windows.txt").write_bytes(("Gmail: %s\r\n" % SECRET).encode("utf-16"))
    (desk / "shopping.txt").write_text("milk\nbread\n", encoding="utf-8")
    (desk / "sub" / "deep.txt").write_text("Gmail: %s\n" % SECRET, encoding="utf-8")    # subfolders are not opened
    (desk / "photo.jpg").write_bytes(b"\xff\xd8\xff")                                   # not a supported format
    _docx(desk / "trip.docx", ["Dear hotel,", "my card is %s" % CARD])
    _ods(down / "family.ods", [["Jonas", "33309240064"]])
    _xlsx(docs / "list.xlsx", [["Service", "Value"], ["Forum", SECRET]])
    _docx(docs / "payment.docx", ["my card is %s" % CARD])                              # Documents: not exposed
    (down / "broken.docx").write_bytes(b"PK\x03\x04 not a real archive")
    (down / "binary.txt").write_bytes(b"\x00\x01\x02" * 100)


EXPECTED = {
    "content_files_checked_count": 8, "content_files_not_checked_count": 2, "content_flagged_files_count": 7,
    "content_credential_files_count": 3, "content_sensitive_files_desktop_count": 1,
    "content_sensitive_files_downloads_count": 1,
}


def _check_scan(errors):
    with tempfile.TemporaryDirectory() as tmp:
        home = Path(tmp)
        _seed(home)
        off = Scanner(home_override=home).scan()
        scanner = Scanner(home_override=home, check_contents=True)
        on = scanner.scan()

    if scanner.diagnostics.get("extract_content_indicators_error"):
        errors.append("the content check failed: %s" % scanner.diagnostics["extract_content_indicators_error"])
    if any(k.startswith("content_") for k in off["features"]) or off["meta"]["content_check"]["done"]:
        errors.append("contents are checked without agreement")
    got = {k: v for k, v in on["features"].items() if k.startswith("content_")}
    if got != EXPECTED:
        errors.append("content counts: expected %s, got %s" % (EXPECTED, got))
    if {k: v for k, v in on["features"].items() if k not in got} != off["features"]:
        errors.append("the content check changes another feature")
    if {f["id"] for f in on["anomalies"]} - {f["id"] for f in off["anomalies"]} != set(CONTENT_RULES):
        errors.append("the content findings are not as expected")
    for key in ("domain_scores", "overall_behavioral_hygiene_score"):
        if on["competency_portfolio"][key] != off["competency_portfolio"][key]:
            errors.append("the content check changes the fixed-weight score (%s)" % key)
    if any(s["priority_score"] <= 0 for s in on["upskilling_plan"]):
        errors.append("a content finding has no weight in the plan")

    saved = json.dumps([on, build_export(on, "P-00000000", {}, True, True)], ensure_ascii=False)
    for private in (SECRET, CARD, "33309240064", "notes.txt", "trip.docx", "family.ods", "list.xlsx", "windows.txt"):
        if private in saved:
            errors.append("%r is written to the report or the data file" % private)
    if len(scanner.content_matches) != EXPECTED["content_flagged_files_count"]:
        errors.append("the list for the results screen is incomplete")


def _check_level(errors):
    """A password inside notes.txt must lower the level as a file named passwords.txt does."""
    def level(name, text, check):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "Desktop").mkdir()
            (Path(tmp) / "Desktop" / name).write_text(text, encoding="utf-8")
            report = Scanner(home_override=tmp, check_contents=check).scan()
            return report["competency_portfolio"]["user_levels"]["domains"]["File Organization"]["fuzzy_score"]

    note = "Gmail: %s\n" % SECRET
    by_name = level("passwords.txt", note, False)
    if level("notes.txt", note, True) != by_name or level("passwords.txt", note, True) != by_name:
        errors.append("a file found by its contents and one found by its name give different levels")
    if level("notes.txt", "milk\n", True) != level("notes.txt", note, False):
        errors.append("a clean content check changes the level")


def run(verbose=True):
    errors = []
    detect = DETECTORS[config.CONTENT_DETECTOR]
    for text, expected in TEXT_CASES:
        got = detect(text)
        if got != expected:
            errors.append("%r: expected %s, got %s" % (text, sorted(expected), sorted(got)))
    if contents.file_format(".env") != ".env" or contents.file_format("scan.pdf") is not None:
        errors.append("file formats are not recognised")
    experiment = _check_experiment_detector(errors)
    _check_scan(errors)
    _check_level(errors)
    if verbose:
        print("Content-check cases: %s (%d texts; D3: %s)"
              % ("all passed" if not errors else "%d FAILED" % len(errors), len(TEXT_CASES), experiment))
        for e in errors:
            print("  WRONG", e)
    return errors


if __name__ == "__main__":
    sys.exit(1 if run() else 0)
