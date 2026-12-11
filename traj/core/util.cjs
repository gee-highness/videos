// Small shared helpers: paths, JSON, hashing, text, time. No dependencies.
const fs = require('fs'), path = require('path'), crypto = require('crypto');
const ROOT = path.resolve(__dirname, '..', '..');
const hash = (s, n = 12) => crypto.createHash('sha1').update(String(s)).digest('hex').slice(0, n);
const readJSON = (p, def) => { try { return JSON.parse(fs.readFileSync(p, 'utf8')); } catch (e) { if (def !== undefined) return def; throw e; } };
const ensureDir = (d) => { fs.mkdirSync(d, { recursive: true }); return d; };
const writeJSON = (p, o) => { ensureDir(path.dirname(p)); fs.writeFileSync(p, JSON.stringify(o, null, 2) + '\n'); };
const writeText = (p, s) => { ensureDir(path.dirname(p)); fs.writeFileSync(p, s); };
const exists = (p) => fs.existsSync(p);
const mmss = (x) => { x = Math.max(0, Math.round(x)); const h = Math.floor(x / 3600), m = Math.floor((x % 3600) / 60), s = x % 60; return h ? `${h}:${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}` : `${m}:${String(s).padStart(2, '0')}`; };
const words = (t) => (String(t).match(/[A-Za-z0-9£$€%'’\-]+/g) || []).length;
const sentences = (t) => String(t).replace(/\s+/g, ' ').split(/(?<=[.!?])\s+(?=[A-Z"“'‘\[(0-9])/).map((s) => s.trim()).filter(Boolean);
const slug = (s) => String(s).toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const projectDir = (id) => { const a = path.join(ROOT, 'projects', id); return fs.existsSync(a) ? a : path.join(ROOT, 'projects', 'test', id); };
const today = () => new Date().toISOString().slice(0, 10);
const rng = (seed) => { let s = 0; for (const c of String(seed)) s = (s * 31 + c.charCodeAt(0)) >>> 0; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); };
module.exports = { ROOT, hash, readJSON, writeJSON, writeText, ensureDir, exists, mmss, words, sentences, slug, esc, projectDir, today, rng };
