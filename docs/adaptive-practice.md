# How the questions adapt

**In one sentence:** the workbench estimates how good the student is from their answers so far, and
picks a next question they should get right about 70 % of the time, so questions get harder as the
student improves.

The idea and the model come from a teammate's prototype,
[devanshan/raschmodelgradientdescent](https://github.com/devanshan/raschmodelgradientdescent).

## The idea

Each student has an **ability** θ and each question has a **difficulty** b, on the same scale
(0 = average). The chance of a correct answer is

&nbsp;&nbsp;&nbsp;&nbsp;**P(correct) = Φ(θ − b)**   (Φ = the standard normal curve)

This is the one-parameter item response model of Rasch (1960), in its normal-ogive (probit) form, as in the teammate's prototype (Lord, 1980). Ability equal to difficulty gives 50 %;
one unit above gives 84 %.

A question counts as **correct** when the student gives the right verdict and, if it is flawed, also
marks where the error is.

## What the workbench does after each answer

1. **Update the student's ability** from all their answers (a standard maximum a posteriori
   estimate; it starts at average and moves with each answer).
2. **If they missed a question,** suggest a related question on the *same misconception* first.
   Catching the misconception matters more than the difficulty.
3. **Otherwise, pick a question at their level:** one they should get right about 70 % of the time.
   The pick is random among nearby questions, so sessions don't repeat.

Students see their estimated level in the sidebar and can press **Next item for my level →** at
any time, or turn adaptive suggestions off.

## Where question difficulty comes from

- **Out of the box:** each question has a level from 1 to 5, set with a short rubric
  ([`difficulty-ratings.md`](difficulty-ratings.md)). Level 3 is average, and each level is
  0.75 units apart: **b = (level − 3) × 0.75**.
- **After a class has used it (optional):** students click **Download my answers (CSV)**
  (anonymous). Then
  ```bash
  python3 tools/calibrate.py web/critical-lens-12-2.html answers/*.csv --write
  ```
  fits every question's difficulty from the real answers, using the teammate's gradient-descent
  method, and the picker uses those from then on.

## Does it work?

Simulated students (whose answers follow the model) take 20 adaptive questions from the §12.2 bank:

```bash
python3 tools/simulate_adaptive.py web/critical-lens-12-2.html
```

| Student ability | Error of final estimate | Success rate | Difficulty, first → last questions |
|---|---|---|---|
| −1 (weaker) | 0.26 | 24 % | −0.28 → −0.04 |
| 0 (average) | 0.21 | 50 % | −0.06 → +0.09 |
| +1 | 0.24 | 70 % | +0.20 → +0.51 |
| +2 (stronger) | 0.31 | 88 % | +0.36 → +0.84 |

What this shows, honestly:
- The ability estimate lands within about a quarter of a unit of the truth, and stronger students
  are given harder questions.
- The 70 % target is met for students around +1, not below. Weaker students get only about a
  quarter right, and their questions don't get easier, because the bank has almost no easy
  questions left to give them (only 6 of the 78 are at levels 1–2). On a test bank with 12
  questions at every level, the same code does lower the difficulty for weaker students
  (`python3 tools/check.py` runs both).
- These are simulated students who answer exactly as the model predicts, so this checks that the
  code does what the model says. It is not evidence about real students; that needs class data.

Calibration was tested the same way (`python3 tools/calibrate.py web/critical-lens-12-2.html
--simulate 200`): it recovers the true difficulties with correlation 0.98.

**Limitations.** The banks have few easy questions (13 of 128 at levels 1–2), so weaker students
can't yet be given questions as easy as the picker wants; writing more easy questions fixes this
without changing the method. The levels are rubric-based estimates until a class's answers are used
to calibrate them.

## Code

| File | What |
|---|---|
| `web/adaptive.js` | The engine (~90 lines): estimate ability, pick next question. Copied into each bank page by `tools/sync_engine.py`, so pages stay single files. |
| `tools/calibrate.py` | Fit difficulties from class answers (optional). |
| `tools/simulate_adaptive.py` | Watch simulated students take a bank adaptively. |

## References

- Rasch, G. (1960). *Probabilistic models for some intelligence and attainment tests.* Danish Institute for Educational Research.
- Lord, F. M. (1980). *Applications of item response theory to practical testing problems.* Erlbaum.
- Wilson, R. C., Shenhav, A., Straccia, M., & Cohen, J. D. (2019). The eighty five percent rule for optimal learning. *Nature Communications, 10*, 4646. (Practice works best when success is likely but not certain; we use 70 % because each item also asks for a written justification.)
