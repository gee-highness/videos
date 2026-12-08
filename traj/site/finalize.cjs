// traj finalize <id>: the release gate for the source wall (docs/SOURCE_WALL.md section 3).
const path = require('path');
const { ROOT, readJSON, writeJSON, projectDir, today, exists } = require('../core/util.cjs'), cfg = require('../core/config.cjs');
const ledger = require('../truth/ledger.cjs'), { spoken } = require('../script/parse.cjs');
const wallFile = (id) => path.join(ROOT, 'sources', id + '.json');
function build(v, research, extra = {}) {
  const problems = [], add = (m) => problems.push({ level: 'FAIL', code: 'WALL', msg: m });
  const kept = v.shots.filter((s) => !s.low || extra.keepLow), srcKeys = new Set();
  const facts = Object.fromEntries((research?.facts || []).map((f) => [f.id, f])), qs = research?.quotes || [], nums = research?.numbers || [];
  const claims = [];
  kept.forEach((s) => s.claims.forEach((c) => {
    const f = c.id ? facts[c.id] : null, label = c.label;
    if ((label === 'fact' || label === 'reported') && (!f || !(f.sources || []).length)) add(`shot ${s.id}: claim ${c.id || '(no id)'} has no sources in research.json`);
    (f?.sources || []).forEach((k) => srcKeys.add(k));
    claims.push({ id: c.id || `c${claims.length + 1}`, shot: s.id, time: Math.round(s.start), text: spoken(c.text), label, sources: f?.sources || [], checked: today(), meter: label === 'spec' ? (s.meter?.value ?? null) : null, counter: label === 'spec' ? (s.meter?.counter ?? '') : '' });
  }));
  const quotes = kept.filter((s) => s.quote).map((s) => { const q = qs.find((x) => x.text.replace(/\s+/g, ' ').trim() === s.quote.text.replace(/\s+/g, ' ').trim());
    if (!q) add(`shot ${s.id}: quote is not in research.json`); else { if (!q.speaker || !q.date || !q.source) add(`quote ${q.id}: needs speaker, date and source`); srcKeys.add(q.source); }
    return { speaker: s.quote.speaker, role: q?.role || '', text: s.quote.text, date: q?.date || '', source: q?.source || '' }; });
  const spokenText = kept.map((s) => s.text).join(' ');
  const numbers = nums.filter((n) => n.text && spokenText.includes(String(n.value))).map((n) => { if (!n.unit || !n.date || !n.source) add(`number ${n.id}: needs unit, date and source`); srcKeys.add(n.source); return { text: n.text, value: n.value, unit: n.unit, date: n.date, source: n.source, forecast: !!n.forecast }; });
  const sources = {}; [...srcKeys].forEach((k) => { const s = (research?.sources || []).find((x) => x.key === k); if (!s) { add(`source ${k} is not in research.json`); return; }
    if (!s.date) add(`source ${k}: no date`); if (!s.url && !extra.backfilled) add(`source ${k}: no url`); if (s.url && !s.archive_url && !extra.allowUnarchived) add(`source ${k}: not archived (add archive_url or run with --allow-unarchived)`);
    sources[k] = { title: s.title, outlet: s.outlet, url: s.url, archive_url: s.archive_url || '', date: s.date, tier: s.tier, retrieved: s.retrieved || '' }; });
  const credits = (extra.credits || []).map((c) => { if (!c.author || !c.licence) add(`media ${c.asset}: needs author and licence`); return c; });
  const type = v.format === 'long' ? 'long' : v.meta.format === 'teaser' ? 'teaser' : 'short';
  const doc = { schema: 1, id: v.id, type, title: v.meta.title || v.id, published: extra.published || '', backfilled: !!extra.backfilled, links: extra.links || {},
    chapters: v.format === 'long' ? v.chapters.map((c) => ({ title: c.title, start: Math.round(c.start) })) : [], claims, quotes, numbers, sources, predictions: [], corrections: extra.corrections || [], media_credits: credits, finalized: new Date().toISOString() };
  // speculations enter the ledger once
  if (!extra.dryRun) claims.filter((c) => c.label === 'spec').forEach((c, i) => { const meta = (extra.predictions || {})[c.id]; if (!meta) return; doc.predictions.push(ledger.add({ ...meta, video: v.id, text: meta.text || c.text, meter: c.meter }).id); });
  return { doc, problems };
}
function run(v, research, opts = {}) {
  const { doc, problems } = build(v, research, opts);
  if (!problems.length && !opts.dryRun) writeJSON(wallFile(v.id), doc);
  return { doc, problems, file: wallFile(v.id) };
}
const setLinks = (id, links) => { const f = wallFile(id), d = readJSON(f); d.links = { ...d.links, ...links }; writeJSON(f, d); return d; };
const correct = (id, claimId, note) => { const f = wallFile(id), d = readJSON(f); const c = d.claims.find((x) => x.id === claimId); if (!c) throw new Error('no claim ' + claimId); c.status = 'corrected'; d.corrections.push({ claim: claimId, original: c.text, note, date: today() }); writeJSON(f, d);
  const cf = path.join(ROOT, 'traj', 'data', 'corrections.json'), all = readJSON(cf, { corrections: [] }); all.corrections.push({ video: id, claim: claimId, original: c.text, note, date: today() }); writeJSON(cf, all); return d; };
module.exports = { build, run, wallFile, setLinks, correct };
