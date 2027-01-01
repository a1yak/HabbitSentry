"""HabbitSentry participant app (Tkinter, standard library only)."""

import json
import os
import queue
import subprocess
import sys
import threading
import tkinter as tk
import urllib.error
import webbrowser
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from . import config, gliner_detector, participant
from .core import Scanner, build_export, default_save_dir
from .detectors import CREDENTIAL, PERSONAL
from .plan import percent

SEVERITY_COLOURS = {"CRITICAL": "#B42318", "HIGH": "#C4320A", "MEDIUM": "#B54708", "LOW": "#475467"}
ACCENT = "#1F4E79"

CONSENT_TEXT = (
    "You are invited to take part in a master's thesis study at {inst}.\n\n"
    "Study: {title}\n"
    "Researcher: {name} ({contact})\n\n"
    "WHAT THE APP DOES\n"
    "It checks a few security settings and habits on this computer, shows you a personal "
    "security report with recommendations, and (only if you choose) saves an anonymous data "
    "file that you can send to the researcher.\n\n"
    "WHAT IS COLLECTED\n"
    "• Settings: firewall on/off, disk encryption on/off, screen-lock timeout.\n"
    "• Browsers: whether Safe Browsing is on and how many extensions are installed.\n"
    "• Files: only COUNTS of files on the Desktop, Downloads and Documents whose names suggest "
    "sensitive content (e.g. 'passport', 'bank'). File names themselves are never saved.\n"
    "• Saved passwords: only COUNTS (how many, how many on http:// sites, how many are old, how "
    "many user names repeat on 3+ sites). Passwords are never read. Web addresses and user "
    "names are never saved.\n"
    "• Whether a password manager is installed.\n"
    "• Your answers to a short optional questionnaire.\n"
    "• Scores and levels (Beginner, Intermediate, Expert) that the app calculates from the "
    "checks above.\n\n"
    "OPTIONAL: CHECK INSIDE FILES\n"
    "Normally the app looks only at file names. If you choose one of the two checks below, it also opens "
    "text files, Word (.docx), Excel (.xlsx) and OpenDocument files that lie directly on the Desktop, in "
    "Downloads and in Documents, and looks for login details, payment card and bank account numbers and "
    "personal ID numbers. Subfolders, PDF files and pictures are not opened. Both checks run on this "
    "computer, and your files are never sent anywhere.\n"
    "• The quick check uses a small trained model that is part of the app.\n"
    "• The thorough check uses a large ready-made language model (GLiNER) as well. It finds more, but it takes up to 10 minutes, and "
    "the app first downloads the model (about {size} MB, once) from huggingface.co. That site sees your internet address, as "
    "with any download, but nothing about you, your files or your results. You can delete the model on the last screen.\n"
    "Both can be wrong, so the app shows you the "
    "files it found and asks you to confirm each one. Only COUNTS are saved: how many files were checked, "
    "how many looked suspicious, how many you confirmed or rejected, and which check you chose. File names are never saved. You can take part without this check.\n\n"
    "WHAT IS NOT COLLECTED\n"
    "No passwords, no file contents, no file names, no web addresses, no browsing history, "
    "no user names, no name or e-mail. Nothing about you is sent over the internet: the app works "
    "offline, except for downloading the model if you choose the thorough check. You decide whether to send the data file. Links to learning materials open in your "
    "browser only when you click them.\n\n"
    "REPEATED SCANS\n"
    "When you save a data file, the app keeps your random participant ID on this computer, in "
    "your user profile. If you run the app again, the new file carries the same ID, so the "
    "researcher can compare your scans over time. The ID says nothing about who you are. You can "
    "delete it from this computer at any time with the button on the last screen.\n\n"
    "YOUR RIGHTS\n"
    "Taking part is voluntary. You can stop at any time. Your data file carries a random "
    "participant ID; quote it to the researcher if you later want your data deleted.\n"
)

QUESTIONS = [
    ("self_rated_level", "How would you rate your own cybersecurity knowledge?",
     ["Beginner", "Intermediate", "Advanced"]),
    ("uses_password_manager", "Do you use a password manager (e.g. Bitwarden, 1Password, KeePass)?",
     ["Yes", "No", "Not sure"]),
    ("password_reuse", "How often do you reuse the same password on different websites?",
     ["Never", "Sometimes", "Often"]),
    ("mfa_main_email", "Is two-factor authentication turned on for your main e-mail account?",
     ["Yes", "No", "Not sure"]),
    ("sensitive_files_exposed", "Do you keep sensitive documents (ID scans, bank statements, "
     "contracts) on your Desktop or in Downloads?", ["Yes", "No", "Not sure"]),
    ("updates_promptly", "Do you install operating-system and browser updates promptly?",
     ["Always", "Sometimes", "Rarely"]),
    ("security_training", "Have you had any cybersecurity training (at work or study) in the "
     "last two years?", ["Yes", "No"]),
]
NO_ANSWER = "Prefer not to say"
YES, NO, NOT_SURE = "Yes", "No", "Not sure"
MAX_FILES_SHOWN = 200
MODEL_MB = gliner_detector.TOTAL_BYTES // 10**6
KIND_WORDS = {CREDENTIAL: "login details", PERSONAL: "a card, bank account or ID number"}


class ScrollFrame(ttk.Frame):
    def __init__(self, parent, **kw):
        super().__init__(parent, **kw)
        self.canvas = tk.Canvas(self, highlightthickness=0, borderwidth=0)
        bar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.inner = ttk.Frame(self.canvas)
        self.inner.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self._win = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfigure(self._win, width=e.width))
        self.canvas.configure(yscrollcommand=bar.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        bar.pack(side="right", fill="y")
        self.canvas.bind("<Enter>", lambda e: self.canvas.bind_all("<MouseWheel>", self._wheel))
        self.canvas.bind("<Leave>", lambda e: self.canvas.unbind_all("<MouseWheel>"))

    def _wheel(self, event):
        self.canvas.yview_scroll(int(-event.delta / 120) or (-1 if event.delta > 0 else 1), "units")


class App(tk.Tk):
    def __init__(self, home_override=None):
        super().__init__()
        self.title("%s — personal security check" % config.APP_NAME)
        self.geometry("780x640")
        self.minsize(680, 540)
        self.home_override = home_override
        self.participant_id = participant.load_id(home_override) or participant.new_id()
        self.consent = False
        self.content_check = None                # detector of the optional content check
        self.scanner = None
        self.content_answers = {}                # files found and the user's answers, never saved
        self.answers = {}
        self.report = None
        self.export = None
        self._q = queue.Queue()
        self._style()
        self.container = ttk.Frame(self, padding=18)
        self.container.pack(fill="both", expand=True)
        self.show_consent()

    # ---------------- look ----------------
    def _style(self):
        st = ttk.Style(self)
        if sys.platform.startswith("linux") and "clam" in st.theme_names():
            st.theme_use("clam")
        base = ("Segoe UI", 10) if os.name == "nt" else ("DejaVu Sans", 10)
        from tkinter import font as tkfont
        for named in ("TkDefaultFont", "TkTextFont", "TkMenuFont"):
            try:
                tkfont.nametofont(named).configure(family=base[0], size=base[1])
            except tk.TclError:
                pass
        st.configure("Title.TLabel", font=(base[0], 17, "bold"), foreground=ACCENT)
        st.configure("H2.TLabel", font=(base[0], 12, "bold"))
        st.configure("Level.TLabel", font=(base[0], 10, "bold"), foreground=ACCENT)
        st.configure("Muted.TLabel", foreground="#555")
        st.configure("Score.TLabel", font=(base[0], 34, "bold"), foreground=ACCENT)
        st.configure("Accent.TButton", font=(base[0], 10, "bold"))
        self.base_font = base

    def _clear(self):
        for w in self.container.winfo_children():
            w.destroy()

    def _footer(self, parent):
        bar = ttk.Frame(parent)
        bar.pack(side="bottom", fill="x", pady=(12, 0))
        ttk.Separator(parent).pack(side="bottom", fill="x", pady=(8, 0))
        return bar

    # ---------------- step 1: consent ----------------
    def show_consent(self):
        self._clear()
        c = self.container
        ttk.Label(c, text="Welcome to %s" % config.APP_NAME, style="Title.TLabel").pack(anchor="w")
        ttk.Label(c, text="Step 1 of 4 · Information and consent", style="Muted.TLabel").pack(anchor="w", pady=(0, 8))

        foot = self._footer(c)
        box = ttk.Frame(c)
        box.pack(fill="both", expand=True)
        txt = tk.Text(box, wrap="word", height=14, relief="flat", padx=10, pady=8, background="#F7F8FA")
        bar = ttk.Scrollbar(box, command=txt.yview)
        txt.configure(yscrollcommand=bar.set)
        txt.insert("1.0", CONSENT_TEXT.format(inst=config.INSTITUTION, title=config.STUDY_TITLE,
                                              name=config.RESEARCHER_NAME, contact=config.RESEARCHER_CONTACT,
                                              size=MODEL_MB))
        txt.configure(state="disabled")
        txt.pack(side="left", fill="both", expand=True)
        bar.pack(side="right", fill="y")

        self._cv = [tk.BooleanVar() for _ in range(3)]
        labels = ["I am 18 or older.",
                  "I have read the information above and understand what is collected.",
                  "I agree to take part in this study."]
        checks = ttk.Frame(c)
        checks.pack(fill="x", pady=(10, 0))
        for var, lab in zip(self._cv, labels):
            ttk.Checkbutton(checks, text=lab, variable=var, command=self._consent_changed).pack(anchor="w", pady=1)

        ttk.Separator(checks).pack(fill="x", pady=5)
        ttk.Label(checks, text="Optional: also check inside my files for login details and personal numbers. "
                               "Only counts are saved.").pack(anchor="w", pady=(1, 0))
        self._content_var = tk.StringVar()
        options = [("No, look at file names only", ""),
                   ("Quick check, with the small model that is part of the app", config.CONTENT_DETECTOR)]
        if gliner_detector.available():
            ready = gliner_detector.downloaded()
            options.append(("Thorough check: finds more, takes up to 10 minutes" +
                            ("" if ready else ", downloads %d MB once" % MODEL_MB), config.THOROUGH_DETECTOR))
        for text, detector in options:
            ttk.Radiobutton(checks, text=text, value=detector, variable=self._content_var).pack(anchor="w", padx=(18, 0))

        ttk.Button(foot, text="Quit", command=self.destroy).pack(side="left")
        self._next = ttk.Button(foot, text="Continue →", style="Accent.TButton",
                                command=self._accept_consent, state="disabled")
        self._next.pack(side="right")

    def _consent_changed(self):
        self._next.configure(state="normal" if all(v.get() for v in self._cv) else "disabled")

    def _accept_consent(self):
        self.consent = True
        self.content_check = self._content_var.get() or None
        self.show_questions()

    # ---------------- step 2: self-assessment ----------------
    def show_questions(self):
        self._clear()
        c = self.container
        ttk.Label(c, text="A few quick questions", style="Title.TLabel").pack(anchor="w")
        ttk.Label(c, text="Step 2 of 4 · About 1 minute. Answer before the scan so the results don't "
                          "influence you.", style="Muted.TLabel", wraplength=700).pack(anchor="w", pady=(0, 8))
        foot = self._footer(c)
        sf = ScrollFrame(c)
        sf.pack(fill="both", expand=True)
        self._qvars = {}
        for i, (key, text, options) in enumerate(QUESTIONS, 1):
            frame = ttk.Frame(sf.inner, padding=(4, 6))
            frame.pack(fill="x", anchor="w")
            ttk.Label(frame, text="%d. %s" % (i, text), wraplength=680).pack(anchor="w")
            var = tk.StringVar(value="")
            row = ttk.Frame(frame)
            row.pack(anchor="w", pady=(3, 0))
            for opt in options + [NO_ANSWER]:
                ttk.Radiobutton(row, text=opt, value=opt, variable=var).pack(side="left", padx=(0, 14))
            self._qvars[key] = var
        ttk.Button(foot, text="← Back", command=self.show_consent).pack(side="left")
        ttk.Button(foot, text="Start scan →", style="Accent.TButton", command=self._start_scan).pack(side="right")

    def _start_scan(self):
        self.answers = {}
        for key, var in self._qvars.items():
            val = var.get()
            self.answers[key] = None if val in ("", NO_ANSWER) else val
        if self.content_check == config.THOROUGH_DETECTOR:
            self.show_model()
        else:
            self.show_scanning()

    # ---------------- step 3a: the model of the thorough check ----------------
    def show_model(self):
        """Download the model if it is not here yet and load it, so that a problem shows before the scan."""
        self._clear()
        c = self.container
        ttk.Label(c, text="Preparing the thorough check…", style="Title.TLabel").pack(anchor="w")
        ttk.Label(c, text="Step 3 of 4 · The model is downloaded once and then stays on this computer, so the next scan "
                          "starts at once. You can delete it on the last screen. Your files are not sent anywhere.",
                  style="Muted.TLabel", wraplength=720).pack(anchor="w", pady=(0, 30))
        foot = self._footer(c)
        bar = ttk.Progressbar(c, mode="determinate", maximum=gliner_detector.TOTAL_BYTES, length=600)
        bar.pack(pady=10)
        state = ttk.Label(c, text="Starting…", wraplength=700)
        state.pack()
        stop = threading.Event()
        news = queue.Queue()

        def use_quick():
            stop.set()
            self.content_check = config.CONTENT_DETECTOR
            self.show_scanning()

        ttk.Button(foot, text="Use the quick check instead", command=use_quick).pack(side="left")
        again = ttk.Button(foot, text="Try again", command=self.show_model)

        def worker():
            try:
                if not gliner_detector.downloaded():
                    gliner_detector.download(lambda done, total: news.put(("progress", done)), stop.is_set)
                news.put(("load", None))
                gliner_detector.load()
                news.put(("ready", None))
            except gliner_detector.Cancelled:
                pass
            except Exception as exc:
                news.put(("error", exc))

        def poll():
            if stop.is_set():
                return
            while not news.empty():
                what, value = news.get()
                if what == "progress":
                    bar.configure(value=value)
                    state.configure(text="Downloading: %d of %d MB" % (value // 10**6, MODEL_MB))
                elif what == "load":
                    bar.configure(value=gliner_detector.TOTAL_BYTES)
                    state.configure(text="Opening the model…")
                elif what == "ready":
                    self.show_scanning()
                    return
                else:
                    reason = "no connection to huggingface.co" if isinstance(value, urllib.error.URLError) else value
                    state.configure(text="The thorough check could not be prepared: %s. You can try again; the download "
                                         "continues where it stopped. Or use the quick check." % reason)
                    again.pack(side="right")
                    return
            self.after(100, poll)

        threading.Thread(target=worker, daemon=True).start()
        poll()

    # ---------------- step 3: scanning ----------------
    def show_scanning(self):
        self._clear()
        c = self.container
        ttk.Label(c, text="Scanning this computer…", style="Title.TLabel").pack(anchor="w")
        ttk.Label(c, text="Step 3 of 4 · %s Everything stays on this computer."
                          % ("The thorough check takes up to 10 minutes." if self.content_check == config.THOROUGH_DETECTOR
                             else "Usually takes under a minute."),
                  style="Muted.TLabel").pack(anchor="w", pady=(0, 30))
        self._bar = ttk.Progressbar(c, mode="determinate", maximum=5, length=600)
        self._bar.pack(pady=10)
        self._step = ttk.Label(c, text="Starting…")
        self._step.pack()

        def progress(step, total, label):
            self._q.put(("progress", step, total, label))

        check_contents = self.content_check

        def worker():
            try:
                scanner = Scanner(home_override=self.home_override, progress=progress,
                                  check_contents=check_contents)
                scanner.scan()
                self._q.put(("done", scanner))
            except Exception as exc:  # pragma: no cover
                self._q.put(("error", repr(exc)))

        threading.Thread(target=worker, daemon=True).start()
        self.after(100, self._poll)

    def _poll(self):
        try:
            while True:
                msg = self._q.get_nowait()
                if msg[0] == "progress":
                    _, step, total, label = msg
                    self._bar.configure(maximum=total, value=step)
                    self._step.configure(text=label + "…")
                elif msg[0] == "done":
                    self.scanner = msg[1]
                    if self.scanner.content_matches:
                        self.show_review()
                    else:
                        self._finish_scan({})
                    return
                elif msg[0] == "error":
                    messagebox.showerror(config.APP_NAME, "The scan failed:\n%s" % msg[1])
                    self.show_questions()
                    return
        except queue.Empty:
            pass
        self.after(100, self._poll)

    # ---------------- step 3b: the user checks the files found inside ----------------
    def show_review(self):
        self._clear()
        c = self.container
        matches = self.scanner.content_matches
        ttk.Label(c, text="Please check these files", style="Title.TLabel").pack(anchor="w")
        ttk.Label(c, text="Step 3 of 4 · %d file(s) seem to contain login details or personal numbers. The app can be wrong, "
                          "so only the files you confirm count. The names are not saved, only how many you "
                          "confirmed or rejected." % len(matches),
                  style="Muted.TLabel", wraplength=720).pack(anchor="w", pady=(0, 8))
        foot = self._footer(c)
        sf = ScrollFrame(c)
        sf.pack(fill="both", expand=True)
        choices = {}
        for m in matches[:MAX_FILES_SHOWN]:
            row = ttk.Frame(sf.inner, padding=(4, 5))
            row.pack(fill="x", anchor="w")
            ttk.Label(row, text="%s: %s" % (m.folder, m.name), wraplength=680).pack(anchor="w")
            line = ttk.Frame(row)
            line.pack(anchor="w")
            ttk.Label(line, text="Contains %s?" % kind_words(m), style="Muted.TLabel").pack(side="left", padx=(0, 12))
            choices[m] = tk.StringVar(value=NOT_SURE)
            for option in (YES, NO, NOT_SURE):
                ttk.Radiobutton(line, text=option, value=option, variable=choices[m]).pack(side="left", padx=(0, 10))
            ttk.Button(line, text="Open file", command=lambda p=m.path: open_path(p)).pack(side="left")
        if len(matches) > MAX_FILES_SHOWN:
            ttk.Label(sf.inner, text="… and %d more that are not shown and do not count."
                                     % (len(matches) - MAX_FILES_SHOWN)).pack(anchor="w")

        def done():
            answers = {YES: True, NO: False, NOT_SURE: None}
            self._finish_scan({m: answers[v.get()] for m, v in choices.items()})

        self._review_choices = choices
        ttk.Button(foot, text="Show my report →", style="Accent.TButton", command=done).pack(side="right")

    def _finish_scan(self, answers):
        self.content_answers = answers
        self.report = self.scanner.report(answers)
        self.export = build_export(self.report, self.participant_id, self.answers, self.consent,
                                   self.content_check is not None)
        self.show_results()

    # ---------------- step 4: results ----------------
    def show_results(self):
        self._clear()
        c = self.container
        r = self.report
        port = r["competency_portfolio"]
        head = ttk.Frame(c)
        head.pack(fill="x")
        left = ttk.Frame(head)
        left.pack(side="left", anchor="n")
        ttk.Label(left, text="Your security report", style="Title.TLabel").pack(anchor="w")
        ttk.Label(left, text="Step 4 of 4 · This report is for you; it is not sent anywhere.",
                  style="Muted.TLabel").pack(anchor="w")
        right = ttk.Frame(head)
        right.pack(side="right")
        ttk.Label(right, text="%d/100" % port["overall_behavioral_hygiene_score"], style="Score.TLabel").pack()
        ttk.Label(right, text="overall hygiene score", style="Muted.TLabel").pack()
        levels = port["user_levels"]
        ttk.Label(right, text="Overall level: %s" % levels["overall"]["level"],
                  style="H2.TLabel").pack(pady=(2, 0))

        foot = self._footer(c)
        sf = ScrollFrame(c)
        sf.pack(fill="both", expand=True, pady=(8, 0))
        body = sf.inner

        ttk.Label(body, text="Competency portfolio", style="H2.TLabel").pack(anchor="w", pady=(4, 4))
        grid = ttk.Frame(body)
        grid.pack(fill="x")
        for i, (dom, val) in enumerate(port["domain_scores"].items()):
            lev = levels["domains"][dom]
            ttk.Label(grid, text=dom, width=22).grid(row=2 * i, column=0, sticky="w", pady=(4, 0))
            pb = ttk.Progressbar(grid, maximum=100, value=val, length=250)
            pb.grid(row=2 * i, column=1, sticky="we", padx=8, pady=(4, 0))
            ttk.Label(grid, text="%d/100" % val).grid(row=2 * i, column=2, sticky="e", pady=(4, 0))
            ttk.Label(grid, text=lev["level"], style="Level.TLabel").grid(
                row=2 * i, column=3, sticky="w", padx=(14, 0), pady=(4, 0))
            why = "Based on %d of %d checks" % (lev["checks_used"], lev["checks_total"])
            if lev["reason"]:
                why += ": " + lev["reason"]
                mix = percent(lev["memberships"])
                if mix != lev["level"]:
                    why += " (%s)" % mix
            ttk.Label(grid, text=why + ".", style="Muted.TLabel", wraplength=480).grid(
                row=2 * i + 1, column=1, columnspan=3, sticky="w", padx=8)
        ttk.Label(body, text="Overall level: %s (%s). The levels describe the settings and habits found on this computer, not "
                             "everything you know about security."
                             % (levels["overall"]["level"], levels["overall"]["reason"]), style="Muted.TLabel",
                  wraplength=700).pack(anchor="w", pady=(8, 0))

        unc = r["meta"]["uncollected_checks"]
        if unc:
            ttk.Label(body, text="Could not check (not counted against you): " + ", ".join(
                u.replace("_", " ") for u in unc), style="Muted.TLabel", wraplength=700).pack(anchor="w", pady=(6, 0))

        ttk.Label(body, text="What we found", style="H2.TLabel").pack(anchor="w", pady=(14, 4))
        if not r["anomalies"]:
            ttk.Label(body, text="No risks found. Well done!").pack(anchor="w")
        for f in r["anomalies"]:
            card = tk.Frame(body, background="#F7F8FA", padx=10, pady=6)
            card.pack(fill="x", pady=3)
            tk.Label(card, text=f["risk_level"], fg="white", bg=SEVERITY_COLOURS[f["risk_level"]],
                     font=(self.base_font[0], 8, "bold"), padx=6).pack(side="left", anchor="n", padx=(0, 10))
            txt = tk.Frame(card, background="#F7F8FA")
            txt.pack(side="left", fill="x", expand=True)
            tk.Label(txt, text=f["finding"], bg="#F7F8FA", anchor="w", justify="left", wraplength=600,
                     font=(self.base_font[0], 10, "bold")).pack(anchor="w")
            tk.Label(txt, text="What to do: " + f["remediation"], bg="#F7F8FA", anchor="w",
                     justify="left", wraplength=600).pack(anchor="w")

        if r["meta"]["content_check"]["done"]:
            self._content_result(body, r["features"])

        if r["upskilling_plan"]:
            ttk.Label(body, text="Your upskilling plan", style="H2.TLabel").pack(anchor="w", pady=(14, 0))
            ttk.Label(body, text="Most serious problem first, with materials chosen for your level. "
                                 "Priority and match are scores from 0 to 100.",
                      style="Muted.TLabel").pack(anchor="w", pady=(0, 4))
            for item in r["upskilling_plan"]:
                self._plan_step(body, item)

        ttk.Button(foot, text="Save my full report…", command=self._save_report).pack(side="left")
        ttk.Button(foot, text="Next: share anonymous data →", style="Accent.TButton",
                   command=self.show_share).pack(side="right")

    def _content_result(self, parent, counts):
        ttk.Label(parent, text="Inside your files", style="H2.TLabel").pack(anchor="w", pady=(14, 0))
        text = "%d file(s) checked with the %s check." % (
            counts["content_files_checked_count"],
            "thorough" if self.content_check == config.THOROUGH_DETECTOR else "quick")
        if counts["content_files_not_checked_count"]:
            text += " %d could not be checked (locked, too large, only in the cloud, or out of time)." \
                % counts["content_files_not_checked_count"]
        if self.content_answers:
            text += " %d looked suspicious, and you confirmed %d." % (
                counts["content_flagged_files_count"], counts["content_confirmed_files_count"])
        else:
            text += " None seems to contain login details or personal numbers."
        ttk.Label(parent, text=text, wraplength=700).pack(anchor="w")
        confirmed = ["• %s: %s (%s)" % (m.folder, m.name, kind_words(m))
                     for m, answer in self.content_answers.items() if answer]
        if confirmed:
            ttk.Label(parent, text="\n".join(confirmed), wraplength=700).pack(anchor="w", pady=(2, 0))
            ttk.Label(parent, text="This list is only on this screen and is not saved.",
                      style="Muted.TLabel").pack(anchor="w", pady=(2, 0))
        ttk.Label(parent, text="The File Organization level uses the files you confirmed. The score does not: it uses "
                               "file names only, so that it means the same with and without this check.",
                  style="Muted.TLabel", wraplength=700).pack(anchor="w")

    def _plan_step(self, parent, item):
        bg = "#F7F8FA"
        card = tk.Frame(parent, background=bg, padx=10, pady=6)
        card.pack(fill="x", pady=3)
        head = tk.Frame(card, background=bg)
        head.pack(fill="x")
        tk.Label(head, text="%d. %s" % (item["priority"], item["competency_gap"]), bg=bg,
                 font=(self.base_font[0], 10, "bold")).pack(side="left")
        tk.Label(head, text=item["risk_level"], fg="white", bg=SEVERITY_COLOURS[item["risk_level"]],
                 font=(self.base_font[0], 8, "bold"), padx=6).pack(side="left", padx=8)
        level = item["level"]
        tk.Label(head, text="%s · %s" % (item["domain"], level), fg="#555", bg=bg).pack(side="left")
        tk.Label(head, text="priority %d" % round(item["priority_score"]), fg="#555", bg=bg).pack(side="right")
        tk.Label(card, text="Why here: " + item["why"], fg="#555", bg=bg, anchor="w", justify="left",
                 wraplength=660).pack(anchor="w")
        for action in item["actions"]:
            tk.Label(card, text="• " + action, bg=bg, anchor="w", justify="left",
                     wraplength=660).pack(anchor="w")
        if not item["resources"]:
            tk.Label(card, text="No learning material for this system in the catalogue yet.",
                     fg="#555", bg=bg).pack(anchor="w")
        for res in item["resources"]:
            self._link(card, "Learn: " + res["title"], res["url"], bg, wraplength=660).pack(anchor="w")
            row = tk.Frame(card, background=bg)
            row.pack(anchor="w", padx=(12, 0))
            facts = ["match %d" % round(res["match"]), res["provider"]]
            if res["minutes"]:
                facts.append("%d min" % res["minutes"] if res["minutes"] <= 60
                             else "%d hours" % round(res["minutes"] / 60))
            if "EN" not in res["languages"]:
                facts.append("only in " + ", ".join(res["languages"]))
            tk.Label(row, text=" · ".join(facts), fg="#555", bg=bg).pack(side="left")
            for lang, url in res["translations"].items():
                self._link(row, lang, url, bg).pack(side="left", padx=(8, 0))
            tk.Label(card, text="Why this: %s." % res["why"], fg="#555", bg=bg, anchor="w", justify="left",
                     wraplength=640).pack(anchor="w", padx=(12, 0))

    def _link(self, parent, text, url, bg, **kw):
        lab = tk.Label(parent, text=text, fg=ACCENT, bg=bg, cursor="hand2", anchor="w", justify="left",
                       font=(self.base_font[0], 10, "underline"), takefocus=True, **kw)
        for event in ("<Button-1>", "<Return>"):
            lab.bind(event, lambda e: webbrowser.open(url))
        return lab

    def _save_report(self):
        path = filedialog.asksaveasfilename(
            title="Save your personal report", initialdir=str(default_save_dir()),
            initialfile="HabbitSentry_my_report.json", defaultextension=".json",
            filetypes=[("JSON", "*.json")])
        if path:
            Path(path).write_text(json.dumps(self.report, indent=2, ensure_ascii=False), encoding="utf-8")
            messagebox.showinfo(config.APP_NAME, "Report saved.")

    # ---------------- share ----------------
    def show_share(self):
        self._clear()
        c = self.container
        ttk.Label(c, text="Share your anonymous data", style="Title.TLabel").pack(anchor="w")
        ttk.Label(c, text="Below is the complete content of the data file, exactly as it will be saved. "
                          "It contains only counts, on/off settings, the scores and levels calculated from them, and "
                          "your questionnaire answers.",
                  style="Muted.TLabel", wraplength=720).pack(anchor="w", pady=(0, 6))
        row = ttk.Frame(c)
        row.pack(fill="x", pady=(0, 6))
        ttk.Label(row, text="Your participant ID: %s" % self.participant_id,
                  style="H2.TLabel").pack(side="left")
        ttk.Button(row, text="Use a new ID", command=self._new_id).pack(side="right")
        ttk.Label(c, text="Note the ID if you may want your data deleted later. It is kept on this computer "
                          "when you save the file, so a later scan can be linked to this one. “Use a new "
                          "ID” deletes it from this computer, for example when another person takes part.",
                  style="Muted.TLabel", wraplength=720).pack(anchor="w", pady=(0, 6))
        if gliner_detector.model_dir().exists():
            row = ttk.Frame(c)
            row.pack(fill="x", pady=(0, 6))
            ttk.Label(row, text="The model of the thorough check (%d MB) is kept for the next scan." % MODEL_MB).pack(side="left")
            ttk.Button(row, text="Delete the model", command=self._delete_model).pack(side="right")
        foot = self._footer(c)
        box = ttk.Frame(c)
        box.pack(fill="both", expand=True)
        txt = tk.Text(box, wrap="none", font=("Consolas" if os.name == "nt" else "DejaVu Sans Mono", 9),
                      background="#F7F8FA", relief="flat", padx=8, pady=6)
        bar = ttk.Scrollbar(box, command=txt.yview)
        txt.configure(yscrollcommand=bar.set)
        txt.insert("1.0", json.dumps(self.export, indent=2, ensure_ascii=False))
        txt.configure(state="disabled")
        txt.pack(side="left", fill="both", expand=True)
        bar.pack(side="right", fill="y")
        self._share_status = ttk.Label(c, text="", wraplength=720)
        self._share_status.pack(anchor="w", pady=(6, 0))
        ttk.Button(foot, text="← Back to report", command=self.show_results).pack(side="left")
        ttk.Button(foot, text="Finish", command=self._finish).pack(side="right")
        ttk.Button(foot, text="Save data file…", style="Accent.TButton",
                   command=self._save_export).pack(side="right", padx=8)

    def _new_id(self):
        if not participant.forget_id(self.home_override):
            messagebox.showerror(config.APP_NAME, "The ID could not be deleted from this file:\n%s"
                                 % participant.id_file(self.home_override))
            return
        self.participant_id = participant.new_id()
        self.export["participant_id"] = self.participant_id
        self._saved_path = None
        self.show_share()

    def _delete_model(self):
        if not gliner_detector.delete():
            messagebox.showerror(config.APP_NAME, "The model could not be deleted from this folder:\n%s"
                                 % gliner_detector.model_dir())
        self.show_share()

    def _save_export(self):
        name = "HabbitSentry_%s_%s.json" % (self.participant_id, self.export["scan_date"])
        path = filedialog.asksaveasfilename(
            title="Save anonymous data file", initialdir=str(default_save_dir()),
            initialfile=name, defaultextension=".json", filetypes=[("JSON", "*.json")])
        if not path:
            return
        Path(path).write_text(json.dumps(self.export, indent=2, ensure_ascii=False), encoding="utf-8")
        self._saved_path = Path(path)
        participant.keep_id(self.participant_id, self.home_override)
        self._share_status.configure(
            text="Saved to %s\nPlease e-mail this file to %s. Thank you for taking part!"
                 % (path, config.RESEARCHER_CONTACT))
        if messagebox.askyesno(config.APP_NAME, "Data file saved. Open the folder that contains it?"):
            open_path(self._saved_path.parent)

    def _finish(self):
        if not getattr(self, "_saved_path", None):
            if not messagebox.askyesno(config.APP_NAME,
                                       "You have not saved the data file. Quit anyway?"):
                return
        self.destroy()


def kind_words(match):
    return " or ".join(words for kind, words in KIND_WORDS.items() if kind in match.kinds)


def open_path(path):
    try:
        if os.name == "nt":
            os.startfile(str(path))  # noqa
        elif sys.platform == "darwin":
            subprocess.Popen(["open", str(path)])
        else:
            subprocess.Popen(["xdg-open", str(path)])
    except Exception:
        pass


def run(home_override=None):
    App(home_override=home_override).mainloop()
