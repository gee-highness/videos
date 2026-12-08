// script.md -> video.json. A tokenizer, not a regex per feature: every error has a line number.
// Supports the shorts language (docs/ESSAYS.md) and the long-form directives (docs/TRAJECTORY_ENGINE.md section C).
const fs = require('fs'), path = require('path');
const { words, sentences, projectDir, mmss } = require('../core/util.cjs');
const cfg = require('../core/config.cjs'), moods = require('./moods.cjs');
const DIRECTIVE = /^\[([a-z]+)((?:\s[^\]]*)?)\]\s*(.*)$/i;
const LONG_ONLY = new Set(['claim', 'evidence', 'meter', 'scenario', 'ask', 'chart', 'map', 'timeline', 'compare', 'define', 'motif', 'silence', 'footage', 'screen', 'end', 'callback', 'recap']);

function frontMatter(text) {
  const m = /^---\r?\n([\s\S]*?)\r?\n---\r?\n?/.exec(text); if (!m) return { meta: {}, body: text, offset: 0 };
  const meta = {}; m[1].split(/\r?\n/).forEach((l) => { const k = /^([A-Za-z_]+):\s*(.*)$/.exec(l); if (k) meta[k[1]] = k[2].trim(); });
  return { meta, body: text.slice(m[0].length), offset: m[0].split('\n').length - 1 };
}
const stripComments = (s) => s.replace(/<!--[\s\S]*?-->/g, (c) => c.replace(/[^\n]/g, ''));   // keep line numbers
const spoken = (t) => String(t).replace(/\[[^\]]*\]/g, ' ').replace(/\s+/g, ' ').trim();

function parse(text, id = 'x') {
  const { meta, body, offset } = frontMatter(text), errors = [], shots = [], chapters = [];
  const lines = stripComments(body).split(/\r?\n/);
  const long = meta.format === 'long' || meta.format === 'teaser-long';
  let ch = null, sh = null, scenario = null, pendingClaim = null, pendingSay = null, ask = false;
  const err = (n, m) => errors.push({ line: n + offset + 1, msg: m });
  const needShot = (n, name) => { if (!sh) { err(n, `[${name}] before the first [img] line`); return false; } return true; };
  lines.forEach((raw, n) => {
    const l = raw.trim(); if (!l) return;
    const h = /^#\s+(.+)$/.exec(l);
    if (h) { ch = { id: chapters.length + 1, title: h[1].trim(), shots: [] }; chapters.push(ch); return; }
    if (l.startsWith('[img]')) {
      const d = l.slice(5).trim(), mv = /\{move:([^}]*)\}/.exec(d);
      sh = { n: shots.length + 1, id: String(shots.length + 1).padStart(2, '0'), desc: d.replace(/\{move:[^}]*\}/, '').trim(), move: mv ? mv[1].trim() : '', chapter: ch ? ch.id : 0, cues: [], narration: [], claims: [], evidence: [], sfx: [], notes: [], line: n + offset + 1 };
      if (ch) { ch.shots.push(sh.n); if (ch.shots.length === 1) sh.chapterStart = ch.title; }
      if (scenario) sh.scenario = scenario.id; if (ask) { sh.speaker = 'emma'; ask = false; }
      shots.push(sh); pendingClaim = null; pendingSay = null; return;
    }
    const d = DIRECTIVE.exec(l);
    if (d) {
      const name = d[1].toLowerCase(), arg = (d[2] || '').trim(), rest = (d[3] || '').trim();
      if (LONG_ONLY.has(name) && !long && name !== 'end') err(n, `[${name}] is a long-form directive: add "format: long" to the front matter`);
      switch (name) {
        case 'cue': { if (!needShot(n, name)) return; const q = /^"([^"]+)"$/.exec(arg); if (!q) { err(n, '[cue] needs the exact words in quotes: [cue "words"] picture'); return; } sh.cues.push({ phrase: q[1], desc: rest.replace(/\{move:[^}]*\}/, '').trim(), letter: 'abcdefgh'[sh.cues.length] }); return; }
        case 'music': { if (!needShot(n, name)) return; const [head, why] = arg.split('|').map((x) => x.trim()), [word, lv] = head.split(/\s+/), r = moods.resolve(word);
          if (!r) { err(n, `[music ${word}] is not a mood or emotion word (${moods.MOODS.join(' ')})`); return; }
          const level = lv !== undefined ? parseFloat(lv) : (r.level ?? 0.5); if (!(level >= 0 && level <= 1)) err(n, `music level "${lv}" must be 0 to 1`);
          sh.music = { mood: r.mood, alias: r.alias, level, why: why || '' }; return; }
        case 'tag': case 'src': case 'card': case 'sticker': case 'note': if (!needShot(n, name)) return; if (name === 'note') sh.notes.push(arg || rest); else sh[name] = arg || rest; return;
        case 'quote': { if (!needShot(n, name)) return; const q = /^(.+?)\s*\|\s*"([^"]+)"\s*$/.exec(rest); if (!q) { err(n, '[quote] needs: [quote] SPEAKER | "their exact words"'); return; } sh.quote = { speaker: q[1].trim(), text: q[2].trim() }; return; }
        case 'low': if (needShot(n, name)) sh.low = true; return;
        case 'pause': if (needShot(n, name)) sh.pause = (sh.pause || 0) + (parseFloat(arg) || 0.4); return;
        case 'say': { if (!needShot(n, name)) return; const o = {}; arg.split(/\s+/).forEach((p) => { const k = /^(voice|rate|pitch):(.+)$/.exec(p); if (k) o[k[1]] = k[2]; }); pendingSay = o; sh.say = o; if (/Emma/i.test(o.voice || '')) sh.speaker = 'emma'; return; }
        case 'sfx': if (needShot(n, name)) sh.sfx.push(arg.split(/\s+/)[0]); return;
        case 'ask': ask = true; if (sh && !sh.narration.length) { sh.speaker = 'emma'; ask = false; } return;
        case 'claim': { if (!needShot(n, name)) return; const [label, cid] = arg.split(/\s+/); if (!cfg.labels[label]) { err(n, `[claim ${label}] is not a label (${Object.keys(cfg.labels).join(', ')})`); return; } pendingClaim = { label, id: cid || '' }; return; }
        case 'evidence': { if (!needShot(n, name)) return; const p = arg.split('|').map((x) => x.trim()); sh.evidence.push({ date: p[0], source: p[1] || '', text: p[2] || '', direction: /^against/i.test(p[3] || '') ? 'against' : 'for' }); if (scenario) scenario.evidence++; return; }
        case 'meter': { if (!needShot(n, name)) return; const p = arg.split('|').map((x) => x.trim()), v = parseInt(p[0], 10); if (!(v >= 1 && v <= 5)) { err(n, '[meter n | counter-signal]: n must be 1 to 5'); return; } sh.meter = { value: v, counter: p[1] || '' }; if (scenario) scenario.meter = sh.meter; return; }
        case 'scenario': { if (!needShot(n, name)) return; const p = arg.split('|').map((x) => x.trim()); scenario = { id: `${p[0]}-${sh.n}`, when: p[0], title: p[1] || '', evidence: 0, meter: null, claims: 0, shot: sh.n }; sh.scenarioStart = scenario; sh.scenario = scenario.id; return; }
        case 'chart': case 'map': case 'timeline': case 'compare': case 'screen': case 'footage': case 'define': case 'motif': case 'silence': case 'callback': case 'recap': case 'end': case 'sticker2':
          if (needShot(n, name)) (sh[name] = sh[name] || []).push({ arg, rest }); return;
        case 'part': case 'host': case 'shot': case 'clip': case 'subs': case 'tv': case 'unless': case 'when': if (needShot(n, name)) sh[name] = arg || rest; return;
        default: err(n, `unknown directive [${name}]`); return;
      }
    }
    // narration
    if (!sh) { err(n, 'narration before the first [img] line: ' + l.slice(0, 40)); return; }
    const ent = { text: l, line: n + offset + 1 };
    if (pendingClaim) { ent.claim = pendingClaim; sh.claims.push({ ...pendingClaim, text: l }); if (pendingClaim.label === 'spec' && scenario) scenario.claims++; pendingClaim = null; }
    else if (sh.claims.length) ent.claim = sh.claims[sh.claims.length - 1];
    sh.narration.push(ent);
  });
  // per-shot text, timing, speaker
  let t = 0; const wpm = cfg.wpm;
  shots.forEach((s) => {
    s.text = s.narration.map((x) => x.text).join(' '); s.words = words(spoken(s.text)); if (!s.speaker) s.speaker = 'brian';
    const q = s.quote ? words(s.quote.text) / 2.6 + 1.5 : 0;
    s.duration = Math.max(2.5, (s.words / wpm) * 60 + (s.pause || 0) + q); s.start = t; t += s.duration; s.end = t;
  });
  chapters.forEach((c) => { c.start = shots[c.shots[0] - 1]?.start ?? 0; c.end = shots[c.shots[c.shots.length - 1] - 1]?.end ?? c.start; });
  const scenarios = []; shots.forEach((s) => { if (s.scenarioStart) scenarios.push(s.scenarioStart); });
  return { schema: 1, id, meta, format: meta.format || 'short', chapters, shots, scenarios, errors,
    metrics: { words: shots.reduce((a, s) => a + s.words, 0), seconds: Math.round(t), shots: shots.length, chapters: chapters.length } };
}
function load(id) {
  const p = path.join(projectDir(id), 'script.md'); if (!fs.existsSync(p)) throw new Error('no script: ' + p);
  return parse(fs.readFileSync(p, 'utf8'), id);
}
module.exports = { parse, load, frontMatter, spoken, DIRECTIVE };
