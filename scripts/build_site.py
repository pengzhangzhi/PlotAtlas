#!/usr/bin/env python3
"""Assemble the GitHub Pages site into _site/: static files from site/, plus index.json, p/<paper>.json,
taxonomy.json, vectors and llms.txt generated from data/. Standard library only (runs in CI)."""
import json, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / "_site")
if OUT.exists():
    shutil.rmtree(OUT)
shutil.copytree(ROOT / "site", OUT)
(OUT / "p").mkdir()
rows = [json.loads(l) for l in open(ROOT / "data" / "index.jsonl")]
(OUT / "index.json").write_text(json.dumps(rows, ensure_ascii=False, separators=(",", ":")))
for f in (ROOT / "data" / "papers").glob("*.json"):
    shutil.copy(f, OUT / "p" / f.name)
shutil.copy(ROOT / "references" / "taxonomy.json", OUT / "taxonomy.json")
for f in ("vectors.bin", "vectors.json"):
    if (ROOT / "data" / f).exists():
        shutil.copy(ROOT / "data" / f, OUT / f)
llms = (ROOT / "references" / "llms.txt").read_text().replace("{N}", f"{len(rows):,}")
(OUT / "llms.txt").write_text(llms)
(OUT / ".nojekyll").write_text("")
print(f"built {OUT} with {len(rows)} records")
