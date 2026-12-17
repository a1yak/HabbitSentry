"""T22: build the learning catalogue (GOAL D3) for later expert labelling.

Every entry below was opened on 2026-12-17 with a web fetch tool (direct curl to these hosts is refused by the
build environment's network policy). Titles are copied from the fetched pages; "length" is the word count from
the page metadata when the page gives one (Microsoft Support), otherwise the fetch tool's estimate, marked "est.".
Reading time = words / 200 per minute, rounded up. Level and fit notes are the agent's proposals, to be checked
by the experts in the empty expert_* columns. No resource was added without opening it.

Run: python3 build_catalogue.py   ->  catalogue.csv, catalogue.xlsx (sheets: catalogue, coverage, excluded)
"""
import csv, math, os
from collections import OrderedDict

HERE = os.path.dirname(os.path.abspath(__file__))
CHECKED = "2026-12-17"

# competency gap -> rule ids (from v3/habbitsentry/core.py RULES)
GAPS = OrderedDict([
    ("Infrastructure Hardening", ["ERR_OS_FW_DISABLED"]),
    ("Data Protection Basics", ["ERR_OS_DISK_UNENCRYPTED"]),
    ("Physical Environment Security", ["WARN_OS_SCREEN_TIMEOUT"]),
    ("Secure Web Browsing", ["ERR_BROWSER_SB_OFF"]),
    ("Attack Surface Minimization", ["WARN_BROWSER_EXT_BLOAT"]),
    ("Credential Management Hygiene", ["ERR_FILE_PLAINTEXT_CRED"]),
    ("Secure Data Storage", ["WARN_FILE_SENSITIVE_DESKTOP", "WARN_FILE_SENSITIVE_DOWNLOADS"]),
    ("Data Lifecycle Management", ["WARN_FILE_ARCHIVES", "WARN_FILE_CLUTTER"]),
    ("Secure Authentication Transport", ["ERR_PASS_INSECURE_TRANSIT"]),
    ("Credential Vaulting & Reuse", ["WARN_PASS_REUSE"]),
    ("Credential Lifecycle", ["WARN_PASS_STALE"]),
    ("Password Management", ["WARN_BROWSER_VAULT_ONLY", "WARN_NO_PASSWORD_MANAGER"]),
])

# id, gap, also_covers, title, provider, url, url_lt, url_ru, platform, format, level, words, length_note, updated, content, fit
E = [
 ("LC01", "Infrastructure Hardening", "", "Firewall and network protection in the Windows Security app", "Microsoft Support",
  "https://support.microsoft.com/windows/windows-ec0844f7-aebd-0583-67fe-601ecf5d774f",
  "https://support.microsoft.com/lt-LT/windows/windows-ec0844f7-aebd-0583-67fe-601ecf5d774f",
  "https://support.microsoft.com/ru-RU/windows/windows-ec0844f7-aebd-0583-67fe-601ecf5d774f",
  "Windows", "Web article (how-to)", "Beginner", 664, "664 words (page metadata)", "2026-02-13",
  "How to switch Microsoft Defender Firewall on or off in the Windows Security app, with network and advanced settings.",
  "Direct fit for ERR_OS_FW_DISABLED on Windows."),
 ("LC02", "Infrastructure Hardening", "", "UFW - Uncomplicated Firewall", "Ubuntu community help wiki",
  "https://help.ubuntu.com/community/UFW", "", "",
  "Linux (Ubuntu)", "Web article (how-to, command line)", "Intermediate", None, "not stated", "2023-09-27",
  "How to enable, disable and configure ufw from the command line; names Gufw as a graphical front end.",
  "Fit for Linux; community wiki, command line."),
 ("LC03", "Data Protection Basics", "Secure Data Storage", "Device Encryption in Windows", "Microsoft Support",
  "https://support.microsoft.com/help/4502379/windows-10-device-encryption",
  "https://support.microsoft.com/lt-LT/Windows/Security/encryption/device-encryption-in-windows",
  "https://support.microsoft.com/ru-RU/Windows/Security/Encryption/device-encryption-in-windows",
  "Windows", "Web article (how-to)", "Beginner", 334, "334 words (page metadata)", "2026-09-28",
  "Device encryption turns on BitLocker for the system and fixed drives; how to enable it and why it may be unavailable.",
  "Direct fit for ERR_OS_DISK_UNENCRYPTED on Windows."),
 ("LC04", "Data Protection Basics", "", "Full disk encryption (FDE) - Ubuntu security documentation", "Canonical (Ubuntu security documentation)",
  "https://documentation.ubuntu.com/security/security-features/storage/encryption-full-disk/", "", "",
  "Linux (Ubuntu)", "Web article (explanation)", "Intermediate", None, "not stated", "2026-07-14",
  "How Ubuntu encrypts disks with LUKS, passphrase and TPM-backed unlocking, hardware needs; no step-by-step install guide.",
  "Partial fit: explains the control, says the installer offers it, but gives no steps for an existing system."),
 ("LC05", "Physical Environment Security", "", "Sign-In Options in Windows", "Microsoft Support",
  "https://support.microsoft.com/en-us/windows/lock-windows-automatically-d0a5f536-74ac-0859-820a-4140dac9fcaf",
  "https://support.microsoft.com/lt-LT/windows/lock-windows-automatically-d0a5f536-74ac-0859-820a-4140dac9fcaf", "",
  "Windows", "Web article (how-to)", "Beginner", 561, "561 words (page metadata)", "2026-11-26",
  "Windows Hello, security keys and extra settings including Dynamic lock (locks the PC when a paired phone leaves).",
  "Partial fit: Dynamic lock only; it does not cover the screen-saver or inactivity timeout that WARN_OS_SCREEN_TIMEOUT checks."),
 ("LC06", "Physical Environment Security", "", "Automatically lock your screen", "The GNOME Project (GNOME Help)",
  "https://help.gnome.org/users/gnome-help/stable/privacy-screen-lock.html", "", "",
  "Linux (GNOME)", "Web article (how-to)", "Beginner", 400, "about 350-400 words (est.)", "not stated",
  "How to turn on Automatic Screen Lock and choose the delay in GNOME Settings; lock-screen notifications.",
  "Direct fit on GNOME desktops."),
 ("LC07", "Physical Environment Security", "", "Lock the screen when the user is idle", "The GNOME Project (System Administration Guide)",
  "https://help.gnome.org/system-admin-guide/desktop-lockscreen.html", "", "",
  "Linux (GNOME)", "Web article (administrator how-to)", "Advanced", 350, "about 350 words (est.)", "not stated",
  "Uses dconf to set a system-wide idle delay and lock delay that users cannot override.",
  "For administrators; candidate for an advanced level only."),
 ("LC08", "Secure Web Browsing", "", "Choose your Safe Browsing protection level in Chrome", "Google Chrome Help",
  "https://support.google.com/chrome/answer/9890866",
  "https://support.google.com/chrome/answer/9890866?hl=lt", "https://support.google.com/chrome/answer/9890866?hl=ru",
  "Chrome (desktop)", "Web article (how-to)", "Beginner", 500, "about 500 words (est.)", "not stated",
  "The three Safe Browsing levels (Enhanced, Standard, No protection) and how to change the setting.",
  "Direct fit for ERR_BROWSER_SB_OFF in Chrome and Chromium-based browsers."),
 ("LC09", "Attack Surface Minimization", "", "Install and manage extensions", "Chrome Web Store Help (Google)",
  "https://support.google.com/chrome_webstore/answer/2664769",
  "https://support.google.com/chrome_webstore/answer/2664769?hl=lt", "https://support.google.com/chrome_webstore/answer/2664769?hl=ru",
  "Chrome (desktop)", "Web article (how-to)", "Beginner", 1100, "about 1,100 words (est.)", "not stated",
  "How to install, manage and remove Chrome extensions.",
  "Fit: shows how to remove extensions; does not discuss which ones are risky."),
 ("LC10", "Attack Surface Minimization", "", "Tips for assessing the safety of an extension", "Mozilla Support",
  "https://support.mozilla.org/kb/tips-assessing-safety-extension", "", "",
  "Firefox (concepts apply to all browsers)", "Web article (guidance)", "Beginner", 550, "about 550 words (est.)", "2026-10-06",
  "Questions to ask before installing an extension: trusted developer, permissions that match the features.",
  "Fit: judging extensions; the /lt/ URL serves the English text, so no LT version."),
 ("LC11", "Credential Management Hygiene", "Credential Vaulting & Reuse; Password Management", "Protect your accounts (Top tips for staying secure online)",
  "National Cyber Security Centre (UK)",
  "https://www.ncsc.gov.uk/collection/top-tips-for-staying-secure-online/protect-your-accounts", "", "",
  "Any", "Web article (guidance)", "Beginner", 900, "about 900 words (est.)", "2026-12-01",
  "Recommends a password manager to generate and store strong, unique passwords and warns against using one password on several services.",
  "Fit for the 'why': motivates moving secrets out of plain files and not reusing passwords."),
 ("LC12", "Password Management", "Credential Management Hygiene", "Password Manager Web App | Bitwarden (Get Started)", "Bitwarden Help Center",
  "https://bitwarden.com/help/article/getting-started/", "", "",
  "Any (web, browser extension)", "Web article (how-to)", "Beginner", None, "not stated", "not stated",
  "First steps in Bitwarden: create a folder and login, generate a strong password, import data, turn on two-step login.",
  "Fit for WARN_NO_PASSWORD_MANAGER / WARN_BROWSER_VAULT_ONLY (vendor documentation; import covers moving browser-saved passwords)."),
 ("LC13", "Password Management", "Credential Management Hygiene", "How to: Use KeePassXC", "Electronic Frontier Foundation (Surveillance Self-Defense)",
  "https://ssd.eff.org/module/how-use-keepassxc", "", "(Russian version listed on the page; URL not checked)",
  "Windows, macOS, Linux", "Web article (step-by-step tool guide)", "Beginner", 1650, "about 1,500-1,800 words (est.)", "2018-04-30 (last reviewed)",
  "Install KeePassXC, create an encrypted database with a master password, store and generate passwords, use the browser extension.",
  "Fit for an offline password manager; the page itself warns that some information is out of date."),
 ("LC14", "Secure Data Storage", "", "Protect your OneDrive files in Personal Vault", "Microsoft Support",
  "https://support.microsoft.com/onedrive/protect-your-onedrive-files-in-personal-vault",
  "https://support.microsoft.com/lt-LT/onedrive/protect-your-onedrive-files-in-personal-vault",
  "https://support.microsoft.com/ru-RU/onedrive/protect-your-onedrive-files-in-personal-vault",
  "Windows / OneDrive", "Web article (how-to)", "Beginner", 2254, "2,254 words (page metadata)", "2026-12-01",
  "How to set up, unlock and lock OneDrive Personal Vault, a two-step-verified folder for sensitive files.",
  "Fit for moving sensitive documents off the Desktop/Downloads into a protected location (cloud option)."),
 ("LC15", "Data Lifecycle Management", "", "Manage drive space with Storage Sense", "Microsoft Support",
  "https://support.microsoft.com/windows/654f6ada-7bfc-45e5-966b-e24aded96ad5", "",
  "https://support.microsoft.com/ru-RU/Windows/experience/storage-filemanagement/manage-drive-space-with-storage-sense",
  "Windows", "Web article (how-to)", "Beginner", 672, "672 words (page metadata)", "2026-11-26",
  "Turn on Storage Sense and choose what it cleans; Downloads clean-up is off unless configured.",
  "Partial fit: automatic clean-up of Downloads; nothing on stale archives or folder organisation."),
 ("LC16", "Secure Authentication Transport", "", "Insecure connection password warning in Firefox", "Mozilla Support",
  "https://support.mozilla.org/kb/insecure-password-warning-firefox",
  "https://support.mozilla.org/lt/kb/insecure-password-warning-firefox (machine translation)",
  "https://support.mozilla.org/ru/kb/insecure-password-warning-firefox",
  "Firefox (concepts apply to all browsers)", "Web article (explanation)", "Beginner", 550, "about 550 words (est.)", "2026-11-07",
  "Why logins without HTTPS are unsafe, what to do (try https://, do not submit, do not reuse the password).",
  "Direct fit for ERR_PASS_INSECURE_TRANSIT."),
 ("LC17", "Secure Authentication Transport", "", "Check if a site's connection is secure", "Google Chrome Help",
  "https://support.google.com/chrome/answer/95617", "", "",
  "Chrome", "Web article (explanation)", "Beginner", 600, "about 600 words (est.)", "not stated",
  "Meaning of the Info, Not secure and Dangerous icons; advises not to enter personal information on Not secure pages.",
  "Partial fit: the fetched default version is the Android one and passwords are not named explicitly."),
 ("LC18", "Credential Vaulting & Reuse", "Credential Lifecycle", "Change compromised passwords in your Google Account", "Google Account Help",
  "https://support.google.com/accounts/answer/9457609",
  "https://support.google.com/accounts/answer/9457609?hl=lt", "https://support.google.com/accounts/answer/9457609?hl=ru",
  "Any (Google Password Manager)", "Web article (how-to)", "Beginner", 900, "about 900 words (est.)", "not stated",
  "Password Checkup finds exposed, weak or reused passwords and helps change them.",
  "Direct fit for WARN_PASS_REUSE; for WARN_PASS_STALE it supports event-driven (not periodic) changes."),
 ("LC19", "Credential Lifecycle", "", "Authenticators (NIST SP 800-63B, Digital Identity Guidelines, 800-63-4)", "NIST",
  "https://pages.nist.gov/800-63-4/sp800-63b/authenticators", "", "",
  "Any", "Standard (normative text)", "Advanced", None, "not stated (long technical section)", "not stated on the page",
  "Password and verifier requirements; states that verifiers 'SHALL NOT require subscribers to change passwords periodically'.",
  "Conflicts with the remediation of WARN_PASS_STALE ('rotate long-unchanged passwords'); experts should decide whether the rule or its advice changes."),
 ("LC20", "Credential Lifecycle", "Credential Vaulting & Reuse", "Dar kartą apie slaptažodžius ir kitas kibernetinio saugumo priemones",
  "Nacionalinis kibernetinio saugumo centras (NKSC, Lithuania)",
  "https://www.nksc.lt/doc/biuleteniai/2023-03-29 Apie slaptazodzius.pdf",
  "(original is Lithuanian)", "",
  "Any", "PDF bulletin (guidance)", "Beginner", None, "4 pages", "2023-03-29",
  "Strong, unique and regularly changed passwords, two-factor authentication, phishing and smishing, account recovery.",
  "The only Lithuanian-language original found; recommends regular changes (differs from NIST, LC19); no password managers."),
 ("LC21", "Password Management", "Infrastructure Hardening; Data Protection Basics; Credential Vaulting & Reuse", "Introduction to cyber security: stay safe online",
  "The Open University (OpenLearn)",
  "https://www.open.edu/openlearn/digital-computing/introduction-cyber-security-stay-safe-online", "", "",
  "Any", "Free online course (quizzes, badge)", "Beginner (OU Level 1: Introductory)", None, "24 hours (stated)", "not stated",
  "Malware, phishing, passwords and password managers, two-factor authentication, firewalls, VPNs, encryption, network security, identity theft, risk.",
  "Broad course: candidate for users with gaps in several domains rather than for a single rule."),
]

EXCLUDED = [
 ("https://www.cisa.gov/secure-our-world/use-strong-passwords", "CISA, Use strong passwords", "fetch failed at the site (client error); not included"),
 ("https://support.mozilla.org/lt/kb/tips-assessing-safety-extension", "Mozilla, extension safety (LT)", "serves the English text; kept only as EN (LC10)"),
 ("https://ncsc.gov.uk/collection/top-tips-for-staying-secure-online/password-managers", "NCSC, password managers", "now shows the collection overview (NCSC guidance v2.0, 2026-12-01); replaced by 'Protect your accounts' (LC11)"),
]

COLS = ["id", "competency_gap", "rule_ids", "also_covers_gaps", "title", "provider", "url", "url_lt", "url_ru",
        "languages_verified", "platform", "format", "level_proposed", "length", "est_reading_minutes", "last_updated",
        "content_summary", "fit_note", "checked_on",
        "expert_relevance_1to5", "expert_level", "expert_accuracy_ok", "expert_keep_yes_no", "expert_comment"]


def rows():
    out = []
    for (i, gap, also, title, prov, url, lt, ru, plat, fmt, lvl, words, length, upd, content, fit) in E:
        langs = ["EN"] if not title.startswith("Dar kart") else ["LT"]
        if lt.startswith("http"):
            langs.append("LT")
        if ru.startswith("http"):
            langs.append("RU")
        if "24 hours" in length:
            minutes = 24 * 60
        elif words:
            minutes = math.ceil(words / 200)
        else:
            minutes = ""
        out.append(OrderedDict(zip(COLS, [i, gap, "; ".join(GAPS[gap]), also, title, prov, url, lt, ru, "/".join(langs),
                                          plat, fmt, lvl, length, minutes, upd, content, fit, CHECKED, "", "", "", "", ""])))
    return out


def coverage(rs):
    cov = []
    for gap, rules in GAPS.items():
        prim = [r for r in rs if r["competency_gap"] == gap]
        sec = [r for r in rs if gap in r["also_covers_gaps"]]
        langs = sorted({l for r in prim + sec for l in r["languages_verified"].split("/")})
        cov.append(OrderedDict([("competency_gap", gap), ("rule_ids", "; ".join(rules)), ("primary_entries", len(prim)),
                                ("secondary_entries", len(sec)), ("languages", "/".join(langs)),
                                ("entry_ids", ", ".join(r["id"] for r in prim + sec))]))
    return cov


def main():
    rs = rows()
    assert len({r["id"] for r in rs}) == len(rs)
    assert all(r["competency_gap"] in GAPS for r in rs)
    with open(os.path.join(HERE, "catalogue.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows(rs)
    cov = coverage(rs)
    assert all(c["primary_entries"] + c["secondary_entries"] > 0 for c in cov), "a gap has no resource"
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill, Alignment
    except ImportError:
        print("openpyxl not installed: catalogue.xlsx not written")
        return
    wb = Workbook()
    sheets = [("catalogue", COLS, rs), ("coverage", list(cov[0].keys()), cov),
              ("excluded", ["url", "resource", "reason"], [dict(zip(["url", "resource", "reason"], e)) for e in EXCLUDED])]
    for n, (name, cols, data) in enumerate(sheets):
        ws = wb.active if n == 0 else wb.create_sheet()
        ws.title = name
        ws.append(cols)
        for c in ws[1]:
            c.font = Font(bold=True)
            c.fill = PatternFill("solid", fgColor="E8EEFB")
        for d in data:
            ws.append([d[c] for c in cols])
        for col in ws.columns:
            width = min(60, max(10, max(len(str(c.value or "")) for c in col) + 2))
            ws.column_dimensions[col[0].column_letter].width = width
            for c in col[1:]:
                c.alignment = Alignment(wrap_text=True, vertical="top")
        if name == "catalogue":
            for c in ws[1]:
                if c.value.startswith("expert_"):
                    c.fill = PatternFill("solid", fgColor="FFF2CC")
        ws.freeze_panes = "B2"
    wb.save(os.path.join(HERE, "catalogue.xlsx"))
    print("%d entries; coverage:" % len(rs))
    for c in cov:
        print("  %-32s primary %d, secondary %d, %s" % (c["competency_gap"], c["primary_entries"], c["secondary_entries"], c["languages"]))


if __name__ == "__main__":
    main()
