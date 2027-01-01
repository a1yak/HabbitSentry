#!/usr/bin/env python3
"""Download public documents that serve as ordinary text for the trained detector D5.

    pip install pyarrow huggingface_hub
    HF_HUB_DISABLE_XET=1 python3 thesis/exp1/fetch_background.py --out /tmp/background

Two disjoint parts are written to <out>/train and <out>/test:
  wiki  Wikipedia articles in Lithuanian, Russian and English (dataset wikimedia/wikipedia, dump
        2023-11-01, revision below): 300 + 50 articles per language, the first 20,000 characters each
  code  source, configuration and documentation files of Python packages from PyPI (versions and
        SHA-256 from PyPI are checked); the packages of the two parts are different

All of them are taken as "not sensitive". They are public, so a credential or a personal identifier
is unlikely, but nobody has checked them one by one. Test folders of the packages are skipped,
because they often contain made-up passwords. The documents are not stored in this repository; only
counts computed from them are.
"""

import argparse
import hashlib
import io
import json
import os
import random
import tarfile
import urllib.request

REVISION = "b04c8d1ceb2f5cd4588862100d08de323dccfbaa"
WIKI = {"lt": "20231101.lt/train-00000-of-00001.parquet", "ru": "20231101.ru/train-00000-of-00021.parquet",
        "en": "20231101.en/train-00000-of-00041.parquet"}
GROUPS = {"train": (3, 20, 40, 60, 80, 90), "test": (10, 50)}
PER_GROUP = {"train": 50, "test": 25}
PACKAGES = {"train": ["flask==3.1.0", "rich==13.9.4", "pytest==8.3.4", "sphinx==8.1.3", "black==24.10.0", "httpx==0.28.1"],
            "test": ["click==8.1.8", "jinja2==3.1.5", "tox==4.23.2", "mkdocs==1.6.1"]}
N_CODE = {"train": 500, "test": 100}
EXT = (".py", ".md", ".rst", ".txt", ".toml", ".cfg", ".ini", ".yml", ".yaml", ".json", ".html", ".js", ".css", ".sh")
MAX_CHARS = 20000
SEED = 20270103


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    import pyarrow.parquet as pq
    from huggingface_hub import HfFileSystem
    fs = HfFileSystem()
    r = random.Random(SEED)
    for part in ("train", "test"):
        d = os.path.join(a.out, part)
        os.makedirs(d, exist_ok=True)
        rows = []

        def save(name, text, kind, source):
            text = text[:MAX_CHARS]
            with open(os.path.join(d, name), "w", encoding="utf-8", newline="\n") as f:
                f.write(text)
            rows.append({"file": name, "kind": kind, "source": source, "chars": len(text)})

        for lang, f in sorted(WIKI.items()):
            p = pq.ParquetFile(fs.open("datasets/wikimedia/wikipedia@%s/%s" % (REVISION, f)))
            for g in GROUPS[part]:
                t = p.read_row_group(g, columns=["id", "text"]).to_pylist()
                for x in r.sample(t, PER_GROUP[part]):
                    save("wiki_%s_%s.txt" % (lang, x["id"]), x["text"], "wiki_" + lang, x["id"])
        pool = []
        for spec in PACKAGES[part]:
            n, v = spec.split("==")
            meta = json.load(urllib.request.urlopen("https://pypi.org/pypi/%s/%s/json" % (n, v)))
            s = [u for u in meta["urls"] if u["packagetype"] == "sdist"][0]
            blob = urllib.request.urlopen(s["url"]).read()
            if hashlib.sha256(blob).hexdigest() != s["digests"]["sha256"]:
                raise SystemExit("checksum mismatch: " + spec)
            with tarfile.open(fileobj=io.BytesIO(blob)) as tar:
                for m in tar.getmembers():
                    low = m.name.lower()
                    if m.isfile() and low.endswith(EXT) and "/test" not in low and "test_" not in low and 200 < m.size < 400000:
                        pool.append((spec, m.name, tar.extractfile(m).read().decode("utf-8", "replace")))
        pool.sort(key=lambda x: x[:2])
        for i, (spec, name, text) in enumerate(r.sample(pool, min(N_CODE[part], len(pool)))):
            save("code_%04d%s" % (i, os.path.splitext(name)[1]), text, "code", spec + ":" + name)
        with open(os.path.join(a.out, part + ".json"), "w", encoding="utf-8") as f:
            json.dump(rows, f, ensure_ascii=False, indent=1)
        kinds = {}
        for x in rows:
            kinds[x["kind"]] = kinds.get(x["kind"], 0) + 1
        print(part, kinds, "characters:", sum(x["chars"] for x in rows))


if __name__ == "__main__":
    main()
