#!/usr/bin/env python3
"""Calibrate item difficulties from class data with a probit Rasch model.

    python3 tools/calibrate.py web/critical-lens-12-2.html answers/*.csv            # estimate, print report
    python3 tools/calibrate.py web/critical-lens-12-2.html answers/*.csv --write    # also store difficulties in the bank
    python3 tools/calibrate.py web/critical-lens-12-2.html --simulate 200           # self-test on simulated students

Input CSVs are the files students download from a bank ("Download my answers (CSV)"):
columns student,item,correct (others ignored). Several files, or one merged file, both work.

Model (from devanshan/raschmodelgradientdescent, Team Critical Lens):
    P(correct) = Phi(theta_s - b_i)
MAP estimate of every theta_s and b_i by gradient descent on
    L = -sum log Phi(y'(theta_s - b_i)) + sum theta_s^2 / 2 + sum (b_i - b0_i)^2 / (2 * PRIOR_B_SD^2)
where y' = +1 / -1 and b0_i comes from the item's 1–5 level: (level - 3) * 0.75. The prior keeps
items with few answers near their authored difficulty and fixes the scale of the model.
--write stores the estimates as `const IRT_B={...}` in the bank; the adaptive engine then uses them.
Standard library only.
"""
import argparse, csv, math, random, re, sys
from datetime import date

LEVEL_STEP = 0.75  # must match web/adaptive.js
PRIOR_B = {lvl: (lvl - 3) * LEVEL_STEP for lvl in range(1, 6)}  # level 1..5 -> -1.5 .. +1.5
PRIOR_B_SD = 1.0


def Phi(z):
    return 0.5 * math.erfc(-z / math.sqrt(2))


def mills(z):  # phi(z) / Phi(z), stable for very negative z
    if z < -8:
        return -z + 1 / -z
    return math.exp(-0.5 * z * z) / math.sqrt(2 * math.pi) / max(Phi(z), 1e-300)


def bank_items(path):
    html = open(path, encoding="utf-8").read()
    s = html.index("const ITEMS=[")
    e = html.index("\n];", s)
    found = re.findall(r"\{id:(\d+),title:.*?,diff:(\d)", html[s:e])
    return {int(i): int(d) for i, d in found}, html


def read_answers(paths):
    data = []
    for p in paths:
        with open(p, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                try:
                    data.append((row["student"].strip(), int(row["item"]), 1 if str(row["correct"]).strip() in ("1", "true", "True") else 0))
                except (KeyError, ValueError):
                    continue
    return data


def fit(data, b0, iters=3000, lr=0.5, tol=1e-6):
    """Gradient descent (preconditioned by each parameter's answer count) on the MAP loss."""
    students = sorted({s for s, _, _ in data})
    items = sorted(b0)
    si = {s: k for k, s in enumerate(students)}
    theta = [0.0] * len(students)
    b = [b0[i] for i in items]
    ii = {i: k for k, i in enumerate(items)}
    obs = [(si[s], ii[i], 1 if y else -1) for s, i, y in data if i in ii]
    n_s = [1.0] * len(students); n_i = [1.0 / PRIOR_B_SD ** 2] * len(items)
    for s, i, _ in obs:
        n_s[s] += 1; n_i[i] += 1
    history = []
    for it in range(iters):
        g_t = [t for t in theta]                                    # d/dtheta of theta^2/2
        g_b = [(b[k] - b0[items[k]]) / PRIOR_B_SD ** 2 for k in range(len(items))]
        loss = sum(t * t for t in theta) / 2 + sum((b[k] - b0[items[k]]) ** 2 for k in range(len(items))) / (2 * PRIOR_B_SD ** 2)
        for s, i, y in obs:
            z = y * (theta[s] - b[i])
            l = mills(z)
            g_t[s] -= y * l
            g_b[i] += y * l
            loss -= math.log(max(Phi(z), 1e-300))
        history.append(loss)
        step = 0.0
        for k in range(len(theta)):
            d = lr * g_t[k] / n_s[k]; theta[k] -= d; step = max(step, abs(d))
        for k in range(len(b)):
            d = lr * g_b[k] / n_i[k]; b[k] -= d; step = max(step, abs(d))
        if step < tol:
            break
    return dict(zip(students, theta)), dict(zip(items, b)), history, len(obs)


def corr(x, y):
    mx, my = sum(x) / len(x), sum(y) / len(y)
    sxy = sum((a - mx) * (c - my) for a, c in zip(x, y))
    return sxy / math.sqrt(sum((a - mx) ** 2 for a in x) * sum((c - my) ** 2 for c in y))


def rmse(x, y):
    return math.sqrt(sum((a - c) ** 2 for a, c in zip(x, y)) / len(x))


def simulate(diffs, n_students, seed=7, share=0.6):
    rnd = random.Random(seed)
    b_true = {i: PRIOR_B[d] + rnd.gauss(0, 0.5) for i, d in diffs.items()}
    th_true = {f"sim{k}": rnd.gauss(0, 1) for k in range(n_students)}
    data = []
    for s, t in th_true.items():
        for i in diffs:
            if rnd.random() < share:
                data.append((s, i, 1 if rnd.random() < Phi(t - b_true[i]) else 0))
    return data, b_true, th_true


def write_bank(path, html, b, n_students, n_obs):
    line = ("const IRT_B={" + ",".join(f"{i}:{v:.2f}" for i, v in sorted(b.items())) + "};"
            f" /* item difficulties calibrated by tools/calibrate.py on {date.today()} from {n_obs} answers by {n_students} students */")
    html = re.sub(r"\nconst IRT_B=\{[^\n]*", "", html)
    m = re.search(r"const SECTION='[^']*';[^\n]*", html)
    if not m:
        sys.exit("bank has no `const SECTION=` line; copy a current bank page as your template")
    html = html[:m.end()] + "\n" + line + html[m.end():]
    open(path, "w", encoding="utf-8").write(html)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("bank")
    ap.add_argument("answers", nargs="*")
    ap.add_argument("--write", action="store_true", help="store calibrated difficulties in the bank (IRT_B)")
    ap.add_argument("--simulate", type=int, metavar="N", help="self-test: simulate N students, fit, compare to truth")
    a = ap.parse_args()
    diffs, html = bank_items(a.bank)
    b0 = {i: PRIOR_B[d] for i, d in diffs.items()}

    if a.simulate:
        data, b_true, th_true = simulate(diffs, a.simulate)
        theta, b, hist, n = fit(data, b0)
        items = sorted(b)
        print(f"simulated {a.simulate} students, {len(items)} items, {n} answers (each student answers ~60% of items)")
        print(f"loss: {hist[0]:.1f} -> {hist[-1]:.1f} in {len(hist)} gradient steps")
        print(f"item difficulty  b: corr(estimate, truth) = {corr([b[i] for i in items], [b_true[i] for i in items]):.3f}   "
              f"RMSE = {rmse([b[i] for i in items], [b_true[i] for i in items]):.3f}   "
              f"(author rating alone: RMSE = {rmse([b0[i] for i in items], [b_true[i] for i in items]):.3f})")
        ss = sorted(theta)
        print(f"student ability  θ: corr(estimate, truth) = {corr([theta[s] for s in ss], [th_true[s] for s in ss]):.3f}")
        return

    if not a.answers:
        ap.error("give one or more answer CSV files, or --simulate N")
    data = read_answers(a.answers)
    unknown = {i for _, i, _ in data if i not in b0}
    if unknown:
        print(f"note: ignoring answers to items not in this bank: {sorted(unknown)[:10]}")
    theta, b, hist, n = fit(data, b0)
    if not n:
        sys.exit("no usable answers found (expected columns: student,item,correct)")
    counts = {}
    for _, i, _ in data:
        counts[i] = counts.get(i, 0) + 1
    print(f"{len(theta)} students, {n} answers; loss {hist[0]:.1f} -> {hist[-1]:.1f} in {len(hist)} steps\n")
    print("item  rated  b(prior)  b(estimate)  answers  %correct")
    for i in sorted(b):
        ys = [y for _, j, y in data if j == i]
        pc = f"{100 * sum(ys) / len(ys):5.0f}%" if ys else "     -"
        flag = "  ← much harder than rated" if b[i] - b0[i] > 0.75 else ("  ← much easier than rated" if b0[i] - b[i] > 0.75 else "")
        print(f"{i:4d}  {diffs[i]:5d}  {b0[i]:8.2f}  {b[i]:11.2f}  {counts.get(i, 0):7d}  {pc}{flag}")
    if a.write:
        write_bank(a.bank, html, b, len(theta), n)
        print(f"\nwrote IRT_B to {a.bank}; the adaptive picker now uses these difficulties")


if __name__ == "__main__":
    main()
