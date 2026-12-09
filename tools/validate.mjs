#!/usr/bin/env node
// Critical Lens item-bank validator.
// Usage: node tools/validate.mjs web/critical-lens-12-2.html [--json out.json]
// Loads the ITEMS array from a bank HTML file (no browser needed), checks the
// schema and the design rules in generator/GENERATE.md, prints a blueprint,
// and optionally exports the bank as JSON (figures exported as rendered SVG).
import fs from 'node:fs';
import vm from 'node:vm';

const [file, ...rest] = process.argv.slice(2);
if (!file) { console.error('usage: node tools/validate.mjs <bank.html> [--json out.json]'); process.exit(2); }
const html = fs.readFileSync(file, 'utf8');

// --- extract the script up to the end of the ITEMS array and evaluate it ---
const sStart = html.indexOf('<script>');
const iStart = html.indexOf('const ITEMS=[', sStart);
const iEnd = html.indexOf('\n];', iStart);
if (sStart < 0 || iStart < 0 || iEnd < 0) { console.error('Could not find <script> / const ITEMS=[ ... \\n]; in', file); process.exit(2); }
const fStart = html.indexOf('(function(){', sStart);
const code = html.slice(fStart >= 0 && fStart < iStart ? fStart + 12 : sStart + 8, iEnd + 3) + '\n;globalThis.__ITEMS=ITEMS; globalThis.__LO=typeof LO!=="undefined"?LO:{};';
const ctx = { document: { querySelector: () => null }, window: {}, localStorage: { getItem: () => null, setItem() {} }, Math, console };
vm.createContext(ctx);
try { vm.runInContext(code, ctx, { filename: file }); }
catch (e) { console.error('ITEMS block failed to evaluate:', e.message); process.exit(1); }
const ITEMS = ctx.__ITEMS, LO = ctx.__LO;

vm.runInContext(fs.readFileSync(new URL('./validate-core.js', import.meta.url), 'utf8'), ctx);
const res = ctx.validateBank(ITEMS, LO, file);
console.log(res.report);
const j = rest.indexOf('--json');
if (j >= 0 && rest[j + 1]) {
  const out = ITEMS.map(({ fig, figHTML, ...it }) => ({ ...it, figure: (fig ? fig() : "") + (figHTML ? figHTML() : "") || null }));
  fs.writeFileSync(rest[j + 1], JSON.stringify({ source: file, lo: LO, items: out }, null, 1));
  console.log('\nexported →', rest[j + 1]);
}
process.exit(res.ok ? 0 : 1);
