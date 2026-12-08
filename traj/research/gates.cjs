// research.json: the evidence behind a video (docs/TRAJECTORY_ENGINE.md section B). Schema, gates and a template.
const path = require('path');
const { readJSON, writeJSON, projectDir, exists, today } = require('../core/util.cjs');
const TEMPLATE = (id, long) => ({ schema: 1, id, topic: '', retrieved: today(),
  sources: [{ key: 'S1', title: '', outlet: '', url: '', date: '', tier: 2, archive_url: '', retrieved: today(), paywalled: false }],
  facts: [{ id: 'f1', text: '', label: 'fact', sources: ['S1'], date: '', confidence: 'high' }],
  quotes: [{ id: 'q1', speaker: '', role: '', text: '', date: '', source: 'S1', context: '' }],
  numbers: [{ id: 'n1', text: '', value: 0, unit: '', date: '', source: 'S1', forecast: false }],
  timeline: [], precedents: long ? [{ what: '', when: '', outcome: '', source: 'S1' }] : [], counterarguments: long ? [{ text: '', source: 'S1' }] : [], open_questions: [], corrections: [] });
function validate(r, opts = {}) {
  const out = [], add = (level, code, msg) => out.push({ level, code, msg }), src = {};
  (r.sources || []).forEach((s) => { src[s.key] = s; });
  if (!r.sources || !r.sources.length) add('FAIL', 'SOURCES', 'no sources');
  (r.sources || []).forEach((s) => { const w = `source ${s.key}`;
    if (!s.key) add('FAIL', 'SOURCES', 'a source has no key');
    if (!s.outlet) add('FAIL', 'SOURCES', `${w}: no outlet`); if (!s.date) add('FAIL', 'SOURCES', `${w}: no date`);
    if (!s.title) add('WARN', 'SOURCES', `${w}: no title`);
    if (!(s.tier >= 1 && s.tier <= 4)) add('FAIL', 'SOURCES', `${w}: tier must be 1 (primary) to 4`);
    if (!s.url && !opts.backfilled) add('FAIL', 'SOURCES', `${w}: no url`);
    if (s.url && !s.archive_url) add('WARN', 'ARCHIVE', `${w}: not archived (Wayback Save Page Now) so it can vanish`); });
  const outlets = (keys) => new Set(keys.map((k) => (src[k] || {}).outlet).filter(Boolean));
  (r.facts || []).forEach((f) => { const w = `fact ${f.id}`;
    if (!f.id || !f.text) add('FAIL', 'FACTS', `${w}: missing id or text`);
    (f.sources || []).forEach((k) => { if (!src[k]) add('FAIL', 'FACTS', `${w}: unknown source ${k}`); });
    const n = outlets(f.sources || []).size, prim = (f.sources || []).some((k) => (src[k] || {}).tier === 1);
    if (f.label === 'fact' && n < 2 && !prim) add('FAIL', 'FACTS', `${w}: a FACT needs 2 independent outlets or a primary document (has ${n})`);
    if (f.label === 'reported' && n < 1) add('FAIL', 'FACTS', `${w}: REPORTED needs a source`);
    if (!['fact', 'reported', 'analysis'].includes(f.label)) add('FAIL', 'FACTS', `${w}: label must be fact, reported or analysis`); });
  (r.quotes || []).forEach((q) => { const w = `quote ${q.id}`; if (q.text) { if (!q.speaker) add('FAIL', 'QUOTES', `${w}: no speaker`); if (!q.date) add('FAIL', 'QUOTES', `${w}: no date`); if (!src[q.source]) add('FAIL', 'QUOTES', `${w}: unknown source ${q.source}`); if (!q.context) add('WARN', 'QUOTES', `${w}: no context line`); } });
  (r.numbers || []).forEach((n) => { if (n.text || n.value) { const w = `number ${n.id}`; if (!n.unit) add('FAIL', 'NUMBERS', `${w}: no unit`); if (!n.date) add('FAIL', 'NUMBERS', `${w}: no date`); if (!src[n.source]) add('FAIL', 'NUMBERS', `${w}: unknown source ${n.source}`); } });
  if (opts.long) { const pr = (r.precedents || []).filter((p) => p.what); if (pr.length < 2) add('FAIL', 'STRUCTURE', `long videos need 2 precedents with dates (has ${pr.length})`);
    if (!(r.counterarguments || []).some((c) => c.text)) add('FAIL', 'STRUCTURE', 'long videos need a steelman: at least one counterargument with a source'); }
  const hi = (r.sources || []).filter((s) => s.tier >= 3).length; if ((r.sources || []).length >= 4 && hi / r.sources.length > 0.5) add('WARN', 'SOURCES', 'more than half the sources are tier 3 or 4');
  const cnt = {}; (r.facts || []).forEach((f) => (f.sources || []).forEach((k) => { const o = (src[k] || {}).outlet; if (o) cnt[o] = (cnt[o] || 0) + 1; })); const tot = Object.values(cnt).reduce((a, b) => a + b, 0);
  Object.entries(cnt).forEach(([o, c]) => { if (tot >= 8 && c / tot > 0.6) add('WARN', 'SOURCES', `${Math.round((c / tot) * 100)}% of the facts rest on ${o}`); });
  return out;
}
const file = (id) => path.join(projectDir(id), 'research.json');
const init = (id, long) => { if (exists(file(id))) throw new Error('research.json already exists'); writeJSON(file(id), TEMPLATE(id, long)); return file(id); };
const load = (id) => readJSON(file(id), null);
module.exports = { TEMPLATE, validate, init, load, file };
