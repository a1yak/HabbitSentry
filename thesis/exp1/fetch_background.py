#!/usr/bin/env python3
"""Download public documents that serve as ordinary text for the trained detector D5.

    pip install pyarrow huggingface_hub
    HF_HUB_DISABLE_XET=1 python3 thesis/exp1/fetch_background.py --out /tmp/background

Three disjoint parts are written to <out>/train, <out>/train2 and <out>/test:
  wiki  Wikipedia articles in Lithuanian, Russian and English (dataset wikimedia/wikipedia, dump
        2023-11-01, revision below): 300 + 50 articles per language, the first 20,000 characters each
  code  source, configuration and documentation files of Python packages from PyPI (versions and
        SHA-256 from PyPI are checked); the packages of the three parts are different
Part train2 is for D5b only. It was added after a test on other technical documents had shown that D5b
took names with digits (EventEmitter3, BSD-3-Clause) for passwords: 2,000 more files, from twenty
Python packages and ten JavaScript packages (npm), no articles.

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
            "train2": ["django==5.1.4", "sqlalchemy==2.0.36", "celery==5.4.0", "scrapy==2.12.0", "fastapi==0.115.6", "pandas==2.2.3",
                       "matplotlib==3.10.0", "scikit-learn==1.6.0", "networkx==3.4.2", "pillow==11.0.0", "paramiko==3.5.0",
                       "ansible-core==2.18.1", "poetry==1.8.5", "twisted==24.11.0", "aiohttp==3.11.11", "pygments==2.18.0",
                       "docutils==0.21.2", "boto3==1.35.90", "jupyterlab==4.3.4", "pyyaml==6.0.2"],
            "test": ["click==8.1.8", "jinja2==3.1.5", "tox==4.23.2", "mkdocs==1.6.1"]}
NPM = {"train2": ["express==4.21.2", "axios==1.7.9", "webpack==5.97.1", "eslint==9.17.0", "vue==3.5.13", "moment==2.30.1",
                  "prettier==3.4.2", "chart.js==4.4.7", "socket.io==4.8.1", "mongoose==8.9.2"]}
N_CODE = {"train": 500, "train2": 2000, "test": 100}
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
    for part in ("train", "test", "train2"):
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
            for g in GROUPS.get(part, ()):
                t = p.read_row_group(g, columns=["id", "text"]).to_pylist()
                for x in r.sample(t, PER_GROUP[part]):
                    save("wiki_%s_%s.txt" % (lang, x["id"]), x["text"], "wiki_" + lang, x["id"])
        pool = []
        for spec in PACKAGES[part] + NPM.get(part, []):
            n, v = spec.split("==")
            if spec in NPM.get(part, []):
                dist = json.load(urllib.request.urlopen("https://registry.npmjs.org/%s/%s" % (n, v)))["dist"]
                url, algo, want = dist["tarball"], "sha1", dist["shasum"]
            else:
                meta = json.load(urllib.request.urlopen("https://pypi.org/pypi/%s/%s/json" % (n, v)))
                u = [u for u in meta["urls"] if u["packagetype"] == "sdist"][0]
                url, algo, want = u["url"], "sha256", u["digests"]["sha256"]
            blob = urllib.request.urlopen(url).read()
            if hashlib.new(algo, blob).hexdigest() != want:
                raise SystemExit("checksum mismatch: " + spec)
            with tarfile.open(fileobj=io.BytesIO(blob)) as tar:
                found = []
                for m in tar.getmembers():
                    low = m.name.lower()
                    if m.isfile() and low.endswith(EXT) and "/test" not in low and "test_" not in low and 200 < m.size < 400000:
                        found.append((spec, m.name, tar.extractfile(m).read().decode("utf-8", "replace")))
                # a few very large packages must not crowd out the others
                pool += r.sample(found, 100) if part == "train2" and len(found) > 100 else found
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
