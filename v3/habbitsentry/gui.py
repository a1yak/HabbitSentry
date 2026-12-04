"""HabbitSentry participant app (Tkinter, standard library only)."""

import json
import os
import queue
import subprocess
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from . import config
from .core import Scanner, build_export, default_save_dir, new_participant_id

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
    "• Your answers to a short optional questionnaire.\n\n"
    "WHAT IS NOT COLLECTED\n"
    "No passwords, no file contents, no file names, no web addresses, no browsing history, "
    "no user names, no name or e-mail. Nothing is sent over the internet: the app works fully "
    "offline. You decide whether to send the data file.\n\n"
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
        self.participant_id = new_participant_id()
        self.consent = False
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
                                              name=config.RESEARCHER_NAME, contact=config.RESEARCHER_CONTACT))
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

        ttk.Button(foot, text="Quit", command=self.destroy).pack(side="left")
        self._next = ttk.Button(foot, text="Continue →", style="Accent.TButton",
                                command=self._accept_consent, state="disabled")
        self._next.pack(side="right")

    def _consent_changed(self):
        self._next.configure(state="normal" if all(v.get() for v in self._cv) else "disabled")

    def _accept_consent(self):
        self.consent = True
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
        self.show_scanning()

    # ---------------- step 3: scanning ----------------
    def show_scanning(self):
        self._clear()
        c = self.container
        ttk.Label(c, text="Scanning this computer…", style="Title.TLabel").pack(anchor="w")
        ttk.Label(c, text="Step 3 of 4 · Usually takes under a minute. Everything stays on this computer.",
                  style="Muted.TLabel").pack(anchor="w", pady=(0, 30))
        self._bar = ttk.Progressbar(c, mode="determinate", maximum=5, length=600)
        self._bar.pack(pady=10)
        self._step = ttk.Label(c, text="Starting…")
        self._step.pack()

        def progress(step, total, label):
            self._q.put(("progress", step, total, label))

        def worker():
            try:
                report = Scanner(home_override=self.home_override, progress=progress).scan()
                self._q.put(("done", report))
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
                    self.report = msg[1]
                    self.export = build_export(self.report, self.participant_id, self.answers, self.consent)
                    self.show_results()
                    return
                elif msg[0] == "error":
                    messagebox.showerror(config.APP_NAME, "The scan failed:\n%s" % msg[1])
                    self.show_questions()
                    return
        except queue.Empty:
            pass
        self.after(100, self._poll)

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

        foot = self._footer(c)
        sf = ScrollFrame(c)
        sf.pack(fill="both", expand=True, pady=(8, 0))
        body = sf.inner

        ttk.Label(body, text="Competency portfolio", style="H2.TLabel").pack(anchor="w", pady=(4, 4))
        grid = ttk.Frame(body)
        grid.pack(fill="x")
        for i, (dom, val) in enumerate(port["domain_scores"].items()):
            ttk.Label(grid, text=dom, width=22).grid(row=i, column=0, sticky="w", pady=2)
            pb = ttk.Progressbar(grid, maximum=100, value=val, length=360)
            pb.grid(row=i, column=1, sticky="we", padx=8)
            ttk.Label(grid, text=str(val)).grid(row=i, column=2, sticky="e")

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

        if r["upskilling_plan"]:
            ttk.Label(body, text="Your upskilling plan", style="H2.TLabel").pack(anchor="w", pady=(14, 4))
            for i, item in enumerate(r["upskilling_plan"], 1):
                ttk.Label(body, text="%d. %s  (%s)" % (i, item["recommended_module"],
                                                      item["estimated_time_investment"])).pack(anchor="w")

        ttk.Button(foot, text="Save my full report…", command=self._save_report).pack(side="left")
        ttk.Button(foot, text="Next: share anonymous data →", style="Accent.TButton",
                   command=self.show_share).pack(side="right")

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
                          "It contains only counts, on/off settings and your questionnaire answers.",
                  style="Muted.TLabel", wraplength=720).pack(anchor="w", pady=(0, 6))
        ttk.Label(c, text="Your participant ID: %s  (keep it if you may want your data deleted later)"
                  % self.participant_id, style="H2.TLabel").pack(anchor="w", pady=(0, 6))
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

    def _save_export(self):
        name = "HabbitSentry_%s.json" % self.participant_id
        path = filedialog.asksaveasfilename(
            title="Save anonymous data file", initialdir=str(default_save_dir()),
            initialfile=name, defaultextension=".json", filetypes=[("JSON", "*.json")])
        if not path:
            return
        Path(path).write_text(json.dumps(self.export, indent=2, ensure_ascii=False), encoding="utf-8")
        self._saved_path = Path(path)
        self._share_status.configure(
            text="Saved to %s\nPlease e-mail this file to %s. Thank you for taking part!"
                 % (path, config.RESEARCHER_CONTACT))
        if messagebox.askyesno(config.APP_NAME, "Data file saved. Open the folder that contains it?"):
            open_folder(self._saved_path.parent)

    def _finish(self):
        if not getattr(self, "_saved_path", None):
            if not messagebox.askyesno(config.APP_NAME,
                                       "You have not saved the data file. Quit anyway?"):
                return
        self.destroy()


def open_folder(path):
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
