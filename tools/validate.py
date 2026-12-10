#!/usr/bin/env python3
"""Validate a Critical Lens item bank from the command line.

    python3 tools/validate.py web/critical-lens-12-2.html [more.html ...]

Uses Node.js if installed, otherwise the JavaScriptCore shell that ships with
macOS. Runs the same checks as tools/validate-core.js (and ?validate=1 in a
browser). Exit status 0 = no errors in any bank.
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
JSC = "/System/Library/Frameworks/JavaScriptCore.framework/Versions/Current/Helpers/jsc"


def engine():
    node = shutil.which("node")
    if node:
        return [node], "console.log"
    if os.path.exists(JSC):
        return [JSC], "print"
    sys.exit("No JavaScript engine found. Install Node.js, or open the bank with ?validate=1 in a browser.")


def extract(html_path):
    html = open(html_path, encoding="utf-8").read()
    s = html.find("<script>")
    i = html.find("const ITEMS=[", s)
    e = html.find("\n];", i)
    if min(s, i, e) < 0:
        raise ValueError("could not find <script> ... const ITEMS=[ ... \\n]; in " + html_path)
    f = html.find("(function(){", s)
    start = f + len("(function(){") if 0 <= f < i else s + len("<script>")
    return html[start:e + 3]


def main(paths):
    if not paths:
        sys.exit(__doc__)
    cmd, out = engine()
    core = open(os.path.join(HERE, "validate-core.js"), encoding="utf-8").read()
    failed = False
    for p in paths:
        try:
            items = extract(p)
        except ValueError as err:
            print("✗", err); failed = True; continue
        js = (
            ("var console={log:function(){}};" if out == "print" else "") + "var document={querySelector:function(){return null}};"
            "var window={};var localStorage={getItem:function(){return null},setItem:function(){}};\n"
            + core + "\n" + items + "\n"
            + "var __r=validateBank(ITEMS,typeof LO!=='undefined'?LO:{}," + repr(p) + ");"
            + out + "(__r.report);" + out + "(__r.ok?'RESULT: VALID':'RESULT: INVALID');"
        )
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as t:
            t.write(js)
        r = subprocess.run(cmd + [t.name], capture_output=True, text=True)
        os.unlink(t.name)
        print(r.stdout.rstrip())
        html = open(p, encoding="utf-8").read()
        eng = os.path.join(os.path.dirname(HERE), "web", "adaptive.js")
        a, b = "/*<adaptive-engine>*/", "/*</adaptive-engine>*/"
        if a in html and os.path.exists(eng):
            src = open(eng, encoding="utf-8").read()
            if html[html.find(a):html.find(b)] != src[src.find(a):src.find(b)]:
                print("  ⚠ adaptive engine differs from web/adaptive.js — run: python3 tools/sync_engine.py")
        if r.returncode or "RESULT: VALID" not in r.stdout:
            if r.stderr:
                print(r.stderr.rstrip())
            failed = True
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
