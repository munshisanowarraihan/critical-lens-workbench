# Difficulty levels (1–5)

Every item has a difficulty level from 1 (easiest) to 5. The level is set with the short rubric in
[`generator/GENERATE.md`](../generator/GENERATE.md) (§4, *Difficulty level*): count the reasoning
steps, how well the error is hidden, and whether extra knowledge is needed; add them up; add one.

## How the shipped banks were rated

Two raters scored all 128 items independently, from blind summaries that showed no earlier rating.
The final level is the rounded average of their two totals, plus one. Both raters were AI agents
using different models (Claude Opus and Claude Sonnet).

| Agreement | Value |
|---|---|
| Same level | 60 % |
| Within one level | 95 % |
| Quadratic-weighted Cohen's κ | 0.70 ("substantial"; Landis & Koch, 1977) |

| Bank | Level 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| §12.2 | 1 | 5 | 24 | 38 | 10 |
| §12.3 | 0 | 2 | 10 | 9 | 4 |
| §5.2 | 0 | 5 | 15 | 3 | 2 |

**Disclosure.** A first run of the second rater was discarded because the two raters had briefly
shared a scratch folder. The second rater was re-run on its own, and its final ratings share no
written reasons with the first rater's.

**What these levels are.** They are informed starting estimates, not measurements. Few items came
out easy (levels 1–2), so the banks would benefit from more easy items. After a class has used a
bank, `tools/calibrate.py` can replace the levels with difficulties measured from real answers.

**Reference.** Landis, J. R., & Koch, G. G. (1977). The measurement of observer agreement for categorical data. *Biometrics, 33*(1), 159–174.
