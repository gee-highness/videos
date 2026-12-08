// Topic scoring (docs/STORIES.md): quick, transparent. Optional scans never fail the run.
const { readJSON, ROOT } = require('../core/util.cjs'), path = require('path');
const W = { spread: 3, timing: 2, evidence: 2, stakes: 2, visual: 1, fit: 2 };
function score(t) { let s = 0, max = 0; const parts = {}; for (const k in W) { const v = Math.max(0, Math.min(5, +t[k] || 0)); parts[k] = v; s += v * W[k]; max += 5 * W[k]; }
  const pen = (t.legalRisk ? 6 : 0) + (t.stale ? 8 : 0); return { total: Math.round(((s - pen) / max) * 100), parts, notes: [t.legalRisk && 'legal risk -6', t.stale && 'stale -8'].filter(Boolean) }; }
async function scan(url, timeout = 8000) { try { const c = new AbortController(), id = setTimeout(() => c.abort(), timeout); const r = await fetch(url, { signal: c.signal }); clearTimeout(id); return r.ok ? await r.text() : ''; } catch { return ''; } }
async function hn() { const t = await scan('https://hacker-news.firebaseio.com/v0/topstories.json'); if (!t) return []; const ids = JSON.parse(t).slice(0, 15), out = [];
  for (const i of ids) { const j = await scan(`https://hacker-news.firebaseio.com/v0/item/${i}.json`); if (j) { const o = JSON.parse(j); out.push({ title: o.title, url: o.url || '', points: o.score }); } } return out; }
function rank(list) { return list.map((t) => ({ ...t, ...score(t) })).sort((a, b) => b.total - a.total); }
module.exports = { score, rank, hn, scan, W };
