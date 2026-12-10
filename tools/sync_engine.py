#!/usr/bin/env python3
"""Copy the adaptive engine (web/adaptive.js) into every bank page.

    python3 tools/sync_engine.py            # all web/critical-lens-*.html
    python3 tools/sync_engine.py web/x.html # specific banks
    python3 tools/sync_engine.py --check    # exit 1 if any bank is out of date

Bank pages stay single-file (they open by double-click, offline). The engine
lives between /*<adaptive-engine>*/ and /*</adaptive-engine>*/ in both
web/adaptive.js and each bank; this script keeps the copies identical.
"""
import glob, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
START, END = "/*<adaptive-engine>*/", "/*</adaptive-engine>*/"


def block(text):
    s, e = text.find(START), text.find(END)
    return None if s < 0 or e < 0 else text[s:e + len(END)]


def main(args):
    check = "--check" in args
    paths = [a for a in args if not a.startswith("--")] or sorted(glob.glob(os.path.join(ROOT, "web", "critical-lens-*.html")))
    engine = block(open(os.path.join(ROOT, "web", "adaptive.js"), encoding="utf-8").read())
    stale = []
    for p in paths:
        html = open(p, encoding="utf-8").read()
        cur = block(html)
        if cur is None:
            print(f"✗ {p}: no {START} marker (copy a current bank page as your template)")
            stale.append(p); continue
        if cur == engine:
            print(f"✓ {p}: engine up to date"); continue
        if check:
            print(f"✗ {p}: engine out of date"); stale.append(p); continue
        open(p, "w", encoding="utf-8").write(html.replace(cur, engine))
        print(f"↻ {p}: engine updated")
    sys.exit(1 if stale else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
