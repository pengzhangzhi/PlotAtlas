"""Write references/taxonomy.md: every axis and label with definition, decision rules, count and examples from the data.
Usage: python pipeline/taxonomy_md.py <primary axis> <title> <example formatter key>"""
import json, sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
conf = json.loads((ROOT / "references" / "atlas.json").read_text())
tax = json.loads((ROOT / "references" / "taxonomy.json").read_text())
rows = [json.loads(l) for l in open(ROOT / "data" / "index.jsonl")]
primary, title = sys.argv[1], sys.argv[2]
site = conf["site"]
DETAIL = {"StoryAtlas": "story.html?id={paper}", "ExperimentAtlas": "experiment.html?id={paper}#{eid}", "PlotAtlas": "plot.html?id={paper}#{anchor}"}[ROOT.name]
EX = {"StoryAtlas": lambda r: f"seems: {r['seems']} really: {r['really']}",
      "ExperimentAtlas": lambda r: r["question"],
      "PlotAtlas": lambda r: r["takeaway"]}[ROOT.name]
vals = lambda r, ax: [r.get(ax)] if isinstance(r.get(ax), str) else (r.get(ax) or [])
out = [f"# {title}", "", f"Taxonomy version {tax.get('version')}. Source: {tax.get('source')}.", "",
       f"Counts are over the current {len(rows):,} {conf['unit_plural']}. Labels are multi-label where noted; the first label is primary.", ""]
if tax.get("changes_from_v0"):
    out += ["## How it changed from the literature-only draft (v0)", ""] + [f"- {c}" for c in tax["changes_from_v0"]] + [""]
for ax in [primary] + [a for a in tax["axes"] if a != primary and a not in ("venue", "family")]:
    A = tax["axes"][ax]
    c = Counter(v for r in rows for v in vals(r, ax)[:1 if ax == primary else 99])
    out += [f"## {A.get('title', ax)} (`{ax}`)", "", A.get("q", ""), ""]
    fams = tax.get("families") if ax == primary else None
    groups = {}
    for k, L in A["labels"].items():
        groups.setdefault((L.get("family") if isinstance(L, dict) else None) if fams else None, []).append((k, L))
    for fam, items in groups.items():
        if fam:
            out += [f"### {fams.get(fam, fam)}", ""]
        for k, L in items:
            L = L if isinstance(L, dict) else {"def": L}
            out.append(f"**{L.get('name', k)}** (`{k}`, {c.get(k, 0)}). {L.get('def', '')}")
            if L.get("include_if"):
                out.append(f"  Use if: {L['include_if']} Not if: {L.get('exclude_if', '')}")
            if ax == primary:
                ex = [r for r in rows if vals(r, ax)[:1] == [k]]
                ex.sort(key=lambda r: {"oral": 0, "spotlight": 1}.get(r.get("tier"), 2))
                for r in ex[:2]:
                    url = site + "/" + DETAIL.format(**{**r, "paper": r.get("paper", r["id"])})
                    out.append(f"  - [{r['title']}]({url}) ({r['venue']}): {EX(r)}")
            out.append("")
    other = [(k, n) for k, n in c.items() if k not in A["labels"]]
    if other:
        out += [f"Labels outside the taxonomy (\"other\"): " + ", ".join(f"{k} ({n})" for k, n in other), ""]
(ROOT / "references" / "taxonomy.md").write_text("\n".join(out))
print("wrote", ROOT / "references" / "taxonomy.md", len(out), "lines")
