#!/usr/bin/env python3
"""Append new items to a bank's ITEMS array.

    python3 tools/add_items.py web/critical-lens-12-2.html new-items.js [-o out.html]

new-items.js holds item objects in the bank's schema, separated by commas,
e.g.  /* 32 */{id:32, ...},  /* 33 */{id:33, ...}
Ids must continue the bank's numbering. Without -o the bank is updated in place.
Run tools/validate.py on the result afterwards.
"""
import sys


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    bank, new = argv[0], argv[1]
    out = argv[argv.index("-o") + 1] if "-o" in argv else bank
    html = open(bank, encoding="utf-8").read()
    s = html.index("const ITEMS=[")
    e = html.index("\n];", s)
    body = html[s:e].rstrip()
    if not body.endswith(","):
        body += ","
    add = open(new, encoding="utf-8").read().strip().rstrip(",")
    html = html[:s] + body + "\n\n" + add + html[e:]
    open(out, "w", encoding="utf-8").write(html)
    print("wrote", out)


if __name__ == "__main__":
    main(sys.argv[1:])
