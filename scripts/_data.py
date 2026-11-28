"""Locate the atlas data: local repo checkout first, the website as fallback. Standard library only."""
import json, os, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONF = json.loads((ROOT / "references" / "atlas.json").read_text()) if (ROOT / "references" / "atlas.json").exists() else {}
SITE = os.environ.get("ATLAS_SITE", CONF.get("site", "")).rstrip("/")


def _get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "atlas-skill"}), timeout=60) as r:
        return r.read()


def load_index():
    p = ROOT / "data" / "index.jsonl"
    if p.exists():
        with open(p) as f:
            return [json.loads(l) for l in f if l.strip()]
    return json.loads(_get(f"{SITE}/index.json"))


def load_paper(pid):
    p = ROOT / "data" / "papers" / f"{pid}.json"
    if p.exists():
        return json.loads(p.read_text())
    return json.loads(_get(f"{SITE}/p/{pid}.json"))


def load_taxonomy():
    p = ROOT / "references" / "taxonomy.json"
    if p.exists():
        return json.loads(p.read_text())
    return json.loads(_get(f"{SITE}/taxonomy.json"))
