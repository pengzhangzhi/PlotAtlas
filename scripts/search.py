#!/usr/bin/env python3
"""Search the atlas index and print a compact shortlist, one line per hit.

Filters are the taxonomy axes (see --list); --q ranks by keyword relevance (BM25) over the record's text.
Several values for one axis mean "any of"; different axes must all match.

  python3 scripts/search.py --list                       # axes, labels and counts
  python3 scripts/search.py --<axis> label1,label2 --q "words" --limit 20
  python3 scripts/search.py --q "words"                   # keyword search over everything
"""
import argparse, math, re, sys
from collections import Counter
from _data import load_index, load_taxonomy, CONF

tok = lambda s: re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)*", (s or "").lower())
STOP = set("a an the of for and or to in on with via by from is are we our it its that this as at be".split())


class _Row(dict):
    def __missing__(self, k):
        return ""


def text(r):
    return " ".join(str(r.get(f) or "") if not isinstance(r.get(f), list) else " ".join(map(str, r[f])) for f in CONF["search_fields"])


def main():
    tax = load_taxonomy()
    axes = CONF["facets"]
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for ax in axes:
        ap.add_argument(f"--{ax}", default="", help=f"comma-separated {ax} labels (see --list)")
    ap.add_argument("--q", default="", help="keywords; ranks by relevance")
    ap.add_argument("--limit", type=int, default=25)
    ap.add_argument("--list", action="store_true", help="print every axis with its labels, definitions and counts")
    a = ap.parse_args()
    idx = load_index()
    if a.list:
        for ax in axes:
            c = Counter(v for r in idx for v in ([r.get(ax)] if isinstance(r.get(ax), str) else r.get(ax) or []))
            t = tax["axes"].get(ax, {})
            print(f"## {ax}: {t.get('q', '')}")
            labels = t.get("labels") or {k: {} for k in c}
            for k, d in labels.items():
                print(f"  {k} ({c.get(k, 0)}): {d.get('def', '') if isinstance(d, dict) else d}")
            print()
        return
    want = {ax: {x.strip() for x in getattr(a, ax).split(",") if x.strip()} for ax in axes}
    for ax, vals in want.items():
        known = set(tax["axes"].get(ax, {}).get("labels", {})) or {v for r in idx for v in ([r.get(ax)] if isinstance(r.get(ax), str) else r.get(ax) or [])}
        bad = vals - known
        if bad:
            sys.exit(f"unknown {ax} label(s) {sorted(bad)}; run --list")
    vals = lambda r, ax: set([r.get(ax)] if isinstance(r.get(ax), str) else r.get(ax) or [])
    rows = [r for r in idx if all(not w or vals(r, ax) & w for ax, w in want.items())]
    qs = [w for w in tok(a.q) if w not in STOP]
    if qs:
        docs = [tok(text(r)) for r in rows]
        N, avg = len(docs), sum(map(len, docs)) / max(len(docs), 1)
        df = Counter(w for d in docs for w in set(d))
        sc = []
        for r, d in zip(rows, docs):
            c = Counter(d); s = 0.0
            for w in qs:
                f = c.get(w, 0) + 0.5 * sum(v for k, v in c.items() if k != w and len(w) > 3 and k.startswith(w))
                if f:
                    idf = math.log(1 + (N - df.get(w, 0) + 0.5) / (df.get(w, 0) + 0.5))
                    s += idf * f * 2.2 / (f + 1.2 * (0.25 + 0.75 * len(d) / avg))
            sc.append((s, r))
        rows = [r for s, r in sorted(sc, key=lambda t: -t[0]) if s > 0]
    else:
        rows.sort(key=lambda r: {"oral": 0, "spotlight": 1}.get(r.get("tier"), 2))
    print(f"# {len(rows)} hits of {len(idx)} {CONF['unit_plural']}, showing {min(len(rows), a.limit)}")
    for r in rows[:a.limit]:
        print(CONF["line"].format_map(_Row({k: (", ".join(map(str, v)) if isinstance(v, list) else v) for k, v in r.items()})))


if __name__ == "__main__":
    main()
