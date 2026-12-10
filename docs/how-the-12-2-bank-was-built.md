# How the §12.2 bank was built

The 78-item bank for OpenStax Biology 2e §12.2 *Characteristics and Traits* merges three team drafts
and adds new items to cover the whole section. Every item was brought to the same standard (see
[`../generator/GENERATE.md`](../generator/GENERATE.md) §4). The bank passes the validator with 0
errors and 0 warnings.

| Items | Origin |
|---|---|
| 1–25 | Original bank: the reference items, with full CER feedback and custom figures |
| 26–31 | First merge round: misconceptions the original lacked, adapted from teammates' drafts |
| 32–46 | Teammates' LO1–LO3 drafts, elevated |
| 47–60 | Teammates' LO4 drafts, elevated |
| 61–78 | New items that cover the rest of the section and all nine misconception families |

Each item's source is noted in a comment next to it in `web/critical-lens-12-2.html`
(for example `/* 33 — elevated from tbontb599 #2 */`).

## What "elevated" means

The teammates' drafts came in two forms:

- **tbontb599**: 25 items in the same HTML format. They were mostly one-sentence recall
  statements, and their errors were often marked by absolute words ("can never", "must show",
  "proves"). Their feedback had no evidence, keys or transfer question.
- **tonylexfi**: 10 JSON items with data-driven figures, plus `PRINCIPLES.md` and a hosted app.

Each draft kept its core misconception and was rewritten to:

- three to five claims that do real work, with exactly one conceptual error and no giveaway wording;
- a figure where the format allows, with errors placed in the text, the figure, or both;
- full Claim–Evidence–Reasoning feedback that names the supporting §12.2 subsection, and a transfer question;
- `related` links, in both directions, to sibling items on the same misconception.

Some drafts were near-duplicates of existing items. Those were made into genuine siblings, with a
different format, a different example from the section, or the opposite verdict. Two drafts were
flipped from accurate to flawed to keep the accurate share near 40 %. One was flipped from flawed
to accurate (31).

## Coverage

| | |
|---|---|
| Items | 78 (30 accurate, 48 flawed; 38 % accurate) |
| Learning objectives | LO1 Genotype & phenotype 14 · LO2 Monohybrid Punnett 11 · LO3 Test cross & pedigree 15 · LO4 Non-Mendelian patterns 38 |
| Formats | Text 20 · Diagram 19 · Punnett square 12 · Chart 9 · Pedigree 8 · Table 7 · Probability tree 2 · Punnett + chart 1 |
| Difficulty (levels 1–5, two raters; see [`difficulty-ratings.md`](difficulty-ratings.md)) | 1: 1 · 2: 5 · 3: 24 · 4: 38 · 5: 10 |
| Topics | dominance and recessiveness, homologs and alleles, genotype vs phenotype, Punnett ratios and probability, test crosses, pedigrees (alkaptonuria, cystic fibrosis), human disorders (Table 12.4), incomplete dominance, codominance (MN), multiple alleles and wild type (rabbit coat color, *Antennapedia*, *Plasmodium* drug resistance), environment and phenotype (Himalayan rabbit), X-linked traits (fruit-fly eye color, hemophilia, color blindness), reciprocal crosses, hemizygosity, recessive and dominant lethal alleles |

## Facts to double-check before classroom use

Item writers flagged a few answers that are derived from the textbook rather than stated in it.
Review these against the section:

- **Product rule:** items 9, 72 and 73 multiply probabilities for independent offspring. §12.2 itself names only the sum rule.
- **Calculated values:** item 36 (allele counts), 39 (Vv × Vv), 41 (≈ 27 % chance of an exact 4 : 4 split) and 34 (1/8).
- **Interpretations:**
  - item 69: where the wild-type *Antennapedia* product is made;
  - item 75: the residual risk after a symptom-free age of 30;
  - item 77: "selection" and "random mutation" paraphrased;
  - items 23 and 54: wording about X inactivation in carriers.
- **Notation and invented data:** the X<sup>B</sup>/X<sup>b</sup> symbols in item 53, and the sample sizes in item 64.
- **Simple one-gene model:** items 40, 42 and 44 assume no new mutations.
