"""Shared access to the Atlas corpus: paper metadata, licenses and the knowledge records written by the
Fig1-Atlas pipeline (c1_parse, k1_read, k2_plots). Every atlas publishes from here, so ids and links agree.

Environment:
  FIG1_ATLAS_CACHE  the shared cache (default /work/zp70/fig1-atlas-cache)
  FIG1_ATLAS_REPO   a checkout of github.com/pengzhangzhi/Fig1-Atlas (default: ../../Fig1-Atlas next to this repo)
"""
import json, os, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CACHE = Path(os.environ.get("FIG1_ATLAS_CACHE", "/work/zp70/fig1-atlas-cache"))
FIG1 = Path(os.environ.get("FIG1_ATLAS_REPO", HERE.parent.parent / "Fig1-Atlas"))
sys.path.insert(0, str(FIG1 / "pipeline"))
from common import load_matched, read_jsonl  # noqa: E402

KEYS = ("iclr26", "icml26", "neurips26")
HF_FIG1 = "https://huggingface.co/datasets/fredzzp/fig1-atlas/resolve/main"


def papers():
    """id -> {id, title, authors, venue, tier, abstract, links, license, img, host, fig1_thumb}"""
    out = {}
    for key in KEYS:
        lic = {r["id"]: r for r in read_jsonl(CACHE / "work" / f"license_{key}.jsonl")}
        proc = {r["id"]: r for r in read_jsonl(CACHE / "work" / f"proc_{key}.jsonl")}
        for p in load_matched(key):
            L, pr, aid = lic.get(p["id"], {}), proc.get(p["id"], {}), p.get("arxiv_id")
            out[p["id"]] = {
                "id": p["id"], "title": p["title"], "authors": p["authors"], "venue": p["venue"], "tier": p["tier"],
                "abstract": p.get("abstract"),
                "links": {"arxiv": f"https://arxiv.org/abs/{aid}" if aid else None,
                          "openreview": f"https://openreview.net/forum?id={p['openreview_id']}",
                          "pdf": pr.get("proc_pdf") or (f"https://arxiv.org/pdf/{aid}" if aid else f"https://openreview.net/pdf?id={p['openreview_id']}")},
                "license": L.get("license"), "img": L.get("img", "none") if L.get("host") else "none", "host": bool(L.get("host")),
            }
    for pid, m in out.items():
        f = FIG1 / "data" / "papers" / pid / "meta.json"
        if f.exists():
            fm = json.loads(f.read_text())
            m["fig1"] = True
            m["fig1_thumb"] = fm.get("thumb_url")
    return out


def knowledge(pid, d="knowledge_v1"):
    p = CACHE / d / f"{pid}.json"
    return json.loads(p.read_text()) if p.exists() else None


def plots(pid, d="plots_v1"):
    p = CACHE / d / f"{pid}.json"
    return json.loads(p.read_text()) if p.exists() else None


def ids(d="knowledge_v1"):
    return sorted(p.stem for p in (CACHE / d).glob("*.json"))


def q(x):
    """a verified quote's text, else None (unverified quotes are never published as the paper's words)"""
    return x["text"] if isinstance(x, dict) and x.get("verified") else None


def write_jsonl(p, rows):
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
