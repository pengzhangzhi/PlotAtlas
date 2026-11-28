#!/usr/bin/env python3
"""Print the result plots of one or more papers, panel by panel.   python3 scripts/show.py <paper id>[/f3] ... [--json]"""
import argparse, json
from _data import load_paper

FIGS = "https://huggingface.co/datasets/fredzzp/atlas-figures/resolve/main/figs"


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("ids", nargs="+"); ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    for x in a.ids:
        pid, _, fsel = x.partition("/")
        try:
            m = load_paper(pid)
        except Exception as e:
            print(f"== {x}: not found ({e})\n"); continue
        figs = [f for f in m["figures"] if not fsel or fsel.lstrip("f").rstrip("abcdefghij") == str(f["n"])]
        if a.json:
            print(json.dumps(figs, ensure_ascii=False, indent=1)); continue
        print(f"== {m['id']} | {m['venue']} | {m['title']}")
        for f in figs:
            img = f"{FIGS}/{m['id']}/fig{f['n']}.png" if m.get("host") and f.get("crop") else "not hosted (license); see the PDF " + str((m.get("links") or {}).get("pdf"))
            print(f"\n-- Figure {f['n']} ({f.get('layout')}) experiment={f.get('experiment')}\n   image: {img}\n   caption: {(f.get('caption') or '')[:400]}")
            for p in f["panels"]:
                print(f"   [{p.get('label') or '-'}] {', '.join(p.get('message') or [])} | {', '.join(p.get('modifier') or [])} | {', '.join(p.get('chart') or [])} | {p.get('pattern_name')}")
                print(f"       shows: {p.get('takeaway_visual')}")
                if p.get("takeaway_stated_quote"):
                    print(f'       stated: "{p["takeaway_stated_quote"]}"')
                print(f"       x: {(p.get('x') or {}).get('label')} ({(p.get('x') or {}).get('scale')}) | y: {(p.get('y') or {}).get('label')} ({(p.get('y') or {}).get('scale')})")
                print(f"       encoding: {p.get('encoding')}\n       devices: {', '.join(p.get('devices') or [])}\n       data: {p.get('data_requirements')}")
                print(f"       [atlas] spec: {p.get('pattern_spec')}\n       [atlas] critique: {p.get('critique')}\n       template: plotkit.{p.get('plotkit')}")
        print()


if __name__ == "__main__":
    main()
