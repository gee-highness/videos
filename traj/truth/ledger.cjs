// The prediction ledger (docs/TRAJECTORY_ENGINE.md section D): every speculation is saved with how to judge it later.
const path = require('path');
const { ROOT, readJSON, writeJSON, today } = require('../core/util.cjs'), cfg = require('../core/config.cjs');
const FILE = path.join(ROOT, 'traj', 'data', 'predictions.json');
const load = () => readJSON(FILE, { schema: 1, predictions: [] });
const save = (l) => writeJSON(FILE, l);
const band = (b) => (cfg.bands[b] ? b : null);
function add(p) {
  const l = load(); const n = l.predictions.length + 1, id = p.id || `p-${new Date().getFullYear()}-${String(n).padStart(3, '0')}`;
  if (l.predictions.some((x) => x.id === id)) return l.predictions.find((x) => x.id === id);          // idempotent: finalize may run twice
  if (!p.text || !p.resolve_by || !p.criteria) throw new Error('a prediction needs text, resolve_by (YYYY-MM-DD) and criteria (what would count as right)');
  if (p.band && !band(p.band)) throw new Error('band must be one of: ' + Object.keys(cfg.bands).join(', '));
  const rec = { id, video: p.video || '', made: p.made || today(), text: p.text, scenario: p.scenario || '', band: p.band || 'possible', meter: p.meter || null, resolve_by: p.resolve_by, criteria: p.criteria, status: 'open', resolution: '' };
  l.predictions.push(rec); save(l); return rec;
}
const due = (asOf = today()) => load().predictions.filter((p) => p.status === 'open' && p.resolve_by <= asOf);
function resolve(id, status, evidence = '') {
  if (!['hit', 'miss', 'partial', 'expired'].includes(status)) throw new Error('status: hit, miss, partial or expired');
  const l = load(), p = l.predictions.find((x) => x.id === id); if (!p) throw new Error('no prediction ' + id);
  p.status = status; p.resolution = evidence; p.resolved = today(); save(l); return p;
}
// calibration: do "likely" predictions come true about 50-80% of the time?
function report() {
  const rows = {}; load().predictions.forEach((p) => { if (p.status === 'open' || p.status === 'expired') return; const r = (rows[p.band] = rows[p.band] || { n: 0, score: 0 }); r.n++; r.score += p.status === 'hit' ? 1 : p.status === 'partial' ? 0.5 : 0; });
  return Object.entries(rows).map(([b, r]) => { const [lo, hi] = cfg.bands[b]; const rate = r.score / r.n; return { band: b, n: r.n, rate: +rate.toFixed(2), expected: `${lo * 100}-${hi * 100}%`, calibrated: rate >= lo - 0.15 && rate <= hi + 0.15 }; });
}
module.exports = { add, due, resolve, report, load, FILE };
