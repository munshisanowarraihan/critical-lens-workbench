// Critical Lens validator core — shared by the Node CLI (validate.mjs) and the
// in-browser check (open any bank page with ?validate=1). See generator/GENERATE.md.
(function (root) {
function validateBank(ITEMS, LO, name) {
const out = [];
const errs = [], warns = [];
const E = (id, m) => errs.push(`item ${id}: ${m}`);
const W = (id, m) => warns.push(`item ${id}: ${m}`);
const ids = new Set();
let prev = 0;
for (let i = 0; i < ITEMS.length; i++) {
  if (!(i in ITEMS)) E(`#${i + 1}`, 'empty item slot in ITEMS array');
}
const GIVEAWAY = /\b(always|never|must|proves?|cannot|can't|impossible|guarantee[sd]?|every single)\b/i;
const strip = s => String(s).replace(/<[^>]+>/g, '');

ITEMS.forEach((it, idx) => {
  const id = it.id ?? `#${idx}`;
  for (const k of ['id', 'title', 'lo', 'fmt', 'diff', 'verdict', 'fam', 'prompt', 'claims', 'errors', 'fb'])
    if (it[k] === undefined) E(id, `missing field "${k}"`);
  if (ids.has(it.id)) E(id, 'duplicate id'); ids.add(it.id);
  if (!Number.isInteger(it.id) || it.id <= prev) E(id, 'ids must be integers in increasing order');
  else if (it.id !== idx + 1) W(id, `id gap: expected ${idx + 1} (renumber 1..N before publishing; the pager assumes it)`);
  prev = it.id;
  if (!['accurate', 'flawed'].includes(it.verdict)) E(id, `verdict must be accurate|flawed`);
  if (![1, 2, 3, 4, 5].includes(it.diff)) E(id, 'diff must be an integer level 1–5 (see the rubric in GENERATE.md)');
  if (LO && Object.keys(LO).length && !LO[it.lo]) E(id, `lo ${it.lo} not in LO table`);
  const claimIds = (it.claims || []).map(c => c[0]);
  const marks = new Set([...claimIds, ...Object.keys(it.parts || {})]);
  if (claimIds.length < 1) E(id, 'needs at least one claim');
  else if (marks.size < 2 || claimIds.length > 6) W(id, `${claimIds.length} claims, ${marks.size} markable units — aim for 3–5`);
  if (!Array.isArray(it.related) || !it.related.length) W(id, 'no related items — link siblings on the same misconception');
  let svg = '';
  for (const f of ['fig', 'figHTML']) if (it[f]) { try { svg += it[f](); } catch (e) { E(id, f + '() threw: ' + e.message); } }
  const hits = new Set([...svg.matchAll(/data-c="([^"]+)"/g)].map(m => m[1]));
  for (const p of Object.keys(it.parts || {})) if (!hits.has(p)) E(id, `part "${p}" has no HIT region in fig`);
  const errsArr = it.errors || [];
  if (it.verdict === 'flawed') {
    if (!errsArr.length) E(id, 'flawed item has no errors[]');
    if (!it.fb?.correct) E(id, 'flawed item needs fb.correct');
    for (const x of errsArr) if (!marks.has(x) && !hits.has(x)) E(id, `error target "${x}" is not a claim, part or HIT id`);
    if (errsArr.length > 2) W(id, `${errsArr.length} error targets — rule is ONE conceptual error (≤2 adjacent fragments)`);
    const errText = (it.claims || []).filter(c => errsArr.includes(c[0])).map(c => strip(c[1])).join(' ');
    const m = errText.match(GIVEAWAY);
    if (m) W(id, `faulty claim uses giveaway word "${m[0]}" (plausibility rule)`);
  } else if (errsArr.length) E(id, 'accurate item must have errors: []');
  for (const k of ['summary', 'evidence', 'principle']) if (!it.fb?.[k]) E(id, `fb.${k} missing`);
  if (!Array.isArray(it.fb?.keys) || it.fb.keys.length < 2) W(id, 'fb.keys should list 2–3 justification keys');
  if (!it.fb?.transfer?.q || !it.fb?.transfer?.a) W(id, 'fb.transfer {q,a} missing');
});
ITEMS.forEach(it => (it.related || []).forEach(r => { if (!ids.has(r)) E(it.id, `related id ${r} does not exist`); if (r === it.id) E(it.id, 'related to itself'); }));

// --- blueprint ---
const n = ITEMS.length, acc = ITEMS.filter(i => i.verdict === 'accurate').length;
const tally = key => ITEMS.reduce((o, i) => (o[i[key]] = (o[i[key]] || 0) + 1, o), {});
const pct = acc / n;
if (pct < 0.35 || pct > 0.5) warns.push(`bank: ${acc}/${n} accurate (${Math.round(pct * 100)}%) — target 35–50%`);
const withFig = ITEMS.filter(i => i.fig || i.figHTML).length, fmts = new Set(ITEMS.map(i => i.fmt)).size;
if (withFig / n < 0.6) warns.push(`bank: ${withFig}/${n} items have a figure — target ≥ 60%`);
if (fmts < 4) warns.push(`bank: only ${fmts} formats — target ≥ 4`);
const levels = new Set(ITEMS.map(i => i.diff)).size;
if (n >= 15 && levels < 4) warns.push(`bank: only ${levels} difficulty levels used — rate items on the full 1–5 rubric`);
const flawedErrIdx = ITEMS.filter(i => i.verdict === 'flawed').map(i => (i.claims || []).findIndex(c => (i.errors || []).includes(c[0])));
const topIdx = Math.max(0, ...[-1,0,1,2,3,4,5].map(k => flawedErrIdx.filter(x => x === k).length));
if (flawedErrIdx.length >= 6 && topIdx / flawedErrIdx.length > 0.4) warns.push('bank: over 40% of flawed items put the error in the same sentence position — vary it');
out.push(`\n${name}\n  items: ${n}  accurate: ${acc}  flawed: ${n - acc}  (${Math.round(pct * 100)}% accurate)`);
out.push('  by LO:     ' + JSON.stringify(tally('lo')));
out.push('  by format: ' + JSON.stringify(tally('fmt')));
out.push('  by diff:   ' + JSON.stringify(tally('diff')));
out.push('  figures:   ' + withFig + '/' + n + '   distinct fam labels: ' + Object.keys(tally('fam')).length);
out.push(`\n${warns.length} warning(s)`); warns.forEach(w => out.push('  ⚠ ' + w));
out.push(`${errs.length} error(s)`); errs.forEach(e => out.push('  ✗ ' + e));

return { errors: errs, warnings: warns, report: out.join('\n'), ok: errs.length === 0 };
}
root.validateBank = validateBank;
})(typeof globalThis !== 'undefined' ? globalThis : window);
