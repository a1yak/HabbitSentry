"""T22: build the learning catalogue (GOAL D3) for later expert labelling.

Entries LC01-LC21 were opened on 2026-12-17 and LC22-LC47 on 2027-01-01 with a web fetch tool (direct curl to these hosts is refused by the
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
CHECKED_2 = "2027-01-01"  # entries LC22 and later
LEVELS = ["Beginner", "Intermediate", "Advanced"]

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
  "https://ssd.eff.org/module/how-use-keepassxc", "", "https://ssd.eff.org/ru/module/%D1%80%D1%83%D0%BA%D0%BE%D0%B2%D0%BE%D0%B4%D1%81%D1%82%D0%B2%D0%BE-%D0%BF%D0%BE-keepassxc",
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
  "https://support.mozilla.org/lt/kb/insecure-password-warning-firefox",
  "https://support.mozilla.org/ru/kb/insecure-password-warning-firefox",
  "Firefox (concepts apply to all browsers)", "Web article (explanation)", "Beginner", 550, "about 550 words (est.)", "2026-11-07",
  "Why logins without HTTPS are unsafe, what to do (try https://, do not submit, do not reuse the password).",
  "Direct fit for ERR_PASS_INSECURE_TRANSIT. The LT version is a machine translation."),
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
  "https://www.nksc.lt/doc/biuleteniai/2023-03-29%20Apie%20slaptazodzius.pdf",
  "", "",
  "Any", "PDF bulletin (guidance)", "Beginner", None, "4 pages", "2023-03-29",
  "Strong, unique and regularly changed passwords, two-factor authentication, phishing and smishing, account recovery.",
  "The only Lithuanian-language original found; recommends regular changes (differs from NIST, LC19); no password managers."),
 ("LC21", "Password Management", "Infrastructure Hardening; Data Protection Basics; Credential Vaulting & Reuse", "Introduction to cyber security: stay safe online",
  "The Open University (OpenLearn)",
  "https://www.open.edu/openlearn/digital-computing/introduction-cyber-security-stay-safe-online", "", "",
  "Any", "Free online course (quizzes, badge)", "Beginner (OU Level 1: Introductory)", None, "24 hours (stated)", "not stated",
  "Malware, phishing, passwords and password managers, two-factor authentication, firewalls, VPNs, encryption, network security, identity theft, risk.",
  "Broad course: candidate for users with gaps in several domains rather than for a single rule."),
 # --- added 2027-01-01: every gap has a Beginner, an Intermediate and an Advanced resource ---
 ("LC22", "Infrastructure Hardening", "", "Windows Firewall rules", "Microsoft Learn",
  "https://learn.microsoft.com/windows/security/operating-system-security/network-security/windows-firewall/rules", "",
  "https://learn.microsoft.com/ru-ru/windows/security/operating-system-security/network-security/windows-firewall/rules",
  "Windows", "Web article (explanation and recommendations)", "Advanced", 1824, "1,824 words (page metadata)", "2025-06-06",
  "Which firewall rule wins when rules conflict, how application rules are created, and how to design inbound and outbound rules.",
  "Fit after the firewall is on: shows how to keep its rules narrow. Written for administrators."),
 ("LC23", "Data Protection Basics", "Physical Environment Security", "BitLocker countermeasures", "Microsoft Learn",
  "https://learn.microsoft.com/en-us/windows/security/operating-system-security/data-protection/bitlocker/countermeasures", "",
  "https://learn.microsoft.com/ru-ru/windows/security/operating-system-security/data-protection/bitlocker/countermeasures",
  "Windows", "Web article (explanation)", "Advanced", 1793, "1,793 words (page metadata)", "2025-07-29",
  "How TPM, Secure Boot and a start-up PIN protect BitLocker keys, and which attacks with physical access each of them stops.",
  "Fit for choosing a stronger BitLocker set-up; not a step-by-step guide."),
 ("LC24", "Physical Environment Security", "", "Windows - How to Enable Screen Lock and Set a Password", "University of Hawaii (ITS Knowledge Base)",
  "https://service.its.hawaii.edu/TDClient/277/Portal/KB/ArticleDet?ID=20206", "", "",
  "Windows", "Web article (how-to)", "Beginner", 450, "about 400-450 words (est.)", "2026-06-21",
  "Set the screen saver wait time, turn on 'On resume, display logon screen' and set an account password.",
  "Direct fit for WARN_OS_SCREEN_TIMEOUT on Windows; it recommends 10 minutes or less, while the rule asks for 5 minutes."),
 ("LC25", "Physical Environment Security", "", "Interactive logon: Machine inactivity limit", "Microsoft Learn (archived documentation)",
  "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/interactive-logon-machine-inactivity-limit", "", "",
  "Windows", "Web article (policy reference)", "Intermediate", 602, "602 words (page metadata)", "2018-09-18",
  "A security policy that locks the session after a set number of seconds without input; values, default and where to set it.",
  "Fit for enforcing the timeout that WARN_OS_SCREEN_TIMEOUT checks. Archived Windows 10 page; the RU address serves English text."),
 ("LC26", "Secure Web Browsing", "", "How does built-in Phishing and Malware Protection work?", "Mozilla Support",
  "https://support.mozilla.org/en-US/kb/how-does-phishing-and-malware-protection-work",
  "https://support.mozilla.org/lt/kb/how-does-phishing-and-malware-protection-work",
  "https://support.mozilla.org/ru/kb/how-does-phishing-and-malware-protection-work",
  "Firefox", "Web article (explanation and how-to)", "Intermediate", 1000, "about 1,000 words (est.)", "2026-09-04",
  "What phishing and malware sites are, how Firefox checks sites and downloads against lists, what data is sent, how to turn the protection on.",
  "Direct fit for ERR_BROWSER_SB_OFF in Firefox. The LT version is a machine translation."),
 ("LC27", "Secure Web Browsing", "Attack Surface Minimization", "Chrome Enterprise Security Configuration Guide", "Google (Chrome Enterprise)",
  "https://services.google.com/fh/files/misc/chromeenterprisesecurityconfigguidedec2024.pdf", "", "",
  "Chrome (Windows)", "PDF guide (administrator)", "Advanced", None, "about 30 pages (table of contents)", "2024-12",
  "Chrome security policies with their effect on users: Safe Browsing level, downloads, extension control, privacy.",
  "Fit for administrators who enforce Safe Browsing by policy; based on Chrome 130."),
 ("LC28", "Attack Surface Minimization", "", "Permissions requested by apps and extensions", "Chrome Web Store Help (Google)",
  "https://support.google.com/chrome_webstore/answer/186213",
  "https://support.google.com/chrome_webstore/answer/186213?hl=lt", "https://support.google.com/chrome_webstore/answer/186213?hl=ru",
  "Chrome (desktop)", "Web article (explanation)", "Intermediate", 330, "about 330 words (est.)", "not stated",
  "What the permission warnings mean, grouped into high, medium and low alert.",
  "Fit for deciding which installed extensions to remove by what they can access."),
 ("LC29", "Attack Surface Minimization", "", "Understand the risks of permissions for Chrome extensions", "Google (Chrome Enterprise and Education Help)",
  "https://support.google.com/chrome/a/answer/9897812", "", "",
  "Chrome", "PDF white paper linked from a help page", "Advanced", None, "about 9 pages (PDF)", "2019-07-25 (PDF)",
  "How extensions declare permissions, common permissions ranked by risk, and managing extensions by permission.",
  "Fit for administrators and developers; the PDF is from 2019 (Chrome 75), so some permissions have changed since."),
 ("LC30", "Credential Management Hygiene", "Password Management", "Export Vault Data", "Bitwarden Help Center",
  "https://bitwarden.com/help/export-your-data/", "", "",
  "Any", "Web article (how-to)", "Intermediate", 1100, "about 1,100 words (est.)", "not stated",
  "Export formats of a password vault, encrypted exports, and the advice to delete an unencrypted export right after use.",
  "Partial fit: covers exported password lists, one common kind of plaintext credential file, not every file the rule reports."),
 ("LC31", "Credential Management Hygiene", "Credential Lifecycle", "Secrets Management Cheat Sheet", "OWASP Cheat Sheet Series",
  "https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html", "", "",
  "Any", "Web article (technical guidance)", "Advanced", 3500, "about 3,500 words (est.)", "not stated",
  "Storing API keys, database passwords and SSH keys centrally, restricting access, rotating and revoking them, finding leaked ones.",
  "Fit for developers whose plaintext files hold keys or configuration passwords."),
 ("LC32", "Secure Data Storage", "", "Adding Vaults", "Cryptomator Documentation",
  "https://docs.cryptomator.org/desktop/adding-vaults/", "", "",
  "Windows, macOS, Linux", "Web article (how-to)", "Beginner", 800, "about 800 words (est.)", "not stated",
  "Create an encrypted vault folder step by step: name, location, password, recovery key.",
  "Direct fit for moving sensitive files from Desktop or Downloads into an encrypted folder, also on Linux."),
 ("LC33", "Secure Data Storage", "Data Protection Basics", "VeraCrypt Beginner's Tutorial: How to Create and Use a VeraCrypt Container", "VeraCrypt Documentation",
  "https://veracrypt.io/en/Beginner%27s%20Tutorial.html", "", "",
  "Windows", "Web article (step-by-step tool guide)", "Intermediate", 2000, "about 2,000 words (est.)", "not stated",
  "Create, mount, use and dismount an encrypted container in 19 illustrated steps; warns that the original files must be wiped after copying.",
  "Fit for an offline encrypted location; more steps and choices than LC14 or LC32."),
 ("LC34", "Secure Data Storage", "", "Security Requirements and Precautions", "VeraCrypt Documentation",
  "https://veracrypt.io/en/Security%20Requirements%20and%20Precautions.html", "", "",
  "Windows, macOS, Linux", "Web reference (index of technical topics)", "Advanced", None, "short index page with about 16 linked topics", "not stated",
  "Ways encrypted data can still leak: paging and hibernation files, memory, wear-levelling on SSDs, journaling, volume clones.",
  "Fit for users who already keep files in an encrypted container; the detail is on the linked pages."),
 ("LC35", "Data Lifecycle Management", "", "Structuring folders and directories", "UK Data Service",
  "https://ukdataservice.ac.uk/learning-hub/data-producer-support/managing-data-during-the-project/file-and-workflow-management/structuringfoldersanddirectories/", "", "",
  "Any", "Web article (guidance)", "Beginner", 400, "about 400 words (est.)", "not stated",
  "Separate folders by purpose, name files with dates and versions, keep a short README for each project folder.",
  "Direct fit for WARN_FILE_CLUTTER; written for research projects, the folder and naming advice applies to any files."),
 ("LC36", "Data Lifecycle Management", "", "Purge trash & temporary files", "The GNOME Project (GNOME Help)",
  "https://help.gnome.org/users/gnome-help/stable/privacy-purge.html.en", "",
  "https://help.gnome.org/users/gnome-help/stable/privacy-purge.html.ru",
  "Linux (GNOME)", "Web article (how-to)", "Beginner", 300, "about 300 words (est.)", "not stated",
  "Delete trash and temporary files automatically after a chosen period, or empty them at once.",
  "Partial fit: automatic clean-up on Linux; it does not touch archives or the Downloads folder."),
 ("LC37", "Data Lifecycle Management", "Secure Data Storage", "Using 7-Zip for Windows", "The University of Edinburgh (Information Security)",
  "https://infosec.ed.ac.uk/how-to-protect/encrypting/encrypted-containers/7zip", "", "",
  "Windows", "Web article (how-to)", "Intermediate", 250, "about 250 words (est.)", "2022-10-27 (published)",
  "Create an archive encrypted with AES-256 and share its password through another channel.",
  "Direct fit for the 'encrypt' part of WARN_FILE_ARCHIVES."),
 ("LC38", "Data Lifecycle Management", "", "How to: Delete Your Computer's Data Securely", "Electronic Frontier Foundation (Surveillance Self-Defense)",
  "https://ssd.eff.org/module/how-delete-your-data-securely-windows", "",
  "https://ssd.eff.org/ru/module/%D1%80%D1%83%D0%BA%D0%BE%D0%B2%D0%BE%D0%B4%D1%81%D1%82%D0%B2%D0%BE-%D0%BF%D0%BE-%D0%BD%D0%B0%D0%B4%D1%91%D0%B6%D0%BD%D0%BE%D0%BC%D1%83-%D1%83%D0%B4%D0%B0%D0%BB%D0%B5%D0%BD%D0%B8%D1%8E-%D0%B4%D0%B0%D0%BD%D0%BD%D1%8B%D1%85-%D0%B2-windows",
  "Windows, Linux", "Web article (step-by-step tool guide)", "Intermediate", 2000, "about 2,000 words (est.)", "2025-05-08 (last reviewed)",
  "Delete files and free space with BleachBit, and why overwriting is unreliable on SSDs and USB drives.",
  "Direct fit for the 'remove' part of WARN_FILE_ARCHIVES, on Windows and Linux."),
 ("LC39", "Data Lifecycle Management", "", "Guidelines for Media Sanitization (NIST SP 800-88 Rev. 2)", "NIST",
  "https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-88r2.pdf", "", "",
  "Any", "Standard (guideline, PDF)", "Advanced", None, "more than 30 pages (PDF)", "2025-09",
  "Clear, purge, destroy and cryptographic erase: which method fits which storage medium and sensitivity of data.",
  "Fit for disposing of disks and devices that held archives; written for organisations."),
 ("LC40", "Secure Authentication Transport", "Secure Web Browsing", "HTTPS-Only Mode in Firefox", "Mozilla Support",
  "https://support.mozilla.org/kb/https-only-prefs",
  "https://support.mozilla.org/lt/kb/https-only-prefs",
  "https://support.mozilla.org/ru/kb/https-only-prefs",
  "Firefox", "Web article (how-to)", "Intermediate", 900, "about 900 words (est.)", "2026-10-07",
  "Make the browser use HTTPS for every site, what to do when a site has no HTTPS, and how to add exceptions.",
  "Direct fit: prevents the unencrypted logins that ERR_PASS_INSECURE_TRANSIT reports. The LT version is a machine translation."),
 ("LC41", "Secure Authentication Transport", "", "Transport Layer Security Cheat Sheet", "OWASP Cheat Sheet Series",
  "https://cheatsheetseries.owasp.org/cheatsheets/Transport_Layer_Security_Cheat_Sheet.html", "", "",
  "Any", "Web article (technical guidance)", "Advanced", 3500, "about 3,500 words (est.)", "not stated",
  "Setting up TLS for a web application: protocol versions, certificates, HTTPS on all pages, HSTS, secure cookies.",
  "Fit for users who run the non-HTTPS site themselves (router page, home server, own website)."),
 ("LC42", "Credential Vaulting & Reuse", "Credential Lifecycle", "Pwned Passwords", "Have I Been Pwned",
  "https://haveibeenpwned.com/Passwords", "", "",
  "Any", "Interactive web tool with explanation", "Intermediate", 800, "about 700-800 words (est.)", "not stated",
  "Check whether a password appeared in known breaches; explains password reuse, credential stuffing and why the password is not sent.",
  "Direct fit for WARN_PASS_REUSE: shows which reused password to change first."),
 ("LC43", "Credential Vaulting & Reuse", "", "Credential Stuffing Prevention Cheat Sheet", "OWASP Cheat Sheet Series",
  "https://cheatsheetseries.owasp.org/cheatsheets/Credential_Stuffing_Prevention_Cheat_Sheet.html", "", "",
  "Any", "Web article (technical guidance)", "Advanced", 2000, "about 2,000 words (est.)", "not stated",
  "How attackers try leaked passwords on other sites and the defences against it, with multi-factor authentication as the strongest.",
  "Fit for the attack behind WARN_PASS_REUSE, from the side of the people who build login systems."),
 ("LC44", "Credential Lifecycle", "", "The problems with forcing regular password expiry", "National Cyber Security Centre (UK)",
  "https://www.ncsc.gov.uk/blog-post/problems-forcing-regular-password-expiry", "", "",
  "Any", "Web article (blog post)", "Intermediate", 550, "about 550 words (est.)", "2016-10-05",
  "Why forced regular changes lead to weaker, reused or written-down passwords, and what to do instead.",
  "Fit for deciding when a change is useful; supports NIST (LC19), differs from NKSC (LC20) and from the advice of WARN_PASS_STALE."),
 ("LC45", "Password Management", "Credential Vaulting & Reuse", "Animated Overview: Using Password Managers to Stay Safe Online", "Electronic Frontier Foundation (Surveillance Self-Defense)",
  "https://ssd.eff.org/en/module/animated-overview-using-password-managers-stay-safe-online", "",
  "https://ssd.eff.org/ru/module/%D0%B0%D0%BD%D0%B8%D0%BC%D0%B8%D1%80%D0%BE%D0%B2%D0%B0%D0%BD%D0%BD%D1%8B%D0%B9-%D0%BE%D0%B1%D0%B7%D0%BE%D1%80-%D0%BC%D0%B5%D0%BD%D0%B5%D0%B4%D0%B6%D0%B5%D1%80%D1%8B-%D0%BF%D0%B0%D1%80%D0%BE%D0%BB%D0%B5%D0%B9-%D0%BF%D0%BE%D0%B2%D1%8B%D1%88%D0%B0%D1%8E%D1%82-%D0%B1%D0%B5%D0%B7%D0%BE%D0%BF%D0%B0%D1%81%D0%BD%D0%BE%D1%81%D1%82%D1%8C-%D0%B2-%D1%81%D0%B5%D1%82%D0%B8",
  "Any", "Video with short text", "Beginner", None, "2 min 17 s video (stated)", "2019-11-10 (last reviewed)",
  "Why one password for several sites is risky and how a password manager creates, stores and fills in unique ones.",
  "Direct fit for WARN_NO_PASSWORD_MANAGER. The RU page text is Russian; the language of its video was not confirmed."),
 ("LC46", "Password Management", "", "How to Pick Your Password Manager", "Electronic Frontier Foundation",
  "https://www.eff.org/deeplinks/2026/02/how-pick-your-password-manager", "", "",
  "Any", "Web article (guidance)", "Intermediate", 540, "about 540 words (est.)", "2026-05-12",
  "Compares password managers built into browsers and systems with separate ones, and lists four things to check.",
  "Direct fit for WARN_BROWSER_VAULT_ONLY."),
 ("LC47", "Password Management", "", "Bitwarden Security Whitepaper", "Bitwarden Help Center",
  "https://bitwarden.com/help/bitwarden-security-white-paper/", "", "",
  "Any", "White paper (web)", "Advanced", 6000, "more than 6,000 words (est.)", "not stated",
  "How a vault is encrypted: master password, key derivation (PBKDF2, Argon2id), key hierarchy, account recovery, audits.",
  "Fit for users who want to check how a password manager protects its data; vendor document."),
]

EXCLUDED = [
 ("https://www.cisa.gov/secure-our-world/use-strong-passwords", "CISA, Use strong passwords", "fetch failed at the site (client error); not included"),
 ("https://support.mozilla.org/lt/kb/tips-assessing-safety-extension", "Mozilla, extension safety (LT)", "serves the English text; kept only as EN (LC10)"),
 ("https://ncsc.gov.uk/collection/top-tips-for-staying-secure-online/password-managers", "NCSC, password managers", "now shows the collection overview (NCSC guidance v2.0, 2026-12-01); replaced by 'Protect your accounts' (LC11)"),
 ("https://vdai.lrv.lt/public/canonical/1734937137/678/Rekomendacia_del_slaptazodziu_2024.pdf", "VDAI, recommendation on secure passwords (LT)", "written for data controllers under the GDPR, not for device users; recommends changes every 6 months"),
 ("https://cisa.gov/resources-tools/training/protect-physical-security-your-digital-devices", "CISA, Protect the Physical Security of Your Digital Devices", "advises a 15-minute auto-lock and gives no steps; LC24 gives the steps"),
 ("https://attack.mitre.org/techniques/T1552/001", "MITRE ATT&CK, Credentials In Files", "describes the attack for analysts; little the user can act on"),
 ("https://docs.cryptomator.org/desktop/getting-started/", "Cryptomator, Getting Started", "about 30 words of text; replaced by 'Adding Vaults' (LC32)"),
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
        elif "2 min 17 s" in length:
            minutes = 3
        elif words:
            minutes = math.ceil(words / 200)
        else:
            minutes = ""
        out.append(OrderedDict(zip(COLS, [i, gap, "; ".join(GAPS[gap]), also, title, prov, url, lt, ru, "/".join(langs),
                                          plat, fmt, lvl, length, minutes, upd, content, fit, CHECKED if int(i[2:]) <= 21 else CHECKED_2, "", "", "", "", ""])))
    return out


def coverage(rs):
    cov = []
    for gap, rules in GAPS.items():
        prim = [r for r in rs if r["competency_gap"] == gap]
        sec = [r for r in rs if gap in r["also_covers_gaps"]]
        langs = sorted({l for r in prim + sec for l in r["languages_verified"].split("/")})
        cov.append(OrderedDict([("competency_gap", gap), ("rule_ids", "; ".join(rules)), ("primary_entries", len(prim)),
                                ("secondary_entries", len(sec))]
                               + [(l.lower(), sum(r["level_proposed"].startswith(l) for r in prim)) for l in LEVELS]
                               + [("languages", "/".join(langs)),
                                ("entry_ids", ", ".join(r["id"] for r in prim + sec))]))
    return cov


def main():
    rs = rows()
    assert len({r["id"] for r in rs}) == len(rs)
    assert all(r["competency_gap"] in GAPS for r in rs)
    assert all(g in GAPS for r in rs for g in r["also_covers_gaps"].split("; ") if g)
    assert all(u == "" or (u.startswith("https://") and " " not in u) for r in rs for u in (r["url"], r["url_lt"], r["url_ru"]))
    assert len({r["url"] for r in rs}) == len(rs)
    with open(os.path.join(HERE, "catalogue.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows(rs)
    cov = coverage(rs)
    assert all(c["primary_entries"] + c["secondary_entries"] > 0 for c in cov), "a gap has no resource"
    assert all(c[l.lower()] > 0 for c in cov for l in LEVELS), "a gap has no resource for a level"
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
        print("  %-32s primary %d (B%d I%d A%d), secondary %d, %s" % (
            c["competency_gap"], c["primary_entries"], c["beginner"], c["intermediate"], c["advanced"],
            c["secondary_entries"], c["languages"]))


if __name__ == "__main__":
    main()
