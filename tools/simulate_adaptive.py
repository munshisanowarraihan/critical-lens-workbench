#!/usr/bin/env python3
"""Watch the adaptive picker work: simulated students take a bank adaptively.

    python3 tools/simulate_adaptive.py web/critical-lens-12-2.html [--items 20] [--runs 200]

Runs the real engine (web/adaptive.js) with Node or macOS JavaScriptCore.
Each simulated student has a true ability; their answers follow the probit
Rasch model. Prints one example session per ability level, then averages over
many runs: how close the final estimate gets to the truth, the success rate,
and how item difficulty rises from the first items to the last ones.
"""
import argparse, json, os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from validate import engine  # noqa: E402  (Node or JavaScriptCore)

JS = r"""
var ITEMS = __ITEMS__, IRT = __IRT__, N = __N__, RUNS = __RUNS__, out = __OUT__;
var seed = 12345; function rnd(){ seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; }
function gauss(){ var u = 1 - rnd(), v = rnd(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); }
function bOf(it){ return IRT[it.id] != null ? IRT[it.id] : CLA.priorB(it.diff); }
function session(trueTheta){
  var seen = {}, resp = [], log = [];
  for (var k = 0; k < Math.min(N, ITEMS.length); k++){
    var est = CLA.estimateTheta(resp);
    var open = ITEMS.filter(function(i){ return !seen[i.id]; }).map(function(i){ return {id: i.id, b: bOf(i)}; });
    var pick = CLA.pickNext(open, est.theta, {rng: rnd});
    var y = rnd() < CLA.Phi(trueTheta - pick.b) ? 1 : 0;
    seen[pick.id] = 1; resp.push({b: pick.b, y: y});
    log.push({id: pick.id, b: pick.b, y: y, est: est.theta});
  }
  return {log: log, final: CLA.estimateTheta(resp).theta};
}
var res = {examples: {}, summary: []};
[-1, 0, 1, 2].forEach(function(t){ res.examples[t] = session(t).log; });
[-1, 0, 1, 2].forEach(function(t){
  var err = 0, succ = 0, first = 0, last = 0, q = Math.max(1, Math.floor(N / 4));
  for (var r = 0; r < RUNS; r++){
    var s = session(t), L = s.log;
    err += Math.abs(s.final - t);
    succ += L.reduce(function(a, x){ return a + x.y; }, 0) / L.length;
    first += L.slice(0, q).reduce(function(a, x){ return a + x.b; }, 0) / q;
    last += L.slice(-q).reduce(function(a, x){ return a + x.b; }, 0) / q;
  }
  res.summary.push({theta: t, absErr: err / RUNS, success: succ / RUNS, bFirst: first / RUNS, bLast: last / RUNS});
});
out(JSON.stringify(res));
"""


def bank(path):
    html = open(path, encoding="utf-8").read()
    s = html.index("const ITEMS=["); e = html.index("\n];", s)
    items = [{"id": int(i), "diff": int(d)} for i, d in re.findall(r"\{id:(\d+),title:.*?,diff:(\d)", html[s:e])]
    m = re.search(r"const IRT_B=(\{[^}]*\})", html)
    irt = json.loads(re.sub(r"(\d+):", r'"\1":', m.group(1))) if m else {}
    return items, irt


def run(bank_path, n_items=20, runs=200, items=None):
    """Run simulated adaptive sessions; returns (result dict, number of items, calibrated?).
    Pass items=[{"id":..,"diff":..}, ...] instead of a bank path to test the engine on a synthetic bank."""
    items, irt = (items, {}) if items is not None else bank(bank_path)
    cmd, out = engine()
    eng = open(os.path.join(os.path.dirname(HERE), "web", "adaptive.js"), encoding="utf-8").read()
    js = eng + JS.replace("__ITEMS__", json.dumps(items)).replace("__IRT__", json.dumps(irt)) \
        .replace("__N__", str(n_items)).replace("__RUNS__", str(runs)).replace("__OUT__", out)
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as f:
        f.write(js)
    r = subprocess.run(cmd + [f.name], capture_output=True, text=True); os.unlink(f.name)
    if r.returncode:
        raise RuntimeError(r.stderr)
    return json.loads(r.stdout.strip().splitlines()[-1]), len(items), bool(irt)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("bank"); ap.add_argument("--items", type=int, default=20); ap.add_argument("--runs", type=int, default=200)
    a = ap.parse_args()
    res, n, calibrated = run(a.bank, a.items, a.runs)
    src = "calibrated difficulties (IRT_B)" if calibrated else "item levels 1–5 (b = (level − 3) × 0.75)"
    print(f"{a.bank}: {n} items, difficulties from {src}\n")
    print("Example session, student with true ability +1  (b = item difficulty, ✓/✗ = answer, est = ability estimate before the item)")
    for k, x in enumerate(res["examples"]["1"]):
        print(f"  {k+1:2d}. item {x['id']:3d}  b={x['b']:+.2f}  {'✓' if x['y'] else '✗'}  est={x['est']:+.2f}")
    print(f"\nAverages over {a.runs} simulated sessions of {a.items} items:")
    print("  true ability   final estimate error   success rate   mean b, first quarter -> last quarter")
    for s in res["summary"]:
        print(f"  {s['theta']:+12.0f}   {s['absErr']:20.2f}   {100*s['success']:11.0f}%   {s['bFirst']:+.2f} -> {s['bLast']:+.2f}")


if __name__ == "__main__":
    main()
