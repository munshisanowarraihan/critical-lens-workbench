#!/usr/bin/env python3
"""Run every check in the project and report PASS/FAIL.

    python3 tools/check.py          # full run (~30 s)
    python3 tools/check.py --quick  # skip the slower statistical checks

Checks:
  1. every bank in web/ passes the validator (schema + design rules) with 0 errors and 0 warnings
  2. every bank carries the current adaptive engine (web/adaptive.js)
  3. engine unit tests: normal CDF / inverse, ability estimate behaves sensibly
  4. calibration recovers known item difficulties from simulated students
  5. adaptive sessions estimate ability well and move difficulty in the right direction
     (engine on a balanced synthetic bank; each real bank, plus a note on easy-item coverage)
Needs only Python 3 plus Node.js or macOS JavaScriptCore.
"""
import glob, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import calibrate as C            # noqa: E402
import simulate_adaptive as S    # noqa: E402
from validate import engine      # noqa: E402

results = []
skipped = []


def check(name, ok, detail=""):
    results.append(ok)
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  — {detail}" if detail else ""))


def run(args):
    r = subprocess.run([sys.executable] + args, capture_output=True, text=True, cwd=ROOT)
    return r.returncode, r.stdout + r.stderr


def main(quick):
    banks = sorted(glob.glob(os.path.join(ROOT, "web", "critical-lens-*.html")))
    rel = [os.path.relpath(b, ROOT) for b in banks]

    # 1. validator
    for b in rel:
        code, out = run([os.path.join("tools", "validate.py"), b])
        warns = [l.strip() for l in out.splitlines() if l.strip().startswith("⚠")]
        items = next((l.split("items:")[1].split()[0] for l in out.splitlines() if "items:" in l), "?")
        check(f"validate {b}", code == 0 and not warns, f"{items} items, " + ("0 errors, 0 warnings" if code == 0 and not warns else "; ".join(warns[:3]) or "errors"))

    # Exercise the page event handlers with a minimal DOM stub. This checks logic,
    # not browser layout, accessibility, or actual rendering.
    node = shutil.which("node")
    if node:
        workflow = subprocess.run([node, os.path.join("tools", "check_workflow.cjs")] + rel,
                                  capture_output=True, text=True, cwd=ROOT)
        check("student workflow logic (DOM stub)", workflow.returncode == 0,
              workflow.stderr.strip()[:300] if workflow.returncode else "mark, submit, feedback, revision, key, save")
    else:
        print("SKIP  student workflow logic (requires Node.js)"); skipped.append(1)

    # 2. engine sync
    code, out = run([os.path.join("tools", "sync_engine.py"), "--check"])
    check("adaptive engine identical in every bank", code == 0)

    # 3. engine unit tests
    cmd, out_fn = engine()
    js = open(os.path.join(ROOT, "web", "adaptive.js"), encoding="utf-8").read() + """
var f = [];
function near(a, b, tol, msg){ if (Math.abs(a - b) > tol) f.push(msg + ': ' + a + ' vs ' + b); }
near(CLA.Phi(0), 0.5, 1e-7, 'Phi(0)'); near(CLA.Phi(1.959964), 0.975, 1e-6, 'Phi(1.96)');
[0.01, 0.3, 0.5, 0.7, 0.99].forEach(function(p){ near(CLA.Phi(CLA.PhiInv(p)), p, 1e-6, 'Phi(PhiInv(' + p + '))'); });
near(CLA.estimateTheta([]).theta, 0, 1e-9, 'no answers -> prior mean');
var up = CLA.estimateTheta([{b:0,y:1},{b:0.75,y:1},{b:1.5,y:1}]).theta, down = CLA.estimateTheta([{b:0,y:0},{b:-0.75,y:0}]).theta;
if (!(up > 0.5)) f.push('correct answers should raise theta: ' + up);
if (!(down < -0.5)) f.push('wrong answers should lower theta: ' + down);
var allRight = CLA.estimateTheta(Array.from({length: 30}, function(){ return {b: 1.5, y: 1}; }));
if (!isFinite(allRight.theta) || allRight.theta > 6) f.push('all-correct estimate should stay finite (prior): ' + allRight.theta);
[1,2,3,4,5].forEach(function(l, k){ near(CLA.priorB(l), (l - 3) * 0.75, 1e-12, 'priorB(' + l + ')'); });
var cands = [{id:1,b:-1.5},{id:2,b:0},{id:3,b:1.5}], hi = 0, lo = 0;
for (var i = 0; i < 400; i++){ if (CLA.pickNext(cands, 2.0).id === 3) hi++; if (CLA.pickNext(cands, -1.5).id === 1) lo++; }
if (hi < 300) f.push('strong student should mostly get the hardest item: ' + hi + '/400');
if (lo < 300) f.push('weak student should mostly get the easiest item: ' + lo + '/400');
""" + out_fn + "(f.length ? 'FAILED ' + f.join(' | ') : 'OK');"
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as t:
        t.write(js)
    r = subprocess.run(cmd + [t.name], capture_output=True, text=True); os.unlink(t.name)
    check("engine unit tests (Φ, Φ⁻¹, ability estimate, picker)", r.stdout.strip() == "OK", r.stdout.strip()[:300] if r.stdout.strip() != "OK" else "")

    if quick:
        print("(statistical checks skipped: --quick)")
    else:
        # 4. calibration recovery
        bank = os.path.join(ROOT, "web", "critical-lens-12-2.html")
        diffs, _ = C.bank_items(bank)
        b0 = {i: C.PRIOR_B[d] for i, d in diffs.items()}
        data, b_true, th_true = C.simulate(diffs, 200)
        theta, b, hist, n = C.fit(data, b0)
        items = sorted(b)
        rc = C.corr([b[i] for i in items], [b_true[i] for i in items])
        rm = C.rmse([b[i] for i in items], [b_true[i] for i in items])
        rm0 = C.rmse([b0[i] for i in items], [b_true[i] for i in items])
        check("calibration recovers item difficulties (200 simulated students)", rc > 0.95 and rm < rm0 / 2,
              f"corr {rc:.3f}, RMSE {rm:.2f} vs {rm0:.2f} from levels alone")
        tc = C.corr([theta[s] for s in sorted(theta)], [th_true[s] for s in sorted(theta)])
        check("calibration recovers student abilities", tc > 0.9, f"corr {tc:.3f}")
        check("calibration loss decreases", hist[-1] < hist[0], f"{hist[0]:.0f} -> {hist[-1]:.0f}")

        # 5. adaptive sessions
        # 5a. the engine itself, on a synthetic bank with 12 items at every level 1-5:
        #     estimates must be accurate and item difficulty must move up for strong
        #     students and down for weak ones.
        synth = [{"id": i + 1, "diff": i % 5 + 1} for i in range(60)]
        res, _, _ = S.run(None, 20, 150, items=synth)
        sm = {round(s["theta"]): s for s in res["summary"]}
        err = max(s["absErr"] for s in res["summary"])
        order = [sm[t]["bLast"] for t in (-1, 0, 1, 2)]
        ok = err < 0.5 and all(x < y for x, y in zip(order, order[1:])) \
            and sm[2]["bLast"] > sm[2]["bFirst"] and sm[-1]["bLast"] < sm[-1]["bFirst"]
        check("adaptive engine on a balanced synthetic bank (60 items, 20 per session)", ok,
              f"max ability error {err:.2f}; final item b by ability −1/0/+1/+2: " + " / ".join(f"{x:+.2f}" for x in order))
        # 5b. each real bank: estimates accurate, difficulty ordered by ability and rising for
        #     strong students. How far it can fall for weak students depends on how many easy
        #     items the bank has; that is reported as a coverage note, not a failure.
        notes = []
        for b in rel:
            items = C.bank_items(os.path.join(ROOT, b))[0]
            n_items = min(20, len(items) // 2)  # leave room to adapt
            if len(items) < 20:
                print(f"SKIP  adaptive sessions on {b}: only {len(items)} items; adaptivity needs about 20 or more"); skipped.append(1)
                continue
            res, _, _ = S.run(os.path.join(ROOT, b), n_items, 150)
            sm = {round(s["theta"]): s for s in res["summary"]}
            err = max(s["absErr"] for s in res["summary"])
            order = [sm[t]["bLast"] for t in (-1, 0, 1, 2)]
            ok = err < 0.5 and all(x < y for x, y in zip(order, order[1:])) and sm[2]["bLast"] > sm[2]["bFirst"]
            check(f"adaptive sessions on {b} ({n_items} items each)", ok,
                  f"max ability error {err:.2f}; final item b by ability −1/0/+1/+2: " + " / ".join(f"{x:+.2f}" for x in order))
            easy = sum(1 for d in items.values() if d <= 2)
            notes.append(f"{b}: {easy} of {len(items)} items at level 1–2; "
                         f"a student of ability −1 answers {100 * sm[-1]['success']:.0f}% correctly (target 70%)")
        print("\nCoverage notes (not pass/fail; see docs/adaptive-practice.md, Limitations):")
        for n in notes:
            print("  " + n)

    failed = results.count(False)
    print(f"\n{len(results) - failed}/{len(results)} checks passed" + (f", {len(skipped)} skipped" if skipped else ""))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main("--quick" in sys.argv)
