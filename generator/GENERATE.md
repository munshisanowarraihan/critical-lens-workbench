# GENERATE.md — build a Critical Lens item bank for any textbook section

**Audience:** an AI agent, or a person, asked to "make Critical Lens questions for §X.Y" or to "add
more questions to the §X.Y bank". Follow the steps in order.

**Worked examples** (all in `web/`):

| Bank | Items | Notes |
|---|---|---|
| `critical-lens-12-2.html` | 78 | Genetics: Punnett squares, pedigrees, charts, tables. The reference bank. |
| `critical-lens-5-2.html` | 25 | Cell biology: membranes, particle and cell diagrams. |
| `critical-lens-12-3.html` | 25 | Built **by an agent from this file alone**, as a test of this guide. Includes 4×4 dihybrid squares and forked-line diagrams. |

Misconception maps: `how-understanding-goes-wrong.html` (§12.2), `passive-transport-misconceptions.html`
(§5.2), `laws-of-inheritance-misconceptions.html` (§12.3).

---

## 0. What an item is

An item is a short **AI-tutor response** to a student's question: 3–5 markable sentences ("claims"),
usually with a figure. It is either

- **accurate**: every sentence and figure part is correct; or
- **flawed**: exactly **one** conceptual error, planted from a known misconception.

The student marks what they doubt, accepts or flags the response, justifies the judgment
(Claim–Evidence–Reasoning), and then sees feedback and a transfer question.

## 1. Read the section

1. Open the section, for example `https://openstax.org/books/biology-2e/pages/12-3-laws-of-inheritance`.
2. Take its stated **learning objectives** and group them into **3–4 LOs**.
3. List the **subsection headings, figures, tables and boxes** (Visual Connection, Scientific Method
   Connection, Evolution Connection, …). Feedback `evidence` cites these by name, and boxes count as evidence.
4. Note any **inconsistencies** in the source, such as a figure caption saying "black" while the body
   text says "solid". Use the body text's term and mention both if it helps.
5. Use only what the section supports. If an item needs an idea from another section (for example
   the product rule), keep it out of `evidence` and list it for human review (step 6).

## 2. Map misconceptions with the 9-family taxonomy

For each LO, list 2–4 misconceptions that students really hold. Classify each one into a family and
name a sub-type. Prefer misconceptions reported in the literature for that topic; search for
"<topic> student misconceptions". For each misconception, write:

- a **flawed statement**, which plants the misconception, and
- an **accurate statement**, which is true but looks wrong to a student who holds it.

| Family | Source | Typical sub-types |
|---|---|---|
| Misreading Scientific Terms | Rector, Nehm & Pearl (2013) | Everyday meaning · Merged concepts · Reference point misread |
| Intuitive Biological Reasoning | Coley & Tanner (2012) | Purpose as cause · A fixed true form · Relation taken as property · Humans as the model · Intention given to molecules |
| Misclassifying Processes | Chi (2005) | Process taken as substance · Outcome taken as fixed property · Emergent process taken as directed · Dynamic balance taken as stillness |
| Overextending Productive Ideas | Smith, diSessa & Roschelle (1993) | Rule beyond its conditions · More is more · Typical case as definition · Exception taken as refutation · Effort implies cost |
| Simplified Causal Reasoning | Perkins & Grotzer (2005) | Single cause · Wrong mechanism · Missing balancing effect |
| Confusing Levels of Organization | Wilensky & Resnick (1999) | Population vs individual · Whole's property given to a part · Tendency taken as rule |
| Errors with Chance and Quantity | Tversky & Kahneman (1974) | Ratios as guarantees · Small samples · Ignoring conditioning |
| Misreading Models and Diagrams | Ainsworth (2006) | Convention misread · Arbitrary choices read as data |
| Persistent Intuitive Theories | Vosniadou & Brewer (1992) | Prior theory merged with instruction |

Full references are in `docs/research-basis.md`.

**Misconception page (recommended).** Copy `web/passive-transport-misconceptions.html` and replace
its content. Use one table per family. Each row needs the misconception and the flawed and accurate
statements; adding the item numbers that test it helps reviewers. Add 2–4 paired flawed/accurate figures, numbered in
order of appearance. Add a "Reported: Author (year)" tag only for a source you have verified. Mark
any citation you couldn't check, and list it for human review.

## 3. Plan the blueprint before writing items

Write a table with these columns: `id · LO · format · diff · verdict · family · misconception ·
error position · related`. Constraints (the validator checks the ones marked ✓):

- ✓ **35–50 % accurate.**
- ✓ **≥ 60 % of items have a figure**, and ✓ the bank uses **≥ 4 formats** (Text, Diagram, Punnett
  square, Chart, Pedigree, Table, Probability tree, …).
- Every LO is covered, and ✓ difficulty uses the **full 1–5 range** (at least 4 levels), rated with
  the rubric in §4. Plan a spread across levels, not a cluster in the middle.
- ✓ **Vary where the error sits:** no sentence position should hold more than ~40 % of flawed items.
  Use sentence 1 (a confident wrong opener), the middle, and the last (a wrong conclusion). Mix
  text-only, figure-only and both, including figures that contradict their own data.
- Each important misconception gets a **flawed item and a sibling**: the accurate version, or the
  same idea in another format. Link them both ways in `related` (✓ warns if `related` is empty).

## 4. Write each item

```js
/* N — source note */{id:N, title:'Short neutral title', lo:2, fmt:'Punnett square', diff:3, // level 1–5, see rubric
  verdict:'flawed',                      // or 'accurate'
  fam:'Family · Sub-type',               // the misconception the item plants (flawed) or counters (accurate)
  prompt:'What the student asked the AI tutor.',
  fig:()=>SVG(w,h, inner, 'aria label'), // optional SVG figure
  // or figHTML:()=>`<table class="dtable">…</table>` for tables (see "Markable regions")
  claims:[['a',`sentence`],['b',`sentence`],['c',`sentence`],['d',`sentence`]],
  parts:{f1:'the Punnett square boxes'}, // labels for figure-only markable ids
  errors:['c'],                          // flawed: the 1 (at most 2 adjacent) faulty ids; accurate: []
  fb:{ summary:`What is wrong or right, in 1–2 sentences.`,
       correct:`The corrected statement (flawed items only).`,
       evidence:`Which named subsection, figure or table supports this (paraphrase).`,
       principle:`One-line principle the student should be able to name.`,
       keys:[`What a full-credit justification includes`, `…`, `…`],
       transfer:{q:`A question on the same principle in a new context`, a:`Its answer`} },
  related:[ids of sibling items] },   // the first unanswered id is the follow-up after a miss
```

**`fam` labels:** use `'Family · Sub-type'` from the taxonomy (the §12.3 bank does this). The older
banks use short concept labels such as `'Test-cross logic'`; those still work, because the UI uses
`fam` only to group related items.

### Markable regions (figures)

- Wrap a clickable SVG region in `HIT(id, x, y, w, h, inner, 'label')`. It renders `data-c="id"`.
- **A HIT id can reuse a claim id** (for example `HIT('c', …)` beside claim `'c'`). The sentence and
  the figure region then form one graded target, which is how an error can sit "in both".
- **Figure-only ids** (`f1`, `r3`, …) need a label in `parts`. A figure-only error puts that id in
  `errors`.
- **Table rows:** `<tr class="hit" data-c="b" tabindex="0" role="button">…</tr>` inside `figHTML`.
- Helpers: `g('C{R}C{W}')` writes genotypes with superscripts in text, and `gs(x,y,'X{a}')` does the
  same in SVG. Also available: `T(x,y,text,cls,anchor)`, `SVG`, `F('css-var')`, `bars({...})`,
  `punnett({...})` (lays out 2×2 squares; for 4×4 dihybrid squares see the custom drawing in
  `critical-lens-12-3.html` item 6), `pea`, `flower`, `rabbit`, `node` (pedigree symbols), `rbc`, `eye`.
  Add new drawing helpers next to these.
- Colours are CSS variables in `:root`. Define every new one **twice**, in the light block and in the
  `prefers-color-scheme: dark` block.
- Compute figure contents in code where you can (loop over gametes to fill a Punnett square) so
  counts can't drift from the claims.

### Difficulty level (`diff`, 1–5)

Score three components for what a student must do to reach the right verdict and, for a flawed
item, to locate the error. Rate them for an undergraduate who has studied the section once.

| Component | 0 | 1 | 2 |
|---|---|---|---|
| **S, reasoning steps** | One step: recall a fact or read one value | Two linked steps (e.g. gametes, then a ratio) | Three or more, or conditional, quantitative or multi-generation reasoning |
| **C, concealment** (flawed) | Error in the headline claim, or clashes visibly with the figure | One detail among true sentences; the figure contradicts it only when inspected closely | Error only in the figure, or text and figure agree on it, or it is the misconception-consistent "intuitive" answer |
| **C, temptation** (accurate) | Nothing looks suspicious | One claim looks counterintuitive but is quickly confirmed | The key claim contradicts a common misconception, so holders will reject it |
| **K, knowledge** | Core idea of the section | An edge case, or an idea combining two subsections | |

Total T = S + C + K, and the level is T + 1, capped at 5 (T = 0 → 1, …, T ≥ 4 → 5). Use the full
range, so the adaptive picker has easy and hard items to choose from; aim for at least a few items
at every level, including levels 1–2. If a second person can rate the items independently, average
the two totals; otherwise say in the bank's notes that one person rated them (the shipped banks were rated this way: `docs/difficulty-ratings.md`).

### Quality rules (reject the item if any fails)

1. **One error, and it is conceptual.** No typos, arithmetic slips or mislabeled axes. Explaining the
   error should require the principle.
2. **It plants a mapped misconception** from step 2.
3. **Plausibility.** Flawed and accurate items share tone, length and polish. No giveaway absolutes
   ("always", "never", "must", "proves", "cannot") in the faulty sentence (✓ warns). The other
   sentences in a flawed item are true and do real work.
4. **Accurate items should tempt rejection.** Use the accurate statement from step 2.
5. **Source-grounded.** Every fact is supported by the section, and `evidence` names where. Paraphrase:
   OpenStax is CC BY 4.0, so attribute it and don't copy sentences. Invented illustrative data (counts,
   percentages) is allowed, but say so to the reviewer.
6. **CER feedback.** The `transfer` question uses a new organism or context.
7. **Exact figures.** Recount every cell, bar, label and symbol against the claims, and look at the
   figure rendered.

## 5. Build the page

1. Copy the bank closest to your subject (`critical-lens-5-2.html` for cell biology, diagrams of
   particles and cells; `critical-lens-12-2.html` for genetics) → `web/critical-lens-X-Y.html`. The UI code is
   section-agnostic: it reads `SECTION`, `LO` and `ITEMS`, and counts on the page fill in automatically
   (`data-count` spans).
2. Replace these:
   - `<title>`;
   - the header line (`Biology 2e · §12.2 Characteristics and Traits`);
   - `SRC` (the textbook URL) and `SECTION` (e.g. `'§12.3'`);
   - `KEY` (a unique localStorage key, e.g. `'critlens-12-3-v1'`);
   - `LO` and `LOshort` (any number of LOs);
   - the intro paragraph (its section name and its link to the misconception page);
   - the "design rules" card text (it names example misconceptions and their sources);
   - the footer source link and figure range (e.g. "Figures 5.7–5.15").
   Edit these by hand: a global find-and-replace of the section number also changes your new items.
   - the `const ITEMS=[ … ];` block.
3. Keep the line `window.CL_BANK={ITEMS,LO};` (and the line after it), the adaptive-engine block
   (`/*<adaptive-engine>*/ … /*</adaptive-engine>*/`, refreshed with `python3 tools/sync_engine.py`),
   and the two validator `<script>` tags at the end of the file. Adaptive practice then works
   automatically, with item difficulty b = (`diff` − 3) × 0.75. Rate `diff` with the rubric: before
   class data exists, it is what the picker uses.
4. Delete drawing helpers and CSS colours the new bank doesn't use (optional).
5. Add the bank to `web/index.html`.

## 6. Validate and verify

| Command | When |
|---|---|
| `python3 tools/validate.py web/critical-lens-X-Y.html` | Main check. Uses Node if installed, otherwise macOS's built-in JavaScriptCore. Exit code 0 means no errors. |
| `node tools/validate.mjs web/critical-lens-X-Y.html --json bank.json` | Same checks, plus a JSON export of the bank. |
| `web/critical-lens-X-Y.html?validate=1` | Opened in a normal browser, shows a report panel. Some IDE preview panes render pages as static snapshots, where it won't run. |
| `python3 tools/add_items.py web/bank.html new-items.js [-o out.html]` | Appends a batch of new items to a bank. |

The validator **errors** on: missing fields, bad or non-increasing ids, a flawed item without
`errors` or `fb.correct`, an accurate item with errors, error targets that are neither a claim, a
`parts` id nor a HIT region, `parts` without a HIT region, broken `related` ids, and figures that throw.

It **warns** on:
- id gaps;
- more than 2 error targets;
- giveaway words;
- fewer than 2 markable units;
- missing keys, transfer or `related`;
- the accurate share outside 35–50 %;
- fewer than 60 % of items with a figure;
- fewer than 4 formats;
- error-position clustering;
- fewer than 4 difficulty levels.

The bank-level rules (difficulty levels, error positions) only apply once a bank has 15 items or
6 flawed items. Adaptive practice needs about 20 items or more to have room to adapt; with fewer,
`tools/check.py` skips the adaptive simulation for that bank.

Fix every error. Fix each warning or justify it.

After a class has used the bank, calibrate difficulties from their answers:
`python3 tools/calibrate.py web/critical-lens-X-Y.html answers/*.csv --write`.
See `docs/adaptive-practice.md`.

Then a **human** checks every claim and every `evidence` citation against the section, and walks
through the page: mark → verdict → feedback on several items, plus the Answer key and blueprint panel.
Send the reviewer the list of derived or unsupported facts from step 1.5.

## 7. Prompt template for an agent

> You are generating a Critical Lens item bank for OpenStax Biology 2e §X.Y (<URL>).
> Read `critical-lens/generator/GENERATE.md` and follow steps 1–6 exactly. Use
> `critical-lens/web/critical-lens-12-2.html` and `critical-lens-12-3.html` as style and schema
> references. Produce `critical-lens/web/critical-lens-X-Y.html` with ~25 items (35–50 % accurate,
> ≥ 60 % with figures, errors spread across sentence positions), plus a misconception map page.
> Fetch the section and check every fact against it. Run `python3 critical-lens/tools/validate.py`
> until it reports 0 errors and no unexplained warnings. Finish with: the item table, the validator
> summary, and every claim a human must verify.

**More items on demand** for an existing bank: run the validator to see the blueprint (or open
**Answer key** in the page). Pick an under-covered LO, format or family, write the items per §4
into a file with the next ids, then run `python3 tools/add_items.py web/bank.html new.js`. Add the
reverse `related` links in the older items, and re-validate.

**Other subjects.** Nothing here is biology-specific except the drawing helpers and the example
taxonomy rows. The nine families come from general conceptual-change research. For chemistry,
physics or another OpenStax book, keep the process and write subject-specific helpers.
