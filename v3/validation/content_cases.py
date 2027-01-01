"""
Checks for the optional content check: detectors, file formats, counts and privacy.

    python validation/content_cases.py

Run by run_validation.py as well. All secrets and numbers below are invented or are
published test values.
"""

import csv
import hashlib
import http.server
import json
import os
import sys
import tempfile
import threading
import zipfile
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from habbitsentry import config, contents, gliner_detector  # noqa: E402
from habbitsentry.core import CONTENT_RULES, Scanner, build_export  # noqa: E402
from habbitsentry.detectors import CREDENTIAL, DETECTORS, PARAMS, PERSONAL, d3_cooccurrence  # noqa: E402

EXP1 = ROOT.parent / "thesis" / "exp1"
CRED, PERS = {CREDENTIAL}, {PERSONAL}
SECRET = "Gk7#pQz2!mWx"
QUICK = config.CONTENT_DETECTOR
CARD = "4111 1111 1111 1111"

# (text, kinds that the rules "d3-filtered-v1" should find)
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


# The same for the trained model. These show that it is connected; how good it is was
# measured in Experiment 1.
MODEL_CASES = [
    ("Gmail: " + SECRET, CRED),
    ("git.example.com\nanna_k\n" + SECRET, CRED),
    ("server.example.com\njonas\nkq4x9&tz!m2vwp7d", CRED),      # no capital: missed by the earlier D5b
    ("DB_PASSWORD=" + SECRET, CRED),
    ("my card is " + CARD, PERS),
    ("IBAN GB82 WEST 1234 5698 7654 32", PERS),
    ("asmens kodas 33309240064", PERS),
    ("", set()),
    ("milk\nbread", set()),
    ("Website: https://www.example.com/Licenses/LICENSE-2.0", set()),
    ("Created: 2026-12-04T19:36:04+00:00", set()),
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


def _check_model_copy(errors):
    """The app's copy of the trained detector must be the one of Experiment 1."""
    package = ROOT / "habbitsentry"
    if not (EXP1 / "trained_detector.py").is_file():
        return
    if json.loads((EXP1 / "d5c_model.json").read_text(encoding="utf-8")) != \
            json.loads((package / "d5c_model.json").read_text(encoding="utf-8")):
        errors.append("d5c_model.json differs from thesis/exp1")
    code = [p.read_text(encoding="utf-8").split("HERE = ")[1].split("\n", 2)[2]
            for p in (EXP1 / "trained_detector.py", package / "trained_detector.py")]
    if code[0] != code[1]:
        errors.append("trained_detector.py differs from thesis/exp1")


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
    "content_confirmed_files_count": None, "content_rejected_files_count": None,
    "content_credential_files_count": 3, "content_sensitive_files_desktop_count": 1,
    "content_sensitive_files_downloads_count": 1,
}


def _check_scan(errors):
    with tempfile.TemporaryDirectory() as tmp:
        home = Path(tmp)
        _seed(home)
        off = Scanner(home_override=home).scan()
        scanner = Scanner(home_override=home, check_contents=QUICK)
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
        errors.append("the list for the review screen is incomplete")
    _check_review(errors, scanner, off)


def _check_review(errors, scanner, off):
    """Only confirmed files may change the level and the findings."""
    def result(answer, names=None):
        answers = {m: answer if names is None or m.name in names else None for m in scanner.content_matches}
        report = scanner.report(answers)
        levels = report["competency_portfolio"]["user_levels"]
        return report, levels, {f["id"] for f in report["anomalies"]}

    off_levels, off_ids = off["competency_portfolio"]["user_levels"], {f["id"] for f in off["anomalies"]}
    for answer in (False, None):
        report, levels, ids = result(answer)
        if levels != off_levels or ids != off_ids:
            errors.append("files answered with %s change the level or the findings" % answer)
        rejected = len(scanner.content_matches) if answer is False else 0
        if (report["features"]["content_confirmed_files_count"],
                report["features"]["content_rejected_files_count"]) != (0, rejected):
            errors.append("the answers are not counted correctly")
    report, _, ids = result(True, {"notes.txt"})
    if ids - off_ids != {"ERR_FILE_CONTENT_CRED"} or report["features"]["content_confirmed_files_count"] != 1:
        errors.append("one confirmed file does not give one finding")
    if not report["meta"]["content_check"]["reviewed_by_user"]:
        errors.append("the report does not say that the user reviewed the files")
    saved = json.dumps([report, build_export(report, "P-00000000", {}, True, True)], ensure_ascii=False)
    if "notes.txt" in saved or str(scanner.home) in saved:
        errors.append("a file name or path is written after the review")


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
    if level("notes.txt", note, QUICK) != by_name or level("passwords.txt", note, QUICK) != by_name:
        errors.append("a file found by its contents and one found by its name give different levels")
    if level("notes.txt", "milk\n", QUICK) != level("notes.txt", note, False):
        errors.append("a clean content check changes the level")


# The two examples of the thesis supervisor first: a login without any keyword, and a text about passwords.
THOROUGH_CASES = [
    ("karambola.serveriai.lt\nsimona_web\nkskgs98d7&^%asfdlsdkjf\n", {CREDENTIAL}),
    ("How to log in to mano.vilniustech.lt\n\nOpen the page and enter your university user name and password. Do not use "
     "weak passwords: a password should have at least 12 characters. Never share your password.\n", set()),
    ("Kaip prisijungti prie mano.vilniustech.lt\n\nĮveskite naudotojo vardą ir slaptažodį. Nenaudokite silpnų "
     "slaptažodžių ir niekam nesakykite savo slaptažodžio.\n", set()),
    ("Banko prisijungimas\nvartotojas: jonas.k\nslaptažodis: Ruduo-2026-Kaunas\n", {CREDENTIAL}),
    ("Доступ к почте\nлогин: ivan.p\nпароль: Zima2026!kot\n", {CREDENTIAL}),
    ("The new password is garden, please change it after the first login.\n", {CREDENTIAL}),
    ("Shopping: milk, bread, 2 kg of apples\n", set()),
    ("Gmail: %s\n" % SECRET, {CREDENTIAL}),                      # found by D5c only
]
# (text, passage, label, whether the passage counts as a value)
VALUE_CASES = [
    ("password: garden", "garden", "password", True), ("your password is garden", "garden", "password", True),
    ("a garden password", "garden", "password", False), ("Change your password", "password", "password", False),
    ("login: password", "password", "password", False), ("Naujas slaptažodis", "slaptažodis", "password", False),
    ("x qW7rTz x", "qW7rTz", "password", True), ("at least 12 characters", "12", "password", False),
    ("use 1Password", "1Password", "password", False), ("key: sk_4f9Qz71LmX20", "sk_4f9Qz71LmX20", "API key", True),
    ("install v8-compile-cache-lib", "v8-compile-cache-lib", "API key", False), ("see [eslint]", "[eslint]", "API key", False),
    ("passport number", "passport number", "passport number", False),
    ("code 39001010077", "39001010077", "personal identification number", True),
]


def _check_thorough(errors):
    for text, passage, label, expected in VALUE_CASES:
        if gliner_detector._is_value(text, text.index(passage), passage, label) != expected:
            errors.append("thorough check, %r in %r: expected %s" % (passage, text, expected))
    if not (gliner_detector.available() and gliner_detector.downloaded()):
        return "model not on this computer"
    for text, expected in THOROUGH_CASES:
        got = DETECTORS[config.THOROUGH_DETECTOR](text)
        if got != expected:
            errors.append("thorough check, %r: expected %s, got %s" % (text, sorted(expected), sorted(got)))
    gliner_detector.unload()
    return "%d texts" % len(THOROUGH_CASES)


def _check_download(errors):
    """A damaged file is refused, an interrupted download continues, and both end with the right files."""
    good = b"model" * 1000
    asked = []

    class Site(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            asked.append(self.headers.get("Range"))
            data = b"x" * len(good) if self.path == "/damaged/m.bin" else good
            start = int(asked[-1][6:-1]) if asked[-1] else 0
            self.send_response(206 if start else 200)
            self.end_headers()
            self.wfile.write(data[start:])

        def log_message(self, *args):
            pass

    server = http.server.HTTPServer(("127.0.0.1", 0), Site)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = "http://127.0.0.1:%d/" % server.server_port
    g = gliner_detector
    with tempfile.TemporaryDirectory() as tmp, \
            mock.patch.object(g, "FILES", {"m.bin": (len(good), hashlib.sha256(good).hexdigest())}), \
            mock.patch.object(g, "model_dir", lambda: Path(tmp) / "model"), \
            mock.patch.dict(os.environ, {"no_proxy": "127.0.0.1"}):
        try:
            g.download(source=url + "damaged/")
            errors.append("a damaged model file is accepted")
        except OSError:
            pass
        if g.downloaded():
            errors.append("a damaged model file is kept")
        (Path(tmp) / "model" / "m.bin.part").write_bytes(good[:700])
        g.download(source=url)
        if asked[-1] != "bytes=700-" or not g.downloaded() or (Path(tmp) / "model" / "m.bin").read_bytes() != good:
            errors.append("an interrupted download does not continue")
        if not g.delete() or g.downloaded():
            errors.append("the model is not deleted")
    server.shutdown()
    server.server_close()


def run(verbose=True):
    errors = []
    for detector, cases in (("d3-filtered-v1", TEXT_CASES), ("d5c-trained-v1", MODEL_CASES)):
        for text, expected in cases:
            got = DETECTORS[detector](text)
            if got != expected:
                errors.append("%s, %r: expected %s, got %s" % (detector, text, sorted(expected), sorted(got)))
    if {config.CONTENT_DETECTOR, config.THOROUGH_DETECTOR} - set(DETECTORS):
        errors.append("config.py names an unknown detector")
    _check_model_copy(errors)
    if contents.file_format(".env") != ".env" or contents.file_format("scan.pdf") is not None:
        errors.append("file formats are not recognised")
    experiment = _check_experiment_detector(errors)
    _check_scan(errors)
    _check_level(errors)
    _check_download(errors)
    thorough = _check_thorough(errors)
    if verbose:
        print("Content-check cases: %s (%d texts; D3: %s; thorough check: %s)"
              % ("all passed" if not errors else "%d FAILED" % len(errors), len(TEXT_CASES) + len(MODEL_CASES), experiment, thorough))
        for e in errors:
            print("  WRONG", e)
    return errors


if __name__ == "__main__":
    sys.exit(1 if run() else 0)
