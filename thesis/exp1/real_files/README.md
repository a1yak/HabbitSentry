# Test on your own files

Optional: no result of the experiment depends on this test.

This program shows how well the detectors of Experiment 1 work on real files. You label up to 100 of
your files; the program compares your answers with the detectors.

## Steps (Windows, no Python needed)

1. Open the [latest run of "real-files-test"](https://github.com/a1yak/HabbitSentry/actions/workflows/real-files-test.yml),
   sign in to GitHub, click the newest run with a green tick and download **HabbitSentry-real-files-test**
   at the bottom of the page. Unpack the zip file.
2. Double-click `HabbitSentry-real-files-test.exe`. If Windows shows a blue warning, click **More info**,
   then **Run anyway** (the program is not signed).
3. Keep the folders Desktop, Documents and Downloads, or add others with ordinary files (studies, work,
   bills, notes). Click **Start** and wait up to five minutes.
4. For each file press **1** (password), **2** (personal number), **3** (no) or **4** (not sure). Judge what
   you see in the text. Long files: scroll through, or click **Open file**. **Back** corrects the last answer.
5. At the end click **Show in folder** and send `HabbitSentry_real_files_result.json`.

Label as many as you can. 100 files take about 30-45 minutes. If you stop earlier, the files labelled so
far still count, but starting the program again begins a new sample.

With Python instead: `pip install pypdf`, then `python thesis/exp1/real_files/app.py` from the repository folder.

## What leaves the computer

Only the result file, and only when you send it. It holds counts, for example "3 Word files without a
password were flagged by detector D3". It has no file names, folders or contents; the last screen shows
all of it. The program has no network code. Files that exist only in OneDrive are skipped.

## For the analysis

```bash
python3 thesis/exp1/real_files/analyse_real.py HabbitSentry_real_files_result.json --out thesis/exp1/outputs/real
```

- Formats: text, Markdown, CSV, JSON, configuration and code files, .docx, .xlsx, .odt, .ods and PDF with text
  (first 20 pages). Scanned PDFs, pictures and the old .doc/.xls formats are not read.
- Sampling: 50 files that a content detector flagged, 20 that only the keyword detectors flagged and 30 that
  nobody flagged, shown in random order without the detectors' answers. `core.py` explains the weights.
- Detectors: D0, D1, D3, D3f (the filtered D3 of the app), D5 and D5b. Presidio, GLiNER and the language model
  need large downloads and are not part of this test.
- Limits: one person's files, labelled by the author of the thesis, and a secret deep inside a long file can be
  overlooked. Recall rests on the few sensitive files that no detector found, so its interval is wide.
