// Honest audio review without speech-to-text: must-listen lines, random spot-check, 1.25x second pass, gate.
const fs = require('fs'), path = require('path');
const { projectDir, readJSON, writeJSON, writeText, esc, rng, spoken: _s } = require('../core/util.cjs'), { spoken } = require('../script/parse.cjs'), cfg = require('../core/config.cjs');
const ACR = /\b[A-Z]{2,}\b/, NUM = /\d|\b(million|billion|thousand|percent|per cent)\b/i;
function flags(v, prevLabels = {}) {
  const out = []; v.shots.forEach((s) => { if (!s.text) return; const t = spoken(s.text), why = [];
    if (NUM.test(t)) why.push('number'); if (ACR.test(t)) why.push('acronym'); if (/[A-Z][a-z]+ [A-Z][a-z]+/.test(t.replace(/^[A-Z][a-z]+ /, ''))) why.push('name');
    if (s.quote) why.push('quote'); if ((s.claims || []).some((c) => c.label === 'spec')) why.push('speculation label'); if (s.say) why.push('delivery override');
    if (prevLabels[s.id] && prevLabels[s.id] !== (s.claims[0] && s.claims[0].label)) why.push('label changed');
    out.push({ shot: s.id, text: t, must: why.length > 0, why }); });
  const r = rng(v.id), rest = out.filter((x) => !x.must), n = Math.max(1, Math.ceil(rest.length * 0.1));
  const picks = new Set(); while (picks.size < Math.min(n, rest.length)) picks.add(rest[Math.floor(r() * rest.length)].shot);
  out.forEach((x) => { x.spot = picks.has(x.shot); }); return out;
}
function html(v, list) {
  const rows = list.map((x) => `<div class="row ${x.must ? 'must' : x.spot ? 'spot' : ''}" data-shot="${esc(x.shot)}"><label><input type="checkbox" data-k="${esc(x.shot)}"> <b>${esc(x.shot)}</b></label> <a href="../voice/${esc(x.shot)}.mp3" class="play">▶ play</a> <span>${esc(x.text)}</span> ${x.must ? `<em>MUST LISTEN: ${esc(x.why.join(', '))}</em>` : x.spot ? '<em>spot-check</em>' : ''}</div>`).join('');
  return `<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Audio review ${esc(v.id)}</title><style>body{font:16px/1.5 system-ui;max-width:860px;margin:0 auto;padding:16px;background:#111;color:#eee}.row{padding:8px;border-bottom:1px solid #333}.must{background:#2a1d00}.spot{background:#0d2330}em{color:#ffb02e;font-size:.85em}a{color:#8ab4f8}button{padding:10px 16px;font-size:1em}#out{white-space:pre-wrap}</style><h1>Audio review: ${esc(v.id)}</h1><p>Pass 1: play every highlighted line and every line you doubt. Pass 2: play the whole thing at 1.25x with <button onclick="speed()">speed 1.25</button>. Tick each line when it is right. Nothing ships until every line is ticked and both passes are confirmed.</p><label><input type="checkbox" id="p1"> Pass 1 done</label> <label><input type="checkbox" id="p2"> Pass 2 done (1.25x)</label>${rows}<p><button onclick="exp()">Export review.json</button></p><pre id="out"></pre><audio id="a" controls></audio><script>const K='rev-${esc(v.id)}',st=JSON.parse(localStorage.getItem(K)||'{}'),a=document.getElementById('a');document.querySelectorAll('input[type=checkbox]').forEach(c=>{const k=c.dataset.k||c.id;c.checked=!!st[k];c.onchange=()=>{st[k]=c.checked;localStorage.setItem(K,JSON.stringify(st))}});document.querySelectorAll('.play').forEach(p=>p.onclick=e=>{e.preventDefault();a.src=p.getAttribute('href');a.play()});function speed(){a.playbackRate=1.25}function exp(){const o={id:'${esc(v.id)}',date:new Date().toISOString(),pass1:!!st.p1,pass2:!!st.p2,lines:{}};${JSON.stringify(list.map((x) => x.shot))}.forEach(s=>o.lines[s]=!!st[s]);document.getElementById('out').textContent=JSON.stringify(o,null,1)}</script>`;
}
function make(v) { const list = flags(v), d = projectDir(v.id); writeText(path.join(d, 'qa', 'review', 'review.html'), html(v, list)); writeJSON(path.join(d, 'qa', 'review', 'flags.json'), list); return list; }
function check(id, v) { const f = path.join(projectDir(id), 'qa', 'audio-review.json'), r = readJSON(f); if (!r) return { ok: false, why: 'no audio-review.json: open qa/review/review.html, review, export, save it here' };
  const flagsF = readJSON(path.join(projectDir(id), 'qa', 'review', 'flags.json'), []), miss = flagsF.filter((x) => !r.lines?.[x.shot]).map((x) => x.shot);
  if (!r.pass1 || !r.pass2) return { ok: false, why: 'both passes must be confirmed' }; if (miss.length) return { ok: false, why: 'unticked lines: ' + miss.join(', ') }; return { ok: true }; }
module.exports = { flags, make, check };
