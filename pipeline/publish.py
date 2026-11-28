"""Publish PlotAtlas from the shared records (Fig1-Atlas pipeline: c1_parse -> k1_read -> k2_plots).

  python pipeline/publish.py [--plot-dir plots_v1] [--upload]
  -> data/index.jsonl (one line per data-plot panel), data/papers/<paper>.json, references/taxonomy.json,
     site/patterns.json (the plotkit templates), and with --upload the hosted figure crops to the
     Hugging Face dataset fredzzp/atlas-figures (figs/<paper>/fig<n>.png|.webp, openly licensed papers only).
"""
import argparse, ast, json, re, shutil, sys
from pathlib import Path
from corpus import papers, knowledge, plots, ids, q, write_jsonl, CACHE, FIG1

ROOT = Path(__file__).resolve().parent.parent
TAX = "plot.v1.json"
HF_REPO = "fredzzp/atlas-figures"
sys.path.insert(0, str(ROOT / "plotkit"))
from plotkit import MESSAGE_TO_FUNCTION  # noqa: E402


def embed_text(r):
    """the plot's message and form, not its topic"""
    return " ".join([r.get("pattern_name") or "", r.get("spec") or "", " ".join(r.get("message") or [])])


def patterns():
    """one entry per plotkit function: docstring, the messages it serves, and its gallery example code"""
    src = (ROOT / "plotkit" / "plotkit.py").read_text()
    tree = ast.parse(src)
    gal = (ROOT / "plotkit" / "gallery.py").read_text()
    ex = {m.group(1): m.group(2).strip() for m in re.finditer(r'D\["(\w+)"\] = lambda: (.*?)(?=\n    (?:D\[|[a-z]+ = |return D))', gal, re.S)}
    out = []
    for n in tree.body:
        if isinstance(n, ast.FunctionDef) and not n.name.startswith("_") and n.name != "style":
            msgs = [k for k, v in MESSAGE_TO_FUNCTION.items() if v == n.name]
            code = ex.get(n.name, "")
            call = ""
            k = code.find(f"pk.{n.name}(")
            if k >= 0:                      # keep the call's column arguments, replace the inline example data with df
                i, depth = k + len(f"pk.{n.name}("), 0
                for j in range(i, len(code)):
                    ch = code[j]
                    if ch in "{[(":
                        depth += 1
                    elif ch in "}])":
                        depth -= 1
                    elif ch == "," and depth == 0:
                        call = f"pk.{n.name}(df, " + re.sub(r"\s+", " ", code[j + 1:]).strip()
                        break
            code = ("import plotkit as pk\npk.style()\n# df: a table (pandas DataFrame or dict of lists) with the columns named below\n"
                    + (("fig = " if n.name == "consistency_grid" else "ax = ") + call if call else "") + "\n"
                    + ("fig" if n.name == "consistency_grid" else "ax.figure") + '.savefig("figure.pdf")')
            out.append({"fn": n.name, "doc": (ast.get_docstring(n) or "").split("\n")[0], "messages": msgs,
                        "signature": f"{n.name}({', '.join(a.arg for a in n.args.args)})", "example": code})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--know-dir", default="knowledge_v1")
    ap.add_argument("--plot-dir", default="plots_v1")
    ap.add_argument("--upload", action="store_true")
    a = ap.parse_args()
    P = papers()
    tax = json.loads((FIG1 / "pipeline" / "taxonomy" / TAX).read_text())
    msg = tax["axes"]["message"]["labels"]
    rows, out, upload = [], ROOT / "data" / "papers", []
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    for pid in ids(a.plot_dir):
        d = plots(pid, a.plot_dir)
        if not d or "figures" not in d:
            continue
        m = P[pid]
        c = json.loads((CACHE / "corpus" / f"{pid}.json").read_text())
        cfig = {f["n"]: f for f in c["figures"]}
        k = knowledge(pid, a.know_dir) or {}
        figs = []
        for f in sorted(d["figures"], key=lambda f: f["n"]):
            if not f.get("is_data_figure"):
                continue
            cf = cfig.get(f["n"], {})
            crop = cf.get("crop")
            if m["host"] and crop:
                upload.append((pid, f["n"]))
            panels = []
            for p in f.get("panels", []):
                p = dict(p); p["takeaway_stated_quote"] = q(p.get("takeaway_stated_quote"))
                p["label"] = (p.get("label") or "").strip("() ").lower()
                p["message"] = [x for x in (p.get("message") or []) if x][:2]
                p["plotkit"] = MESSAGE_TO_FUNCTION.get((p["message"] or [""])[0])
                panels.append(p)
                rows.append({"id": f"{pid}/f{f['n']}{p['label']}", "paper": pid, "fig": f["n"], "panel": p["label"], "anchor": f"f{f['n']}{p['label']}",
                             "title": m["title"], "venue": m["venue"], "tier": m["tier"], "message": p["message"],
                             "family": sorted({msg[x]["family"] for x in p["message"] if x in msg}), "modifier": p.get("modifier") or [],
                             "chart": p.get("chart") or [], "devices": p.get("devices") or [], "pattern_name": p.get("pattern_name"),
                             "takeaway": p.get("takeaway_visual"), "spec": p.get("pattern_spec"), "x": (p.get("x") or {}).get("label"),
                             "y": (p.get("y") or {}).get("label"), "encoding": p.get("encoding"), "data": p.get("data_requirements"),
                             "experiment": f.get("experiment"), "plotkit": p["plotkit"], "img": bool(m["host"] and crop),
                             "noimg": "" if (m["host"] and crop) else " [no image: license]",
                             "ar": round(crop[0] / crop[1], 2) if crop else None})
            figs.append({"n": f["n"], "layout": f.get("layout"), "experiment": f.get("experiment"), "crop": bool(crop),
                         "caption": re.sub(r"^\s*(?:Figure|Fig\.?)\s*\d+\s*[:.|]?\s*", "", cf.get("caption") or ""),
                         "page": cf.get("page"), "panels": panels})
        rec = {k_: m.get(k_) for k_ in ("id", "title", "authors", "venue", "tier", "links", "fig1", "host", "img")}
        rec.update(figures=figs, n_experiments=len(k.get("experiments", [])), n_panels=sum(len(f["panels"]) for f in figs),
                   annotation={"model": d["_meta"].get("model"), "taxonomy": d["_meta"].get("taxonomy"), "date": d["_meta"].get("date")})
        (out / f"{pid}.json").write_text(json.dumps(rec, ensure_ascii=False))
    write_jsonl(ROOT / "data" / "index.jsonl", rows)
    tax["axes"]["family"] = {"title": "Message family", "q": "Which group of messages", "multi": 2,
                             "labels": {k_: {"name": v} for k_, v in tax["families"].items()}}
    tax["axes"]["venue"] = {"title": "Venue", "q": "Where the paper was accepted", "multi": 1, "labels": {v: {"name": v} for v in sorted({r["venue"] for r in rows})}}
    (ROOT / "references").mkdir(exist_ok=True)
    (ROOT / "references" / "taxonomy.json").write_text(json.dumps(tax, ensure_ascii=False, indent=1))
    pats = patterns()
    (ROOT / "site" / "patterns.json").write_text(json.dumps(pats, ensure_ascii=False, indent=1))
    (ROOT / "references" / "patterns.json").write_text(json.dumps(pats, ensure_ascii=False, indent=1))
    print(f"published {len(rows)} panels from {len(set(r['paper'] for r in rows))} papers; {sum(r['img'] for r in rows)} with images; {len(pats)} templates")
    if a.upload:
        from huggingface_hub import HfApi
        stage = CACHE / "hf_figs_stage"
        if stage.exists():
            shutil.rmtree(stage)
        for pid, n in upload:
            dst = stage / "figs" / pid; dst.mkdir(parents=True, exist_ok=True)
            for ext in ("png", "webp"):
                shutil.copy(CACHE / "corpus_figs" / pid / f"fig{n}.{ext}", dst / f"fig{n}.{ext}")
        (stage / "README.md").write_text((ROOT / "pipeline" / "hf_README.md").read_text())
        api = HfApi(); api.create_repo(HF_REPO, repo_type="dataset", exist_ok=True)
        api.upload_folder(repo_id=HF_REPO, repo_type="dataset", folder_path=str(stage), commit_message=f"{len(upload)} figures")
        print("uploaded", len(upload), "figures to", HF_REPO)


if __name__ == "__main__":
    main()
