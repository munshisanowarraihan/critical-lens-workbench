# Critical Lens: an AI Critique Workbench

**Teach students to check what an AI tells them.** Critical Lens shows students an AI tutor's
explanation or diagram about a textbook concept. Each one is either fully accurate or contains
**one deliberate conceptual error**, and students aren't told which. They have to find it,
name the principle it breaks, and defend their judgment with evidence, or recognise that the
material is sound and say why.

Team Critical Lens · ELEC631 AI for Education · Rice University · content from OpenStax *Biology 2e*

**▶ Try it online: https://munshisanowarraihan.github.io/critical-lens-workbench/** (no download needed)

![The Critical Lens workbench: item navigator, an AI tutor's chart, and the critique steps](docs/img/workbench.jpg)

---

## What's inside

| | |
|---|---|
| **3 ready-to-use item banks** | §12.2 Characteristics and Traits (**78 items**) · §5.2 Passive Transport (25) · §12.3 Laws of Inheritance (25) |
| **A method for any chapter** | A step-by-step playbook, [`generator/GENERATE.md`](generator/GENERATE.md), that a person or an AI agent can follow to build a bank for a new section. §12.3 was built by an agent following the playbook (with the other banks as examples), as a test; the playbook was refined from what it found. |
| **A research-based misconception taxonomy** | Nine families of student misconception from the learning-sciences literature, so every planted error is one students actually make ([`docs/research-basis.md`](docs/research-basis.md)) |
| **Questions that adapt** | Each question has a difficulty level (1–5). The workbench estimates the student's level from their answers and picks the next question at that level, so questions get harder as they improve. It works best once a bank has enough easy questions ([`docs/adaptive-practice.md`](docs/adaptive-practice.md)) |
| **A validator** | Checks a bank for schema errors and for the design rules (balance, plausibility, figure coverage, error placement) |

Everything is static HTML. There's no server, account, build step or install. (Pages load a web font; offline they fall back to system fonts.)

## What students do

1. **Mark** any sentence or part of a figure they doubt.
2. **Judge** the response: accept it as accurate, or flag an error.
3. **Justify** the judgment in Claim–Evidence–Reasoning form: which principle decides it, and a
   correction (if flawed) or a defense (if accurate).
4. **Revise** after feedback. Feedback shows the corrected version, the textbook evidence (citing the
   subsection), the principle, what a strong answer includes, and a **transfer question** in a new
   context. Students then get one chance to revise.

**Questions adapt.** After each answer, the workbench updates its estimate of the student's level and suggests a next question at that level, aiming for about 70 % success, so questions get harder as they improve. If they miss one, it first suggests a related question on the same misconception. The banks have few easy questions yet, so in simulation the 70 % target is reached for stronger students but not for the weakest (see the table in [`docs/adaptive-practice.md`](docs/adaptive-practice.md)).

The workbench tracks **errors caught**, **errors located**, and **accurate items accepted**. The last
one matters: about 40 % of items are fully accurate, so rejecting everything doesn't pay. An error counts as located only if the student's marks pin it down (marking every sentence doesn't count).

## Quick start

**Try it:** use the [live site](https://munshisanowarraihan.github.io/critical-lens-workbench/), or download the repo and open `web/index.html` in any browser (double-click it). The pages:

| Page | Contents |
|---|---|
| `web/critical-lens-12-2.html` | §12.2: 78 items (30 accurate / 48 flawed), 4 learning objectives, 8 formats |
| `web/critical-lens-5-2.html` | §5.2: 25 items (10 / 15) |
| `web/critical-lens-12-3.html` | §12.3: 25 items (12 / 13), generated from the playbook |
| `web/how-understanding-goes-wrong.html` | The nine misconception families, illustrated in genetics |
| `web/passive-transport-misconceptions.html`, `web/laws-of-inheritance-misconceptions.html` | The families mapped onto §5.2 and §12.3 |

**Use it in a class:**
- Share the files, or host the folder on any static host (GitHub Pages works: the root `index.html`
  redirects to `web/`).
- Link a single item with `#qN`, e.g. `critical-lens-12-2.html#q26`.
- Progress is saved in each student's own browser.
- The **Answer key** button reveals verdicts and the bank's blueprint (learning objective × format),
  for instructors. It asks for confirmation but isn't locked: this is a practice tool, not a secure
  test, and answers are visible in the page source.
- Optional: students can **Download my answers (CSV)** (anonymous), and
  `python3 tools/calibrate.py` turns a class's answers into measured question difficulties.

## Build a bank for your own chapter

The playbook is written so an AI agent can follow it end to end. The fastest route:

1. Copy this folder into your workspace.
2. Give your agent (for example Claude Code) this prompt, with your section filled in:

   > You are generating a Critical Lens item bank for OpenStax Biology 2e §X.Y (*URL*).
   > Read `critical-lens/generator/GENERATE.md` and follow steps 1–6 exactly. Use
   > `critical-lens/web/critical-lens-12-2.html` and `critical-lens-12-3.html` as style and schema
   > references. Produce `critical-lens/web/critical-lens-X-Y.html` with ~25 items (35–50 % accurate,
   > ≥ 60 % with figures, errors spread across sentence positions), plus a misconception map page.
   > Fetch the section and check every fact against it. Run `python3 critical-lens/tools/validate.py`
   > until it reports 0 errors and no unexplained warnings. Finish with: the item table, the validator
   > summary, and every claim a human must verify.

3. Review what it hands back: the item table, the validator summary, and a list of facts to check
   against the textbook. Open the page and try a few items yourself.

**By hand**, the same six steps:
1. Fix 3–4 learning objectives.
2. Map real misconceptions onto the nine families.
3. Plan a blueprint.
4. Write items in the schema, following seven quality rules.
5. Copy a bank page and swap in your content.
6. Validate.

**Add more items** to an existing bank: write them in a file with the next ids, then run
`python3 tools/add_items.py web/<bank>.html new-items.js` and validate. The playbook (§7) explains how
to pick what's missing.

**Other subjects:** the process and the nine families are not biology-specific. Only the figure
helpers are. See the last section of the playbook.

## Check a bank

```bash
python3 tools/validate.py web/critical-lens-12-2.html web/critical-lens-5-2.html web/critical-lens-12-3.html
```

This needs only Python 3. It runs the checks with Node.js if installed, otherwise with the
JavaScript engine built into macOS. You can also open any bank with `?validate=1` in a browser.
`node tools/validate.mjs <bank> --json out.json` exports a bank as JSON.

It reports a blueprint and checks:
- the schema and that every error target exists as a sentence or figure region;
- `related` links;
- that feedback is complete;
- the accurate/flawed balance;
- figure coverage and the number of formats;
- giveaway wording in faulty sentences;
- whether errors cluster in one sentence position.

All three banks currently pass with **0 errors and 0 warnings**.

To run every check at once (validator, adaptive engine tests, simulations), use
`python3 tools/check.py`.

## Repository layout

```
index.html               redirect to web/ (for static hosting)
web/                     the workbench: item banks, misconception maps, landing page
generator/GENERATE.md    playbook: process, taxonomy, item schema, quality rules, agent prompt
tools/validate.py        validator CLI (Python 3; uses Node or macOS JavaScriptCore)
tools/validate.mjs       validator CLI for Node, with --json export
tools/validate-core.js   the checks, shared by the CLIs and the in-browser ?validate=1
tools/add_items.py       append a batch of new items to a bank
tools/calibrate.py       optional: fit question difficulties from class answers
tools/simulate_adaptive.py  watch simulated students take a bank adaptively
tools/sync_engine.py     copy web/adaptive.js into every bank page (pages stay single-file)
tools/check.py           run every check
web/adaptive.js          adaptive engine source: ability estimate + next-item sampler
docs/research-basis.md   why it works; the nine families; references
docs/how-the-12-2-bank-was-built.md   provenance of the 78 items; facts flagged for review
docs/adaptive-practice.md   how the questions adapt
docs/difficulty-ratings.md  how the 1–5 difficulty levels were set; rater agreement
```

## Why it works

- **Erroneous examples:** finding and fixing planted errors improves learning (Adams et al., 2014).
- **ICAP:** explaining and repairing is *constructive* engagement, which predicts deeper learning
  than reading or selecting (Chi & Wylie, 2014).
- **Claim–Evidence–Reasoning:** structures both the student's justification and the feedback
  (McNeill & Krajcik, 2008).
- **Adaptive difficulty:** a one-parameter item response model (Rasch, 1960; Lord, 1980) puts students and questions on one scale,
  so each student practises at a productive difficulty ([`docs/adaptive-practice.md`](docs/adaptive-practice.md)).
- **Misconception research:** every error is drawn from nine documented families of student
  misconception (Chi, 2005; Coley & Tanner, 2012; Smith, diSessa & Roschelle, 1993; and others).

Details and the full reference list are in [`docs/research-basis.md`](docs/research-basis.md).

## Limitations

- Items were written against the textbook sections and reviewed by AI agents; the validator checks
  structure and design rules, not facts. No human subject expert has reviewed them yet. Before high-stakes
  use, have a subject expert confirm the facts listed in
  [`docs/how-the-12-2-bank-was-built.md`](docs/how-the-12-2-bank-was-built.md), which are derived
  rather than stated in the text.
- Results stay in each student's browser. There is no class dashboard in this version. Students
  share results by downloading their answers as a CSV, which is also the input to calibration.
- Difficulty levels are rubric-based estimates, and few questions are rated easy (13 of 128 at
  levels 1–2), so the weakest students can't yet get questions as easy as they need. More easy
  questions, or calibration with class data, fixes this.
- Free-text justifications aren't graded automatically. The feedback gives students the criteria
  ("keys") to compare their answer against.

## Credits and license

Team Critical Lens. The §12.2 bank merges drafts by three team members (see
[`docs/how-the-12-2-bank-was-built.md`](docs/how-the-12-2-bank-was-built.md)); thanks to the authors
of `tbontb599/critical-lens-12-2` and `tonylexfi/critical-lens`. The adaptive model and its
estimation method come from `devanshan/raschmodelgradientdescent`.

Code: MIT. Content: CC BY 4.0, adapted from [OpenStax *Biology 2e*](https://openstax.org/details/books/biology-2e)
(CC BY 4.0). Items paraphrase the textbook; they don't reproduce it. See [`LICENSE`](LICENSE).
