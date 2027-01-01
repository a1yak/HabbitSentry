#!/usr/bin/env python3
"""Window of the real-files test (Experiment 1). Run: python thesis/exp1/real_files/app.py

Steps for the user: README.md in this folder. --selftest checks the program without a user.
"""

import json
import os
import queue
import subprocess
import sys
import tempfile
import threading

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core  # noqa: E402
from habbitsentry.core import Scanner, default_save_dir  # noqa: E402

RESULT_NAME = "HabbitSentry_real_files_result.json"
FONT, BIG = ("Segoe UI", 11), ("Segoe UI", 17, "bold")

INTRO = (
    "This program tests the detectors of the thesis on your own files. You look at up to 100 files and say whether each one "
    "holds a password or a personal number.\n\n"
    "Everything stays on this computer. The program saves one small file with counts only: no file names, no contents.\n\n"
    "1.  Choose the folders below. Subfolders are included. The more ordinary files, the better.\n"
    "2.  The program reads the files. This takes up to five minutes.\n"
    "3.  You label the files. This takes about 30-45 minutes. You can stop earlier: the files come in random order.\n"
    "4.  You send the result file.")

GUIDE = (
    "Does this file contain a REAL password or a REAL personal number?\n"
    "Password: also a PIN, an access key or token.   Personal number: personal code, passport or ID card, tax number, "
    "bank account or payment card of a person.\n"
    "These do not count: names, addresses, phone numbers, e-mails, user names, order or serial numbers, a company's own "
    "details, examples and texts about passwords.")


class App:
    def __init__(self, tk, ttk, filedialog, messagebox):
        self.tk, self.ttk, self.filedialog, self.messagebox = tk, ttk, filedialog, messagebox
        self.root = tk.Tk()
        self.root.title("HabbitSentry: test on real files")
        self.root.geometry("980x720")
        self.root.minsize(820, 600)
        self.root.option_add("*Font", FONT)
        self.q = queue.Queue()
        self.stop = False
        self.labels = []
        self.scanned = self.files = self.result = None
        self.result_path = os.path.join(str(default_save_dir()), RESULT_NAME)
        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self.start_page()

    def page(self):
        for w in self.root.winfo_children():
            w.destroy()
        for k in "1234":
            self.root.unbind(k)
        f = self.ttk.Frame(self.root, padding=20)
        f.pack(fill="both", expand=True)
        return f

    def text(self, parent, s, **kw):
        w = self.ttk.Label(parent, text=s, wraplength=920, justify="left", **kw)
        w.pack(anchor="w", pady=(0, 10))
        return w

    # ------------------------------------------------------------ 1. folders
    def start_page(self):
        f = self.page()
        self.text(f, "Test on real files", font=BIG)
        self.text(f, INTRO)
        self.box = self.tk.Listbox(f, height=7)
        self.box.pack(fill="x", pady=(4, 8))
        for p in dict.fromkeys(str(x) for x in Scanner().user_folders().values()):
            if os.path.isdir(p):
                self.box.insert("end", p)
        row = self.ttk.Frame(f)
        row.pack(fill="x")
        self.ttk.Button(row, text="Add folder...", command=self.add).pack(side="left")
        self.ttk.Button(row, text="Remove selected", command=lambda: [self.box.delete(i) for i in reversed(self.box.curselection())]).pack(side="left", padx=8)
        self.ttk.Button(row, text="Start", command=self.start_scan).pack(side="right")
        if not core.can_read_pdf():
            self.text(f, "\nPDF files are skipped, because the package pypdf is not installed.")

    def add(self):
        p = self.filedialog.askdirectory()
        if p:
            self.box.insert("end", os.path.normpath(p))

    # ------------------------------------------------------------ 2. reading
    def start_scan(self):
        folders = list(self.box.get(0, "end"))
        if not folders:
            return
        f = self.page()
        self.text(f, "Reading files", font=BIG)
        self.bar = self.ttk.Progressbar(f, maximum=100)
        self.bar.pack(fill="x", pady=10)
        self.status = self.text(f, "Looking for files...")
        threading.Thread(target=self.work, args=(folders,), daemon=True).start()
        self.poll()

    def work(self, folders):
        try:
            self.q.put(("done", core.scan(folders, lambda a, b: self.q.put(("step", a, b)), lambda: self.stop)))
        except Exception as e:  # noqa: BLE001
            self.q.put(("error", "%s: %s" % (type(e).__name__, e)))

    def poll(self):
        last = None
        while not self.q.empty():
            m = self.q.get()
            if m[0] == "step":
                last = m
            elif m[0] == "error":
                self.messagebox.showerror("Error", m[1])
                return self.start_page()
            else:
                return self.begin_labels(m[1])
        if last:
            self.bar["value"] = 100 * last[1] / max(1, last[2])
            self.status["text"] = "%d of %d files" % (last[1], last[2])
        self.root.after(100, self.poll)

    # ------------------------------------------------------------ 3. labels
    def begin_labels(self, scanned):
        self.scanned, self.files, self.labels = scanned, core.sample(scanned["files"]), []
        if not self.files:
            self.messagebox.showinfo("No files", "No readable files were found. Please choose other folders.")
            return self.start_page()
        self.label_page()

    def label_page(self):
        i = len(self.labels)
        if i >= len(self.files):
            return self.finish()
        f = self.page()
        path = self.files[i]["path"]
        top = self.ttk.Frame(f)
        top.pack(fill="x")
        self.ttk.Label(top, text="File %d of %d" % (i + 1, len(self.files)), font=BIG).pack(side="left")
        self.ttk.Button(top, text="Finish now", command=self.ask_finish).pack(side="right")
        self.ttk.Button(top, text="Open file", command=lambda: self.open(path)).pack(side="right", padx=8)
        self.text(f, os.path.basename(path) + "\n" + os.path.dirname(path)).pack(pady=(6, 6))
        row = self.ttk.Frame(f)
        row.pack(side="bottom", fill="x", pady=(10, 0))
        for k, s, lab in (("1", "1  Password", core.CREDENTIAL), ("2", "2  Personal number", core.PERSONAL), ("3", "3  No", core.NO), ("4", "4  Not sure, skip", core.SKIP)):
            self.ttk.Button(row, text=s, command=lambda l=lab: self.label(l)).pack(side="left", padx=(0, 8), ipadx=8, ipady=4)
            self.root.bind(k, lambda e, l=lab: self.label(l))
        if i:
            self.ttk.Button(row, text="Back", command=self.back).pack(side="right")
        self.ttk.Label(f, text=GUIDE, wraplength=920, justify="left").pack(side="bottom", anchor="w", pady=(8, 0))
        mid = self.ttk.Frame(f)
        mid.pack(fill="both", expand=True)
        bar = self.ttk.Scrollbar(mid)
        bar.pack(side="right", fill="y")
        t = self.tk.Text(mid, wrap="word", yscrollcommand=bar.set, font=("Consolas", 10), height=8)
        t.pack(fill="both", expand=True)
        bar["command"] = t.yview
        t.insert("1.0", core.read(path) or "(the file can no longer be read)")
        t["state"] = "disabled"

    def label(self, lab):
        self.labels.append(lab)
        self.store()
        self.label_page()

    def back(self):
        self.labels.pop()
        self.label_page()

    def store(self):
        """Saved after every answer, so nothing is lost when the program is closed."""
        self.result = core.build_result(self.scanned, list(zip(self.files, self.labels)), len(self.files))
        try:
            core.save(self.result, self.result_path)
        except OSError:
            self.result_path = os.path.join(os.path.expanduser("~"), RESULT_NAME)
            core.save(self.result, self.result_path)

    @staticmethod
    def open(path):
        if sys.platform == "win32":
            os.startfile(path)  # noqa: S606
        else:
            subprocess.Popen(["xdg-open", path])

    def ask_finish(self):
        if self.labels and self.messagebox.askyesno("Finish", "You labelled %d files. Finish now?" % len(self.labels)):
            self.finish()

    # ------------------------------------------------------------ 4. result
    def finish(self):
        f = self.page()
        self.text(f, "Done, thank you", font=BIG)
        self.text(f, "The result is saved here. Please send this file:\n" + self.result_path)
        row = self.ttk.Frame(f)
        row.pack(fill="x", pady=(0, 10))
        self.ttk.Button(row, text="Show in folder", command=lambda: self.open(os.path.dirname(self.result_path))).pack(side="left")
        self.ttk.Button(row, text="Close", command=self.root.destroy).pack(side="right")
        self.text(f, "The complete content of the file is below. It holds counts only.")
        t = self.tk.Text(f, font=("Consolas", 10))
        t.pack(fill="both", expand=True)
        t.insert("1.0", table(self.result) + "\n\n" + json.dumps(self.result, indent=1))
        t["state"] = "disabled"

    def close(self):
        self.stop = True
        self.root.destroy()


def table(result):
    """Results of the labelled files (TP: sensitive and flagged, FP: harmless but flagged, FN: sensitive
    but missed) and the estimates for all files read."""
    pc = lambda x: "  -  " if x != x else "%3.0f%% " % (100 * x)  # noqa: E731
    out = ["%-32s %4s %4s %4s %4s   %-9s %-7s %-5s %s" % ("", "TP", "FP", "FN", "TN", "precision", "recall", "F1", "false alarms")]
    for d, s in core.summary(result).items():
        out.append("%-32s %4d %4d %4d %4d   %-9s %-7s %-5s %s" % (core.NAMES[d], s["TP"], s["FP"], s["FN"], s["TN"], pc(s["precision"]),
                                                                pc(s["recall"]), pc(s["F1"]), pc(s["false_alarms"])))
    return "\n".join(out)


def selftest(shots=None):
    """Run the whole test on a generated corpus whose labels are known, with the real window."""
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk

    import generate_corpus as g
    tmp = tempfile.mkdtemp(prefix="realfiles_")
    g.generate(5, os.path.join(tmp, "c"), {k: 4 for k in g.CLASSES}, g.LANGS, template_set="unseen")
    with open(os.path.join(tmp, "c", "manifest.json"), encoding="utf-8") as fh:
        truth = {os.path.realpath(os.path.join(tmp, "c", x["path"])): x["class"] for x in json.load(fh)}
    app = App(tk, ttk, filedialog, messagebox)
    app.result_path = os.path.join(tmp, RESULT_NAME)
    app.root.update()
    if shots:
        shots("start")
    app.box.delete(0, "end")
    app.box.insert("end", os.path.join(tmp, "c", "files"))
    app.start_scan()
    while app.files is None:
        app.root.update()
    done = 0
    while len(app.labels) < len(app.files):
        app.root.update()
        if shots and done == 2:
            shots("label")
        cls = truth[app.files[len(app.labels)]["path"]]
        app.label({"C1": core.CREDENTIAL, "C2": core.CREDENTIAL, "C3": core.PERSONAL}.get(cls, core.NO))
        done += 1
        if done == 1:
            app.back()                       # the back button must not count a file twice
    app.root.update()
    if shots:
        shots("result")
    with open(app.result_path, encoding="utf-8") as fh:
        raw = fh.read()
    res = json.loads(raw)
    assert sum(c["files"] for c in res["counts"]) == len(app.files) == res["files_read"] == 72, res
    assert sum(c["files"] for c in res["counts"] if c["label"] != "no") == 36
    # the result may hold numbers and the program's own fixed words, nothing else
    allowed = set(core.DETECTORS) | set(core.GROUPS) | {core.CREDENTIAL, core.PERSONAL, core.NO, core.SCHEMA, "pdf", "office", "text", "data and code"}

    def strings(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if k not in ("flags", "models"):
                    yield from strings(v)
        elif isinstance(x, list):
            for v in x:
                yield from strings(v)
        elif isinstance(x, str):
            yield x
    assert set(strings(res)) <= allowed, set(strings(res)) - allowed
    assert set(res["files_read_by_format"]) <= allowed and set(res["groups"]) == set(core.GROUPS)
    app.root.destroy()
    print(table(res))
    print("selftest passed; PDF reading:", core.can_read_pdf())


def main():
    if "--selftest" in sys.argv:
        try:
            return selftest()
        except BaseException:  # noqa: BLE001  (the built program has no console: the exit code tells the result)
            import traceback
            if sys.stderr:
                traceback.print_exc()
            os._exit(1)
    if sys.platform == "win32":
        try:
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:  # noqa: BLE001
            pass
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk
    App(tk, ttk, filedialog, messagebox).root.mainloop()


if __name__ == "__main__":
    main()
