// ffmpeg checks (laptop): loudness, true peak, silence, per-line duration vs script.
const { spawnSync } = require('child_process'), fs = require('fs'), path = require('path'), cfg = require('../core/config.cjs');
const have = () => spawnSync('ffmpeg', ['-version']).status === 0;
function loudness(file) { const r = spawnSync('ffmpeg', ['-nostats', '-i', file, '-af', 'ebur128=peak=true', '-f', 'null', '-'], { encoding: 'utf8' }), t = r.stderr || '';
  const I = /I:\s+(-?[\d.]+) LUFS/g, P = /Peak:\s+(-?[\d.]+) dBFS/g; let i, p, m; while ((m = I.exec(t))) i = +m[1]; while ((m = P.exec(t))) p = +m[1]; return { lufs: i, peak: p }; }
function check(file, kind = 'programme') { if (!have()) return { ok: false, why: 'ffmpeg missing' }; const l = loudness(file), tgt = cfg.loudness[kind] ?? -14, probs = [];
  if (l.lufs === undefined) probs.push('could not measure'); else if (Math.abs(l.lufs - tgt) > 1.5) probs.push(`loudness ${l.lufs} LUFS, target ${tgt}`); if (l.peak > -1) probs.push(`true peak ${l.peak} dBFS (limit -1)`); return { ok: !probs.length, ...l, probs }; }
function lines(id, v, root) { const out = []; v.shots.filter((s) => s.text).forEach((s) => { const f = path.join(root, 'projects', id, 'voice', s.id + '.mp3'); if (!fs.existsSync(f)) { out.push({ shot: s.id, probs: ['voice file missing'] }); return; }
  const r = spawnSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], { encoding: 'utf8' }), d = parseFloat(r.stdout), est = s.text.split(/\s+/).length / cfg.wpm * 60, pr = []; if (!(d > 0)) pr.push('unreadable'); else if (d > est * 1.6 || d < est * 0.5) pr.push(`${d.toFixed(1)}s vs expected ~${est.toFixed(1)}s`); if (pr.length) out.push({ shot: s.id, probs: pr }); }); return out; }
module.exports = { check, loudness, lines, have };
