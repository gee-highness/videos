'use strict';
/* PhotoGen UI: core, shell and Compose. Views (library / queue / gallery / settings) are in views.js. */

const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const clone = o => JSON.parse(JSON.stringify(o));
const rnd = () => Math.floor(Math.random() * 2147483647);
const store = {
  get(k, d) { try { const v = localStorage.getItem('pg.' + k); return v == null ? d : JSON.parse(v); } catch { return d; } },
  set(k, v) { try { localStorage.setItem('pg.' + k, JSON.stringify(v)); } catch { /* storage unavailable: fine */ } },
};

const ICONS = {
  compose: '<path d="M4 20l4-1 11-11-3-3L5 16l-1 4z"/><path d="M14 6l3 3"/>',
  library: '<circle cx="9" cy="8" r="3.2"/><path d="M3 20c0-3.5 2.7-6 6-6s6 2.5 6 6"/><circle cx="17" cy="9" r="2.4"/><path d="M17 14c2.5 0 4 1.8 4 5"/>',
  queue: '<circle cx="12" cy="12" r="8.5"/><path d="M12 7v5l3 2"/>',
  gallery: '<rect x="3" y="4" width="18" height="16" rx="2.5"/><circle cx="9" cy="10" r="1.8"/><path d="M21 16l-5-5-8 8"/>',
  settings: '<circle cx="12" cy="12" r="3"/><path d="M19 12a7 7 0 00-.1-1.2l2-1.5-2-3.4-2.3.9a7 7 0 00-2-1.2L14.2 3h-4l-.4 2.6a7 7 0 00-2 1.2l-2.3-.9-2 3.4 2 1.5a7 7 0 000 2.4l-2 1.5 2 3.4 2.3-.9a7 7 0 002 1.2l.4 2.6h4l.4-2.6a7 7 0 002-1.2l2.3.9 2-3.4-2-1.5c.1-.4.1-.8.1-1.2z"/>',
  plus: '<path d="M12 5v14M5 12h14"/>', x: '<path d="M6 6l12 12M18 6L6 18"/>', check: '<path d="M5 12l5 5 9-10"/>',
  trash: '<path d="M4 7h16M10 11v6M14 11v6M6 7l1 13h10l1-13M9 7V4h6v3"/>', star: '<path d="M12 3l2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1L3.2 9.5l6.1-.9z"/>',
  alert: '<path d="M12 3l10 18H2L12 3z"/><path d="M12 10v5M12 18v.5"/>', dice: '<rect x="4" y="4" width="16" height="16" rx="3"/><circle cx="9" cy="9" r="1"/><circle cx="15" cy="15" r="1"/><circle cx="15" cy="9" r="1"/><circle cx="9" cy="15" r="1"/>',
  upload: '<path d="M12 16V4M7 9l5-5 5 5M4 20h16"/>', play: '<path d="M7 4l13 8-13 8z"/>', bolt: '<path d="M13 2L4 14h7l-1 8 9-12h-7z"/>',
  download: '<path d="M12 4v12M7 11l5 5 5-5M4 20h16"/>', refresh: '<path d="M20 6v5h-5M4 18v-5h5M6 9a7 7 0 0112-2l2 2M18 15a7 7 0 01-12 2l-2-2"/>', undo: '<path d="M9 14L4 9l5-5M4 9h11a5 5 0 010 10h-3"/>',
  sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M5 5l1.5 1.5M17.5 17.5L19 19M5 19l1.5-1.5M17.5 6.5L19 5"/>',
  left: '<path d="M15 5l-7 7 7 7"/>', right: '<path d="M9 5l7 7-7 7"/>', img: '<rect x="3" y="4" width="18" height="16" rx="2.5"/><circle cx="9" cy="10" r="1.8"/><path d="M21 16l-5-5-8 8"/>',
};
const icon = n => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICONS[n] || ''}</svg>`;

async function api(method, path, body, raw) {
  const opt = { method, headers: {} };
  if (raw) { opt.body = raw; opt.headers['Content-Type'] = 'application/octet-stream'; }
  else if (body !== undefined) { opt.body = JSON.stringify(body); opt.headers['Content-Type'] = 'application/json'; }
  const r = await fetch(path, opt);
  let data = {}; try { data = await r.json(); } catch { /* empty */ }
  if (!r.ok) { const e = new Error(data.error || r.statusText); e.status = r.status; e.refused = data.refused; throw e; }
  return data;
}
const safe = fn => async (...a) => { try { return await fn(...a); } catch (e) { toast(e.message, { err: true }); console.error(e); } };

/* ---------- state ---------- */
const S = {
  route: 'compose', state: null, spec: null, check: null, checkSeq: 0, checkTimer: null, jobs: [], gallery: [],
  pickerOpen: false, review: null, charOpen: null, lightbox: null, galFilter: 'all', galChar: '', prevStatus: {},
};
const ASPECTS = {
  '2:3': { S: [448, 672], M: [512, 768], L: [640, 960] }, '3:4': { S: [432, 576], M: [576, 768], L: [672, 896] },
  '1:1': { S: [448, 448], M: [512, 512], L: [640, 640] }, '3:2': { S: [672, 448], M: [768, 512], L: [960, 640] },
  '16:9': { S: [640, 360], M: [768, 432], L: [960, 544] },
};
const CAMERA_CHIPS = ['35mm photo', '85mm portrait lens', 'close-up portrait', 'medium shot', 'full body shot', 'eye level', 'low angle', 'shallow depth of field', 'candid photo'];
const LIGHT_CHIPS = ['golden hour', 'soft window light', 'overcast daylight', 'studio softbox', 'neon night', 'backlit', 'candlelight'];
const EXPRESSIONS = ['smiling', 'laughing', 'neutral', 'serious', 'sad', 'surprised', 'angry', 'sultry', 'shy', 'winking'];
const MODELS = [
  ['auto', 'Automatic', 'Best installed model for what you asked'],
  ['klein', 'FLUX.2 klein', 'Best likeness: uses your saved faces, pose and location photos directly'],
  ['zimage', 'Z-Image Turbo', 'Maximum realism from text only. Cannot use saved faces'],
  ['realistic', 'Realistic Vision (SD 1.5)', 'Fast photoreal model that handles adult and nude subjects. The face comes from the description, not your saved photos'],
  ['sd15', 'SD 1.5 (light)', 'Lightest and fastest to set up. Lower realism, face is swapped in afterwards'],
];
const ROLES = [['', 'Choose what it\'s for…'], ['pose', 'Pose'], ['location_inspiration', 'Location: inspiration'], ['location_exact', 'Location: exact place'], ['location_layout', 'Location: same layout'], ['outfit', 'Outfit / style']];

const newSpec = () => ({
  id: '', title: '', characters: [], prompt: { subject: '', scene: '', camera: '', lighting: '', extra: '', override: '' }, refs: [],
  output: { width: 512, height: 768, count: 1 }, sampling: { sampler: 'dpmpp_2m_karras', steps: 25, cfg: 5.5, seed: rnd() },
  post: { identity_lock: true, face_restore: 'codeformer', restore_fidelity: 0.7, upscale: 'none', verify_likeness: true, auto_retry: 0 }, model: 'auto', allow_anonymous: false, notes: '',
});
function setPath(o, path, v) { const k = path.split('.'); for (let i = 0; i < k.length - 1; i++) o = o[k[i]]; o[k[k.length - 1]] = v; }
const charBy = slug => (S.state?.characters || []).find(c => c.slug === slug);
const refMeta = id => (S.state?.refs || []).find(r => r.id === id);
const poseMeta = () => { const r = S.spec.refs.find(r => r.role === 'pose'); return r ? refMeta(r.id) : null; };
const fmtMin = m => m < 1 ? '< 1 min' : m < 60 ? `~${Math.round(m)} min` : `~${Math.floor(m / 60)} h ${String(Math.round(m % 60)).padStart(2, '0')} min`;
const fmtSec = s => { s = Math.round(s); return s >= 3600 ? `${Math.floor(s / 3600)}h ${Math.floor(s % 3600 / 60)}m` : s >= 60 ? `${Math.floor(s / 60)}m ${s % 60}s` : `${s}s`; };

/* ---------- toasts / modal ---------- */
function toast(msg, o = {}) {
  const el = document.createElement('div'); el.className = 'toast' + (o.err ? ' err' : '');
  el.innerHTML = `<span>${esc(msg)}</span>` + (o.action ? `<button class="btn sm">${esc(o.action.label)}</button>` : '');
  if (o.action) el.querySelector('button').onclick = () => { o.action.fn(); el.remove(); };
  $('#toasts').append(el); setTimeout(() => el.remove(), o.ms || (o.err ? 7000 : 4500));
}
function openModal(html, o = {}) { const m = $('#modal'); m.innerHTML = `<div class="scrim" data-act="scrim">${html}</div>`; m.dataset.kind = o.kind || ''; const f = $('[autofocus]', m); if (f) f.focus(); }
function closeModal() { $('#modal').innerHTML = ''; $('#modal').dataset.kind = ''; S.review = null; S.lightbox = null; S.charOpen = null; }

/* ---------- boot ---------- */
async function loadState() { S.state = await api('GET', '/api/state'); S.jobs = S.state.jobs; }
async function boot() {
  const theme = store.get('theme', ''); if (theme) document.documentElement.dataset.theme = theme;
  S.spec = Object.assign(newSpec(), store.get('spec', null) || {});
  S.spec.post = Object.assign(newSpec().post, S.spec.post);
  S.route = (location.hash.replace('#/', '') || 'compose');
  await safe(loadState)();
  render();
  connectEvents();
  scheduleCheck(0);
  setInterval(() => safe(async () => { const st = await api('GET', '/api/state'); S.state.ram = st.ram; paintTop(); })(), 15000);
}
function connectEvents() {
  const es = new EventSource('/api/events');
  es.onmessage = ev => {
    const jobs = JSON.parse(ev.data).jobs; S.jobs = jobs;
    for (const j of jobs) {
      const was = S.prevStatus[j.id];
      if (was && was !== j.status) {
        if (j.status === 'done') { toast(`${j.kind === 'video' ? 'Video' : j.mode === 'draft' ? 'Draft' : 'Image'} finished: ${j.title || ''}`, { action: { label: 'View', fn: () => go('gallery') } }); notifyDone(j); safe(refreshGallery)(); }
        if (j.status === 'error') toast('Render failed: ' + j.error, { err: true });
      }
      S.prevStatus[j.id] = j.status;
    }
    paintNav(); if (S.route === 'queue') paintQueue();
  };
}
function notifyDone(j) { try { if (S.state.settings.notify && Notification.permission === 'granted') new Notification('PhotoGen', { body: `Finished: ${j.title || j.id}` }); } catch { /* unsupported */ } }

/* ---------- shell ---------- */
const NAV = [['compose', 'Create'], ['library', 'People'], ['queue', 'Queue'], ['gallery', 'Gallery'], ['settings', 'Settings']];
function go(route) { S.route = route; location.hash = '#/' + route; closeModal(); render(); }
window.addEventListener('hashchange', () => { const r = location.hash.replace('#/', ''); if (r && r !== S.route && NAV.some(n => n[0] === r)) { S.route = r; render(); } });

function render() {
  $('#app').innerHTML = `
    <nav class="nav" aria-label="Main"><div class="logo" aria-hidden="true">P</div><div id="navbtns"></div><div class="sp"></div></nav>
    <header class="top" id="top"></header>
    <main class="main" id="main"></main>`;
  paintNav(); paintTop();
  const v = { compose: mountCompose, library: mountLibrary, queue: mountQueue, gallery: mountGallery, settings: mountSettings }[S.route] || mountCompose;
  v();
}
function paintNav() {
  const active = S.jobs.filter(j => j.status === 'running' || j.status === 'queued').length;
  const el = $('#navbtns'); if (!el) return;
  el.innerHTML = NAV.map(([k, l]) => `<button data-act="nav" data-route="${k}" class="${S.route === k ? 'on' : ''}" aria-label="${l}" ${S.route === k ? 'aria-current="page"' : ''}>${icon({ compose: 'compose', library: 'library', queue: 'queue', gallery: 'gallery', settings: 'settings' }[k])}<span>${l}</span>${k === 'queue' && active ? `<i class="dot">${active}</i>` : ''}</button>`).join('');
  el.style.display = 'contents';
}
function paintTop() {
  const el = $('#top'); if (!el || !S.state) return;
  const e = S.state.engine, r = S.state.ram, used = r.total_gb ? (1 - r.available_gb / r.total_gb) : 0;
  const titles = { compose: 'Create an image', library: 'People', queue: 'Queue', gallery: 'Gallery', settings: 'Settings' };
  el.innerHTML = `<h1>${titles[S.route]}</h1><div class="grow"></div>
    ${e.demo ? `<span class="badge" title="The real image engine isn't installed yet. Images are placeholders.">DEMO ENGINE</span>` : `<span class="chip ok">${esc(e.label)}</span>`}
    <div class="row hide-sm" title="RAM in use: ${(r.total_gb - r.available_gb).toFixed(1)} of ${r.total_gb} GB"><span class="small muted">RAM</span><div class="gauge ${used > .9 ? 'crit' : used > .75 ? 'hot' : ''}"><div style="width:${Math.round(used * 100)}%"></div></div></div>
    <button class="btn ghost iconbtn" data-act="theme" aria-label="Toggle theme" title="Toggle light/dark">${icon('sun')}</button>`;
}

/* ================= COMPOSE ================= */
function mountCompose() {
  $('#main').innerHTML = `<div class="page">
    ${S.state.engine.demo ? `<div class="demo" style="margin-bottom:14px">Demo mode: the real image engine isn't installed yet, so renders produce placeholder pictures. Everything else (people, references, questions, review, queue) works exactly as it will with real images. See <a href="#/settings" style="color:inherit"><b>Settings → Setup</b></a>.</div>` : ''}
    <div class="compose">
      <section class="stack"><div class="card sec" id="c-who"></div><div class="card sec" id="c-size"></div></section>
      <section class="stack"><div id="c-board"></div><div class="stack" id="c-qs"></div></section>
      <section class="stack"><div class="card sec" id="c-prompt"></div><div class="card sec" id="c-refs"></div></section>
    </div></div><div class="bar" id="c-bar"></div>`;
  paintPrompt(); paintAllCompose();
}
function paintAllCompose() { paintWho(); paintSize(); paintBoard(); paintRefs(); paintQs(); paintBar(); }

function paintWho() {
  const el = $('#c-who'); if (!el) return;
  const chars = S.state.characters, sel = S.spec.characters, pm = poseMeta();
  const multi = sel.length > 1 || (pm && pm.people > 1);
  const rows = sel.map((c, i) => {
    const p = charBy(c.slug);
    if (!p) return `<div class="charrow"><div class="avatar">?</div><div><b>${esc(c.slug)}</b><div class="small" style="color:var(--bad)">no longer in library</div></div><button class="btn ghost iconbtn" data-act="rmchar" data-i="${i}" aria-label="Remove">${icon('x')}</button></div>`;
    const n = Math.max(sel.length, pm ? pm.people : 0);
    return `<div class="charrow">
      ${p.cover ? `<img class="avatar" src="${p.cover}" alt="">` : `<div class="avatar">${esc(p.name[0])}</div>`}
      <div class="grow"><b>${esc(p.name)}</b><div class="small muted">${p.health.usable} usable photo${p.health.usable === 1 ? '' : 's'}</div></div>
      <button class="btn ghost iconbtn" data-act="rmchar" data-i="${i}" aria-label="Remove ${esc(p.name)}">${icon('x')}</button>
      <div class="ctl">
        ${multi ? `<div class="field"><label>Position (left → right)</label><select data-bind="characters.${i}.pose_slot" data-type="slot">
          <option value="">Auto</option>${Array.from({ length: n }, (_, k) => `<option value="${k}" ${c.pose_slot === k ? 'selected' : ''}>${k + 1}</option>`).join('')}</select></div>` : ''}
        <div class="field" ${multi ? '' : 'style="grid-column:1/3"'}><label>Likeness strength <span data-out>${Math.round(c.identity_strength * 100)}%</span></label>
          <input type="range" min="0" max="1" step="0.05" value="${c.identity_strength}" data-bind="characters.${i}.identity_strength" data-type="num" data-fmt="pct"></div>
      </div></div>`;
  }).join('');
  const free = chars.filter(c => !sel.some(s => s.slug === c.slug));
  el.innerHTML = `<h3>Who</h3><div class="col">${rows || `<div class="hint">${chars.length ? 'Pick who is in the image.' : 'No saved people yet. Add photos of someone so their face can be used.'}</div>`}
    ${S.spec.allow_anonymous ? `<span class="chip warn">Anonymous people allowed <button class="btn ghost sm" style="padding:0 4px" data-act="noanon" aria-label="Disallow">${icon('x')}</button></span>` : ''}
    ${chars.length ? `<button class="btn" data-act="picker">${icon('plus')} ${free.length ? 'Add person' : 'Everyone is added'}</button>` : `<button class="btn primary" data-act="nav" data-route="library">${icon('upload')} Add photos of someone</button>`}
    ${S.pickerOpen && free.length ? `<div class="picker">${free.map(c => `<button class="pick" data-act="addchar" data-slug="${c.slug}">${c.cover ? `<img class="avatar" src="${c.cover}" alt="">` : `<div class="avatar">${esc(c.name[0])}</div>`}<span>${esc(c.name)}</span></button>`).join('')}</div>` : ''}</div>`;
}

function paintSize() {
  const el = $('#c-size'); if (!el) return;
  const o = S.spec.output;
  const cur = Object.entries(ASPECTS).find(([, t]) => Object.values(t).some(([w, h]) => w === o.width && h === o.height));
  const tier = cur ? Object.entries(cur[1]).find(([, [w, h]]) => w === o.width && h === o.height)[0] : 'M';
  el.innerHTML = `<h3>Shape &amp; count</h3><div class="col">
    <div class="seg" role="group" aria-label="Aspect ratio">${Object.keys(ASPECTS).map(a => `<button data-act="aspect" data-a="${a}" class="${cur && cur[0] === a ? 'on' : ''}">${a}</button>`).join('')}</div>
    <div class="row between"><div class="seg" role="group" aria-label="Size">${[['S', 'Small'], ['M', 'Standard'], ['L', 'Large']].map(([k, l]) => `<button data-act="tier" data-t="${k}" class="${tier === k ? 'on' : ''}">${l}</button>`).join('')}</div><span class="small muted mono">${o.width}×${o.height}</span></div>
    <div class="row between"><span class="muted">Images</span><div class="row"><button class="btn sm iconbtn" data-act="count" data-d="-1" aria-label="Fewer">−</button><b style="min-width:20px;text-align:center">${o.count}</b><button class="btn sm iconbtn" data-act="count" data-d="1" aria-label="More">+</button></div></div>
    <div class="field"><label for="m-model">Model</label><select id="m-model" data-bind="model">${MODELS.map(([v, l]) => { const r = S.state.models_ready?.[v]; return `<option value="${v}" ${S.spec.model === v || (!S.spec.model && v === 'auto') ? 'selected' : ''}>${l}${r && !r.ready ? ' (not installed)' : ''}</option>`; }).join('')}</select>
      <div class="hint">${esc((MODELS.find(m => m[0] === (S.spec.model || 'auto')) || MODELS[0])[2])}</div></div>
    <div class="hint">Bigger and more images take much longer on this machine.</div></div>`;
}

function chipPositions() {
  const W = S.spec.output.width, H = S.spec.output.height, pm = poseMeta();
  const sel = S.spec.characters, n = Math.max(1, pm ? pm.people : sel.length || 1);
  const fh = Math.min(0.82 * H, W / n * 2.1), y = (0.5 * H - fh / 2 + 0.07 * fh) / H;
  const mirror = S.spec.refs.find(r => r.role === 'pose')?.mirror;
  return sel.map((c, i) => { const slot = c.pose_slot ?? i; let x = (slot + 0.5) / n; if (mirror) x = 1 - x; return { c, x: Math.min(.92, Math.max(.08, x)), y: Math.max(.1, y - .04) }; });
}
function paintBoard() {
  const el = $('#c-board'); if (!el) return;
  const { width: W, height: H } = S.spec.output, pose = S.spec.refs.find(r => r.role === 'pose'), pm = pose && refMeta(pose.id);
  const loc = S.spec.refs.find(r => r.role && r.role.startsWith('location') && refMeta(r.id));
  const lm = loc && refMeta(loc.id), exact = S.spec.refs.find(r => r.role === 'location_exact' && r.box);
  const chips = chipPositions().map(({ c, x, y }) => { const p = charBy(c.slug); return p ? `<div class="chipface" style="left:${x * 100}%;top:${y * 100}%">${p.cover ? `<img class="avatar" src="${p.cover}" alt="">` : `<div class="avatar">${esc(p.name[0])}</div>`}<span>${esc(p.name)}</span></div>` : ''; }).join('');
  el.innerHTML = `<div class="boardwrap"><div class="board" id="board" style="aspect-ratio:${W}/${H};width:min(100%,calc(62vh * ${W} / ${H}))" data-dropref>
    <div class="grid"></div>
    ${lm ? `<img class="layer loc" src="${lm.url}" alt="Location reference">` : ''}
    ${pose && pm ? `<img class="layer sk" src="/api/refs/${pose.id}/skeleton?w=${W}&h=${H}&mirror=${pose.mirror ? 1 : 0}&p=${pm.people}" alt="Pose skeleton">` : ''}
    ${chips}
    ${!lm && !pose && !S.spec.characters.length ? `<div class="ph"><div>${icon('img')}<p style="margin-top:8px">This is your composition board.<br>Add people and references and they appear here.</p></div></div>` : ''}
    ${exact ? `<div class="place" id="place" style="left:${exact.box[0] * 100}%;top:${exact.box[1] * 100}%;width:${exact.box[2] * 100}%;height:${exact.box[3] * 100}%"><span>Person goes here</span></div>` : ''}
  </div></div><div class="small muted" style="text-align:center;margin-top:8px">${W}×${H}${pose && pm && pm.people === 0 ? ' · tell me how many people are in the pose photo' : ''}</div>`;
  bindPlace();
}
function bindPlace() {
  const pl = $('#place'), board = $('#board'); if (!board) return;
  const ref = S.spec.refs.find(r => r.role === 'location_exact');
  if (ref && !pl) { // no box yet (or it was lost): draw one by dragging anywhere on the board
    board.style.cursor = 'crosshair'; board.style.touchAction = 'none';
    board.onpointerdown = e => {
      e.preventDefault(); board.setPointerCapture(e.pointerId);
      const r = board.getBoundingClientRect(), x0 = (e.clientX - r.left) / r.width, y0 = (e.clientY - r.top) / r.height, clamp = v => Math.min(1, Math.max(0, v));
      board.onpointermove = m => {
        const x1 = clamp((m.clientX - r.left) / r.width), y1 = clamp((m.clientY - r.top) / r.height);
        ref.box = [Math.min(x0, x1), Math.min(y0, y1), Math.max(.08, Math.abs(x1 - x0)), Math.max(.08, Math.abs(y1 - y0))];
        ref.box[2] = Math.min(ref.box[2], 1 - ref.box[0]); ref.box[3] = Math.min(ref.box[3], 1 - ref.box[1]);
        board.querySelector('.drawbox')?.remove();
        board.insertAdjacentHTML('beforeend', `<div class="place drawbox" style="left:${ref.box[0] * 100}%;top:${ref.box[1] * 100}%;width:${ref.box[2] * 100}%;height:${ref.box[3] * 100}%;pointer-events:none"></div>`);
      };
      board.onpointerup = () => { board.onpointermove = board.onpointerup = null; if (ref.box) specChanged(true); };
    };
    return;
  }
  if (!pl) return;
  pl.onpointerdown = e => {
    e.preventDefault(); pl.setPointerCapture(e.pointerId);
    const r = board.getBoundingClientRect(), b = [...ref.box], resize = e.offsetX > pl.offsetWidth - 16 && e.offsetY > pl.offsetHeight - 16, sx = e.clientX, sy = e.clientY;
    pl.onpointermove = m => {
      const dx = (m.clientX - sx) / r.width, dy = (m.clientY - sy) / r.height;
      if (resize) { ref.box = [b[0], b[1], Math.min(1 - b[0], Math.max(.08, b[2] + dx)), Math.min(1 - b[1], Math.max(.08, b[3] + dy))]; }
      else ref.box = [Math.min(1 - b[2], Math.max(0, b[0] + dx)), Math.min(1 - b[3], Math.max(0, b[1] + dy)), b[2], b[3]];
      Object.assign(pl.style, { left: ref.box[0] * 100 + '%', top: ref.box[1] * 100 + '%', width: ref.box[2] * 100 + '%', height: ref.box[3] * 100 + '%' });
    };
    pl.onpointerup = () => { pl.onpointermove = null; specChanged(); };
  };
}

function paintPrompt() {
  const flux = S.state.engine.active === 'sdcpp' && !['sd15', 'realistic'].includes(S.spec.model);
  const el = $('#c-prompt'); if (!el) return; const p = S.spec.prompt;
  const chips = (target, list) => `<div class="row wrap" style="gap:5px">${list.map(v => `<button class="chip" data-act="chip" data-target="${target}" data-val="${esc(v)}">+ ${esc(v)}</button>`).join('')}</div>`;
  el.innerHTML = `<h3>What</h3><div class="col" style="gap:12px">
    <div class="field"><label for="p-subject">Who is doing what <span class="faint">(outfit, expression, action)</span></label><textarea id="p-subject" data-bind="prompt.subject" placeholder="wearing a white linen dress, laughing, looking at the camera">${esc(p.subject)}</textarea></div>
    <div class="field"><label>Expressions <span class="faint">(pick several: one image each, same scene and seed, the same face on all)</span></label>
      <div class="row wrap" style="gap:5px">${EXPRESSIONS.map(v => `<button class="chip ${(S.spec.expressions || []).includes(v) ? 'on' : ''}" aria-pressed="${(S.spec.expressions || []).includes(v)}" data-act="expr" data-val="${v}">${v}</button>`).join('')}</div></div>
    <div class="field"><label for="p-scene">Place &amp; mood</label><input type="text" id="p-scene" data-bind="prompt.scene" value="${esc(p.scene)}" placeholder="beach at golden hour"></div>
    <div class="field"><label for="p-camera">Camera &amp; framing</label><input type="text" id="p-camera" data-bind="prompt.camera" value="${esc(p.camera)}" placeholder="35mm photo, medium shot">${chips('prompt.camera', CAMERA_CHIPS)}</div>
    <div class="field"><label for="p-light">Lighting</label><input type="text" id="p-light" data-bind="prompt.lighting" value="${esc(p.lighting)}" placeholder="warm backlight">${chips('prompt.lighting', LIGHT_CHIPS)}</div>
    <details><summary>Advanced</summary><div class="col" style="margin-top:8px">
      ${flux ? `<div class="hint">FLUX.2 / Z-Image use fixed settings (4–8 steps, no sampler, CFG or avoid-list). Those controls are hidden because they would do nothing.</div>` : ''}
      <div class="field"><label>Extra details</label><input type="text" data-bind="prompt.extra" value="${esc(p.extra)}"></div>
${flux ? '' : `      <div class="field"><label>Avoid (negative prompt)</label><textarea data-bind="prompt.negative" placeholder="(default list is used)">${esc(p.negative ?? S.check?.spec.prompt.negative ?? '')}</textarea></div>`}
${flux ? '' : `      <div class="row"><div class="field grow"><label>Sampler</label><select data-bind="sampling.sampler">${['dpmpp_2m_karras', 'euler_a', 'ddim'].map(s => `<option ${S.spec.sampling.sampler === s ? 'selected' : ''}>${s}</option>`).join('')}</select></div>
        <div class="field grow"><label>Steps <span data-out>${S.spec.sampling.steps}</span></label><input type="range" min="10" max="50" value="${S.spec.sampling.steps}" data-bind="sampling.steps" data-type="num"></div></div>
      <div class="field"><label>Prompt adherence (CFG) <span data-out>${S.spec.sampling.cfg}</span></label><input type="range" min="2" max="12" step="0.5" value="${S.spec.sampling.cfg}" data-bind="sampling.cfg" data-type="num"></div>`}
      <div class="row"><div class="field grow"><label>Seed</label><input type="number" data-bind="sampling.seed" data-type="num" value="${S.spec.sampling.seed}"></div><button class="btn iconbtn" style="margin-top:18px" data-act="dice" aria-label="New random seed">${icon('dice')}</button></div>
      <div class="field"><label>Upscale the final</label><select data-bind="post.upscale">${[['none', 'No'], ['1.5x', '1.5x'], ['2x', '2x']].map(([v, l]) => `<option value="${v}" ${S.spec.post.upscale === v ? 'selected' : ''}>${l}</option>`).join('')}</select></div>
      <div class="row between"><div><label class="muted">Check the face matches afterwards</label><div class="hint">Scores the result against the saved person (needs the real face model)</div></div><button class="sw ${S.spec.post.verify_likeness ? 'on' : ''}" data-act="togglepost" data-k="verify_likeness" role="switch" aria-checked="${!!S.spec.post.verify_likeness}" aria-label="Likeness check"></button></div>
      <div class="field"><label>If the face doesn't match, try again up to</label><select data-bind="post.auto_retry" data-type="num">${[0, 1, 2].map(n => `<option value="${n}" ${S.spec.post.auto_retry === n ? 'selected' : ''}>${n === 0 ? 'Never' : n + (n > 1 ? ' times' : ' time')}</option>`).join('')}</select></div>
${flux ? '' : `      <div class="row between"><div><label class="muted">Fast mode (SD 1.5 only)</label><div class="hint">About 3x quicker, slightly less fine detail</div></div><button class="sw ${S.spec.sampling.fast ? 'on' : ''}" data-act="togglefast" role="switch" aria-checked="${!!S.spec.sampling.fast}" aria-label="Fast mode"></button></div>
      <div class="row between"><label class="muted">Lock the face to the saved person after rendering</label><button class="sw ${S.spec.post.identity_lock ? 'on' : ''}" data-act="togglepost" data-k="identity_lock" role="switch" aria-checked="${S.spec.post.identity_lock}" aria-label="Identity lock"></button></div>
      <div class="field"><label>Face cleanup</label><select data-bind="post.face_restore">${['none', 'codeformer', 'gfpgan'].map(s => `<option ${S.spec.post.face_restore === s ? 'selected' : ''}>${s}</option>`).join('')}</select></div>`}
      <div class="field"><label>Write the whole prompt yourself <span class="faint">(replaces the assembled one)</span></label><textarea data-bind="prompt.override">${esc(p.override)}</textarea></div>
    </div></details></div>`;
}

function paintRefs() {
  const el = $('#c-refs'); if (!el) return;
  const inSpec = new Set(S.spec.refs.map(r => r.id)), spare = (S.state.refs || []).filter(r => !inSpec.has(r.id)).slice(0, 8);
  const cards = S.spec.refs.map((r, i) => {
    const m = refMeta(r.id); if (!m) return `<div class="refcard"><div></div><div style="color:var(--bad)">Missing reference</div><button class="btn ghost iconbtn" data-act="rmref" data-i="${i}">${icon('x')}</button></div>`;
    return `<div class="refcard"><img class="th" src="${m.url}" alt="${esc(m.name)}">
      <div class="col" style="gap:6px"><div class="small muted" style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${esc(m.name)}</div>
        <select data-bind="refs.${i}.role" data-type="role" aria-label="Reference role">${ROLES.map(([v, l]) => `<option value="${v}" ${(r.role || '') === v ? 'selected' : ''}>${l}</option>`).join('')}</select></div>
      <button class="btn ghost iconbtn" data-act="rmref" data-i="${i}" aria-label="Remove reference">${icon('x')}</button>
      ${r.role ? `<div class="more">${S.state.engine.active === 'sdcpp' && S.spec.model !== 'sd15' ? '' : `<div class="field"><label>Influence <span data-out>${Math.round(r.strength * 100)}%</span></label><input type="range" min="0" max="1" step="0.05" value="${r.strength}" data-bind="refs.${i}.strength" data-type="num" data-fmt="pct"></div>`}
        ${r.role === 'pose' ? `<div class="field"><label>People in this photo</label><div class="row"><button class="btn sm iconbtn" data-act="people" data-id="${m.id}" data-d="-1">−</button><b style="min-width:20px;text-align:center">${m.people || '?'}</b><button class="btn sm iconbtn" data-act="people" data-id="${m.id}" data-d="1">+</button></div></div>
          <div class="field"><label>Body shown</label><select data-act-change="body" data-id="${m.id}">${['unknown', 'full', 'half', 'head'].map(b => `<option ${m.body === b ? 'selected' : ''}>${b}</option>`).join('')}</select></div>
          <div class="row"><button class="sw ${r.mirror ? 'on' : ''}" data-act="mirror" data-i="${i}" role="switch" aria-checked="${!!r.mirror}" aria-label="Mirror pose"></button><span class="small muted">Mirror pose</span></div>` : ''}
        ${r.role === 'location_exact' ? `<div class="hint" style="grid-column:1/3">Drag the blue box on the board to where the person should stand. (No box? Drag anywhere on the board to draw one.)</div>` : ''}</div>` : ''}
    </div>`;
  }).join('');
  el.innerHTML = `<h3>References</h3><div class="col">${cards}
    <div class="drop" data-act="pickref" tabindex="0" role="button" data-dropref><b>Drop images here</b> or click<div class="small">pose, location or outfit photos</div></div>
    ${spare.length ? `<div><div class="small muted" style="margin-bottom:5px">Use again</div><div class="row wrap">${spare.map(r => `<button data-act="reuseref" data-id="${r.id}" title="${esc(r.name)}" style="border:0;padding:0;background:none;cursor:pointer"><img src="${r.url}" alt="${esc(r.name)}" style="width:48px;height:60px;object-fit:cover;border-radius:6px;border:1px solid var(--line)"></button>`).join('')}</div></div>` : ''}</div>`;
}

function paintQs() {
  const el = $('#c-qs'); if (!el) return; const c = S.check;
  if (!c) { el.innerHTML = ''; return; }
  const qs = c.questions.map((q, qi) => ({ q, qi }));
  const block = qs.filter(x => x.q.severity === 'block'), warn = qs.filter(x => x.q.severity !== 'block');
  const card = ({ q, qi }) => `<div class="qcard ${q.severity}"><div class="q">${icon('alert')}<span>${esc(q.text)}</span></div>${q.options.length ? `<div class="opts">${q.options.map((o, oi) => `<button class="btn sm ${q.severity === 'block' ? 'primary' : ''}" data-act="answer" data-q="${qi}" data-o="${oi}">${esc(o.label)}</button>`).join('')}</div>` : ''}</div>`;
  el.innerHTML = (block.length ? `<h3 id="needs" style="color:var(--warn)">I need to know before generating</h3>${block.map(card).join('')}` : '') + (warn.length ? `<h3>Heads up</h3>${warn.map(card).join('')}` : '');
}

function paintBar() {
  const el = $('#c-bar'); if (!el) return; const c = S.check;
  if (!c) { el.innerHTML = `<span class="status wait"><i></i> Checking…</span>`; return; }
  const ok = c.blocking === 0, f = c.estimate.final, d = c.estimate.draft;
  el.innerHTML = `<div class="status ${ok ? '' : 'wait'}"><i></i>${ok ? 'Ready to review' : `${c.blocking} question${c.blocking > 1 ? 's' : ''} to answer`}</div>
    <span class="chip" title="Estimated on this machine">Draft ${c.engine.demo ? '(instant in demo)' : fmtMin(d.minutes)}</span><span class="chip">Final ${c.engine.demo ? '(instant in demo)' : fmtMin(f.minutes)}</span><span class="chip hide-sm">RAM ~${f.peak_ram_gb} GB</span>
    <div class="grow"></div>
    ${ok ? '' : `<button class="btn" data-act="scrollq">Show questions</button>`}
    <button class="btn" data-act="clearspec" title="Start over">Clear</button>
    <button class="btn primary lg" data-act="review" ${ok ? '' : 'disabled'}>${icon('check')} Review &amp; generate</button>`;
}

/* ---------- compose logic ---------- */
function specChanged(structural) {
  store.set('spec', S.spec);
  if (structural) paintAllCompose(); else { paintBoard(); }
  scheduleCheck();
}
function scheduleCheck(delay = 300) { clearTimeout(S.checkTimer); S.checkTimer = setTimeout(runCheck, delay); }
async function runCheck() {
  const seq = ++S.checkSeq;
  try {
    const r = await api('POST', '/api/spec/check', { spec: S.spec });
    if (seq !== S.checkSeq) return;
    S.check = r;
    if (!S.spec.id) S.spec.id = r.spec.id;
    store.set('spec', S.spec);
    paintQs(); paintBar(); if (S.review) paintReview();
  } catch (e) { if (seq === S.checkSeq) toast('Check failed: ' + e.message, { err: true }); }
  return S.check;
}

document.addEventListener('input', e => {
  const b = e.target.closest('[data-bind]'); if (!b || !S.spec) return;
  let v = b.type === 'checkbox' ? b.checked : b.value;
  const t = b.dataset.type;
  if (t === 'num') v = parseFloat(v); if (t === 'slot') v = v === '' ? null : parseInt(v); if (t === 'role') v = v || null;
  setPath(S.spec, b.dataset.bind, v);
  const out = b.parentElement.querySelector('[data-out]'); if (out) out.textContent = b.dataset.fmt === 'pct' ? Math.round(v * 100) + '%' : v;
  if (/^refs\.\d+\.role$/.test(b.dataset.bind) && v === 'location_exact') { const r = S.spec.refs[+b.dataset.bind.split('.')[1]]; if (!r.box) r.box = [.3, .4, .4, .5]; }
  const struct = /pose_slot|\.role$|output\.|^model$/.test(b.dataset.bind);
  if (S.review && b.closest('#modal')) { store.set('spec', S.spec); scheduleCheck(); return; }
  specChanged(struct);
});
document.addEventListener('change', safe(async e => {
  const b = e.target.closest('[data-act-change="body"]'); if (!b) return;
  await api('PATCH', '/api/refs/' + b.dataset.id, { body: b.value }); await loadState(); paintAllCompose(); scheduleCheck();
}));

const actions = {
  nav: el => go(el.dataset.route),
  theme: () => { const cur = document.documentElement.dataset.theme || (matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark'); const n = cur === 'dark' ? 'light' : 'dark'; document.documentElement.dataset.theme = n; store.set('theme', n); },
  scrim: (el, e) => { if (e.target === el) closeModal(); },
  close: () => closeModal(),
  picker: () => { S.pickerOpen = !S.pickerOpen; paintWho(); },
  addchar: el => { S.spec.characters.push({ slug: el.dataset.slug, pose_slot: null, identity_strength: 0.8 }); S.pickerOpen = false; specChanged(true); },
  rmchar: el => { S.spec.characters.splice(+el.dataset.i, 1); specChanged(true); },
  noanon: () => { S.spec.allow_anonymous = false; specChanged(true); },
  aspect: el => { const a = ASPECTS[el.dataset.a]; const cur = tierNow(); [S.spec.output.width, S.spec.output.height] = a[cur]; specChanged(true); },
  tier: el => { const cur = Object.entries(ASPECTS).find(([, t]) => Object.values(t).some(([w, h]) => w === S.spec.output.width && h === S.spec.output.height)); const a = ASPECTS[cur ? cur[0] : '2:3']; [S.spec.output.width, S.spec.output.height] = a[el.dataset.t]; specChanged(true); },
  count: el => { S.spec.output.count = Math.min(8, Math.max(1, S.spec.output.count + +el.dataset.d)); specChanged(true); },
  expr: el => { const v = el.dataset.val, cur = S.spec.expressions || []; S.spec.expressions = cur.includes(v) ? cur.filter(x => x !== v) : [...cur, v]; if (S.spec.expressions.length) S.spec.output.count = S.spec.expressions.length; paintPrompt && paintPrompt(); specChanged(false); },
  chip: el => { const t = el.dataset.target, [a, b] = t.split('.'); const cur = S.spec[a][b].trim(); S.spec[a][b] = cur ? cur.replace(/,\s*$/, '') + ', ' + el.dataset.val : el.dataset.val; const inp = $(`[data-bind="${t}"]`); if (inp) inp.value = S.spec[a][b]; specChanged(false); },
  dice: () => { S.spec.sampling.seed = rnd(); paintPrompt(); specChanged(false); },
  togglefast: () => { S.spec.sampling.fast = !S.spec.sampling.fast; paintPrompt(); specChanged(false); },
  togglepost: el => { S.spec.post[el.dataset.k] = !S.spec.post[el.dataset.k]; paintPrompt(); specChanged(false); },
  pickref: () => pickFiles(async files => { for (const f of files) await addRef(f); }),
  reuseref: el => { S.spec.refs.push({ id: el.dataset.id, role: null, strength: 0.8, box: null, mirror: false }); specChanged(true); },
  rmref: el => { S.spec.refs.splice(+el.dataset.i, 1); specChanged(true); },
  mirror: el => { const r = S.spec.refs[+el.dataset.i]; r.mirror = !r.mirror; specChanged(true); },
  people: safe(async el => { const m = refMeta(el.dataset.id); await api('PATCH', '/api/refs/' + m.id, { people: Math.max(0, (m.people || 0) + +el.dataset.d) }); await loadState(); paintAllCompose(); scheduleCheck(); }),
  answer: safe(async el => {
    const o = S.check.questions[+el.dataset.q].options[+el.dataset.o];
    S.spec = await api('POST', '/api/spec/patch', { spec: S.spec, patch: o.patch }); await loadState(); store.set('spec', S.spec); paintAllCompose(); scheduleCheck(0);
  }),
  scrollq: () => $('#needs')?.scrollIntoView({ behavior: 'smooth', block: 'center' }),
  clearspec: () => { const old = clone(S.spec); S.spec = newSpec(); store.set('spec', S.spec); S.check = null; paintPrompt(); paintAllCompose(); scheduleCheck(0); toast('Cleared.', { action: { label: 'Undo', fn: () => { S.spec = old; store.set('spec', old); paintPrompt(); paintAllCompose(); scheduleCheck(0); } } }); },
  review: safe(async () => { await runCheck(); if (S.check.blocking) return toast('Answer the open questions first.', { err: true }); S.review = true; paintReview(true); }),
  draft: () => submitJob('draft'), final: () => submitJob('final'),
  newseed: () => { S.spec.sampling.seed = rnd(); store.set('spec', S.spec); scheduleCheck(0); },
};
function tierNow() { for (const t of Object.values(ASPECTS)) for (const k of ['S', 'M', 'L']) if (t[k][0] === S.spec.output.width && t[k][1] === S.spec.output.height) return k; return 'M'; }

document.addEventListener('click', e => {
  const el = e.target.closest('[data-act]'); if (!el) return;
  const fn = actions[el.dataset.act] || viewActions[el.dataset.act]; if (fn) fn(el, e);
});
document.addEventListener('keydown', e => {
  const typing = /INPUT|TEXTAREA|SELECT/.test(e.target.tagName);
  // div/span "buttons" (drop zones, tiles) must work from the keyboard like real buttons
  if ((e.key === 'Enter' || e.key === ' ') && e.target.matches?.('[role=button][data-act]:not(button)')) { e.preventDefault(); e.target.click(); return; }
  if (e.key === 'Escape' && !$('#modal').innerHTML && S.pickerOpen) { S.pickerOpen = false; return paintWho(); }
  if (e.key === 'Escape' && $('#modal').innerHTML) return closeModal();
  if (S.lightbox && !typing) { if (e.key === 'ArrowLeft') lbStep(-1); if (e.key === 'ArrowRight') lbStep(1); }
  if (typing || e.metaKey || e.ctrlKey) return;
  if (S.review && S.check) { if (e.key === 'g' && !S.check.blocking) actions.final(); if (e.key === 'd' && !S.check.blocking) actions.draft(); }
  else if (S.route === 'compose' && e.key === '/') { e.preventDefault(); $('#p-subject')?.focus(); }
});
if (document.addEventListener) {
  ['dragover', 'dragleave', 'drop'].forEach(t => document.addEventListener(t, e => {
    const z = e.target.closest?.('[data-dropref], [data-dropfaces]'); if (!z) return;
    e.preventDefault();
    if (t === 'dragover') z.classList.add('over'); else z.classList.remove('over');
    if (t === 'drop') { const files = [...e.dataTransfer.files].filter(f => f.type.startsWith('image/')); if (z.hasAttribute('data-dropfaces')) uploadFaces(files); else files.forEach(safe(addRef)); }
  }));
}
function pickFiles(cb) { const inp = $('#filepick'); inp.value = ''; inp.onchange = () => cb([...inp.files]); inp.click(); }
async function addRef(file) {
  const r = await api('POST', '/api/refs?name=' + encodeURIComponent(file.name), undefined, file);
  await loadState(); S.spec.refs.push({ id: r.id, role: null, strength: 0.8, box: null, mirror: false }); specChanged(true);
  try { if (Notification.permission === 'default') Notification.requestPermission(); } catch { /* unsupported */ }
}

/* ---------- review & submit ---------- */
function paintReview(open) {
  const c = S.check; if (!c) return;
  const f = c.estimate.final, d = c.estimate.draft, demo = c.engine.demo;
  const warns = c.questions.filter(q => q.severity !== 'block');
  const refs = S.spec.refs.filter(r => r.role).map(r => { const m = refMeta(r.id); return m ? `<div class="row" style="gap:8px"><img src="${m.url}" alt="" style="width:38px;height:48px;object-fit:cover;border-radius:5px"><div><div class="small"><b>${esc((ROLES.find(x => x[0] === r.role) || [])[1] || r.role)}</b></div>${S.state.engine.active === 'sdcpp' && S.spec.model !== 'sd15' ? '' : `<div class="small muted">${Math.round(r.strength * 100)}% influence</div>`}</div></div>` : ''; }).join('');
  const who = S.spec.characters.map(cs => charBy(cs.slug)).filter(Boolean);
  const html = `<div class="modal" role="dialog" aria-modal="true" aria-label="Review before generating">
    <header><h2 class="grow">Review before generating</h2><button class="btn ghost iconbtn" data-act="close" aria-label="Close">${icon('x')}</button></header>
    <div class="body">
      <p class="summary">${esc(c.summary)}</p>
      ${demo ? `<div class="demo">Demo engine: this will make a placeholder picture in a few seconds. The time estimates below are what the real engine would need.</div>` : ''}
      <div class="row wrap" style="gap:14px">${who.map(p => `<div class="row">${p.cover ? `<img class="avatar" src="${p.cover}" alt="">` : `<div class="avatar">${esc(p.name[0])}</div>`}<b>${esc(p.name)}</b></div>`).join('') || '<span class="muted">Anonymous person</span>'}${refs}</div>
      <div><div class="lbl" style="margin-bottom:5px">The exact prompt that will be used</div><div class="promptbox mono">${esc(c.prompt)}</div>${c.negative_used === false ? `<div class="small muted" style="margin-top:6px">This model ignores an "avoid" list, so none is sent.</div>` : `<div class="promptbox mono" style="margin-top:6px"><span class="faint">Avoid:</span> ${esc(c.spec.prompt.negative)}</div>`}</div>
      <div class="facts">
        <div class="fact"><b>${c.spec.output.width}×${c.spec.output.height}</b><span>${c.spec.output.count} image${c.spec.output.count > 1 ? 's' : ''}</span></div>
        <div class="fact"><b>${fmtMin(d.minutes)}</b><span>Draft (${d.size.join('×')}, ${d.steps} steps)</span></div>
        <div class="fact"><b>${fmtMin(f.minutes)}</b><span>Final (${f.steps} steps)${f.max_retries ? `. Up to ${fmtMin(f.worst_case_seconds / 60)} if the face needs ${f.max_retries} re-tr${f.max_retries > 1 ? 'ies' : 'y'}` : ''}</span></div>
        <div class="fact"><b>~${f.peak_ram_gb} GB</b><span>peak RAM</span></div>
        <div class="fact"><div class="row"><b class="mono" style="font-size:14px">${c.spec.sampling.seed}</b><button class="btn ghost sm iconbtn" data-act="newseed" aria-label="New seed">${icon('dice')}</button></div><span>seed (same seed → same composition)</span></div>
      </div>
      ${warns.length ? `<div class="col">${warns.map(q => `<div class="qcard warn"><div class="q">${icon('alert')}<span>${esc(q.text)}</span></div></div>`).join('')}</div>` : ''}
      <div class="hint">Nothing starts until you press one of the buttons below. Shortcuts: <kbd>D</kbd> draft, <kbd>G</kbd> generate final.</div>
    </div>
    <footer><button class="btn" data-act="close">Back to editing</button><div class="grow"></div>
      <button class="btn" data-act="draft" ${c.blocking ? 'disabled' : ''}>${icon('bolt')} Draft first (${demo ? 'instant' : fmtMin(d.minutes)})</button>
      <button class="btn primary lg" data-act="final" ${c.blocking ? 'disabled' : ''}>${icon('play')} Generate final (${demo ? 'instant' : fmtMin(f.minutes)})</button></footer></div>`;
  if (open) openModal(html, { kind: 'review' }); else if ($('#modal').dataset.kind === 'review') $('#modal .scrim').innerHTML = html;
}
const submitJob = safe(async mode => {
  const c = S.check; if (!c) return;
  try {
    const j = await api('POST', '/api/jobs', { spec: S.spec, mode, spec_hash: c.spec_hash, confirmed: true });
    toast(mode === 'draft' ? 'Draft queued.' : 'Generating. You can leave this page; I\'ll notify you when it\'s done.');
    S.prevStatus[j.id] = j.status; S.review = null; closeModal(); go('queue');
  } catch (e) { if (e.refused) { toast(e.message, { err: true }); await runCheck(); paintReview(); } else throw e; }
});

const viewActions = {};
window.addEventListener('load', () => boot());


/* Accessible names: any field without a label gets one from the nearest visible label or title, so screen readers never hear "edit text". */
function nameFields() {
  document.querySelectorAll('input:not([type=hidden]):not([aria-label]):not([aria-labelledby]), textarea:not([aria-label]), select:not([aria-label])').forEach(el => {
    if (el.labels?.length) return;
    const box = el.closest('.field, .row, .col, label') || el.parentElement;
    const lab = box?.querySelector('label, b, .lbl'); const t = (lab?.textContent || el.placeholder || el.title || '').replace(/\s+/g, ' ').trim();
    el.setAttribute('aria-label', t.slice(0, 80) || (el.dataset.bind || el.dataset.setting || el.type || 'field').replace(/[._-]/g, ' '));
  });
}
new MutationObserver(() => { clearTimeout(nameFields.t); nameFields.t = setTimeout(nameFields, 60); }).observe(document.body, { childList: true, subtree: true });
