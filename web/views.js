'use strict';
/* PhotoGen UI: People, Queue, Gallery, Settings */

const armed = {};
function arm(key, run, label) { // two-step destructive buttons without browser dialogs
  if (armed[key]) { clearTimeout(armed[key]); delete armed[key]; return run(); }
  armed[key] = setTimeout(() => { delete armed[key]; repaintCurrent(); }, 3000); repaintCurrent();
}
const isArmed = key => !!armed[key];
function repaintCurrent() { if (S.charOpen) paintCharModal(); else if (S.route === 'library') paintLibrary(); else if (S.route === 'gallery') paintGallery(); }

/* ================= PEOPLE ================= */
function mountLibrary() {
  $('#main').innerHTML = `<div class="page">
    <div class="pagehead"><div class="grow"><h2>People you can put in images</h2><p class="muted">Add photos of someone. I find the faces and tell people apart; whenever I'm not sure who someone is, I ask you.</p></div>
      <button class="btn primary" data-act="addfaces">${icon('upload')} Add photos</button></div>
    <div class="drop" data-dropfaces data-act="addfaces" tabindex="0" role="button"><b>Drop photos here</b> or click to choose<div class="small">Several people in one photo is fine. Clear, well-lit face photos work best. Add 3+ per person, in different lighting and angles.</div></div>
    <div id="l-grid" style="margin-top:18px"></div></div>`;
  paintLibrary();
}
function paintLibrary() {
  const el = $('#l-grid'); if (!el) return; const chars = S.state.characters;
  if (!chars.length) { el.innerHTML = `<div class="empty">${icon('library')}<h2>No one yet</h2><p>Add a few photos and they'll appear here, ready to be used in any image.</p></div>`; return; }
  el.innerHTML = `<div class="chargrid">${chars.map(c => `<button class="card charcard" data-act="opench" data-slug="${c.slug}">
    ${c.cover ? `<img class="cv" src="${c.cover}" alt="">` : `<div class="cv">${esc(c.name[0])}</div>`}
    <div class="meta"><b>${esc(c.name)}</b><div class="row wrap" style="margin-top:5px;gap:5px"><span class="chip ${c.health.usable ? (c.health.usable >= 3 ? 'ok' : 'warn') : 'bad'}">${c.health.usable} usable photo${c.health.usable === 1 ? '' : 's'}</span></div>
    ${c.health.tips[0] ? `<div class="small muted" style="margin-top:6px">${esc(c.health.tips[0])}</div>` : ''}</div></button>`).join('')}</div>`;
}

/* ---- upload + recognition review ---- */
const uploadFaces = safe(async (files, addTo) => {
  if (!files.length) return;
  toast(`Looking at ${files.length} photo${files.length > 1 ? 's' : ''}…`);
  const ids = [];
  for (const f of files) ids.push((await api('POST', '/api/upload?name=' + encodeURIComponent(f.name), undefined, f)).id);
  const { photos } = await api('POST', '/api/faces/analyze', { upload_ids: ids });
  S.fr = { photos, addTo: addTo || null };
  for (const p of photos) for (const f of p.faces) f.choice = initialChoice(f, addTo);
  paintFaceReview(true);
});
function initialChoice(f, addTo) {
  if (!f.usable) return { type: 'skip' };
  if (f.match.decision === 'auto') return { type: 'slug', slug: f.match.best.slug, auto: true };
  if (addTo) return { type: 'slug', slug: addTo };
  return f.match.decision === 'new' ? { type: 'new', name: '' } : null;
}
const resolved = c => c && (c.type === 'skip' || (c.type === 'slug' && c.slug) || (c.type === 'new' && c.name.trim()));
function paintFaceReview(open) {
  const { photos } = S.fr, chars = S.state.characters;
  const total = photos.reduce((n, p) => n + p.faces.length, 0), ok = photos.every(p => p.faces.every(f => resolved(f.choice)));
  const unsure = photos.reduce((n, p) => n + p.faces.filter(f => !resolved(f.choice)).length, 0);
  const html = `<div class="modal wide" role="dialog" aria-modal="true" aria-label="Who is this?">
    <header><h2 class="grow">${total} face${total === 1 ? '' : 's'} found. Who is who?</h2><button class="btn ghost iconbtn" data-act="frcancel" aria-label="Cancel">${icon('x')}</button></header>
    <div class="body">
      ${photos[0]?.backend === 'mock' ? `<div class="demo">Demo face detection: the real face model isn't installed yet. Wide photos are split into equal panels to simulate groups, and "recognition" only matches identical photos.</div>` : ''}
      <div class="hint">I only assign someone automatically when I'm confident. Anything else is yours to decide.</div>
      ${photos.map((p, pi) => `<div class="review"><div><img class="photo" src="${p.url}" alt="Uploaded photo ${pi + 1}"></div><div>
        ${p.faces.length ? p.faces.map((f, fi) => faceRow(f, pi, fi, chars)).join('') : `<div class="empty" style="padding:20px">No face found in this photo.</div>`}</div></div>`).join('')}
    </div>
    <footer><span class="muted grow" id="fr-note">${ok ? 'All set.' : `${unsure} face${unsure > 1 ? 's' : ''} still need${unsure > 1 ? '' : 's'} an answer.`}</span>
      <button class="btn" data-act="frcancel">Cancel</button><button class="btn primary" id="fr-commit" data-act="frcommit" ${ok ? '' : 'disabled'}>Save to library</button></footer></div>`;
  if (open) openModal(html, { kind: 'faces' }); else $('#modal .scrim').innerHTML = html;
}
function faceRow(f, pi, fi, chars) {
  const c = f.choice, m = f.match, ranked = (m.ranked || []).slice(0, 3);
  let note = '';
  if (!f.usable) note = `<span class="chip bad">Not usable: ${esc(f.issues.join(', ') || 'low quality')}. Skipped.</span>`;
  else if (f.conflict) note = `<span class="chip warn">Another face in this photo matches the same person. Which one is it?</span>`;
  else if (c?.auto) note = `<span class="chip ok">Looks like ${esc(m.best.name)} (${Math.round(m.best.score * 100)}%)</span>`;
  else if (m.decision === 'ask') note = `<span class="chip warn">Not sure. Could be ${ranked.map(r => esc(r.name)).join(' or ')}</span>`;
  else note = `<span class="chip">Nobody I know yet</span>`;
  const sel = (type, slug) => c && c.type === type && (slug == null || c.slug === slug);
  return `<div class="facerow ${resolved(c) ? '' : 'unresolved'}"><img src="${f.crop_url}" alt="Face ${fi + 1}">
    <div class="col" style="gap:7px">${note}${f.usable && f.issues.length ? `<div class="small muted">${esc(f.issues.join(', '))}</div>` : ''}
      <div class="row wrap" style="gap:6px">
        ${ranked.map(r => `<button class="chip ${sel('slug', r.slug) ? 'on' : ''}" data-act="frpick" data-p="${pi}" data-f="${fi}" data-t="slug" data-slug="${r.slug}">${esc(r.name)} · ${Math.round(r.score * 100)}%</button>`).join('')}
        ${chars.length > ranked.length ? `<select data-fr-select data-p="${pi}" data-f="${fi}" aria-label="Pick someone else" style="width:auto;padding:3px 8px;font-size:12px"><option value="">Someone else…</option>${chars.filter(x => !ranked.some(r => r.slug === x.slug)).map(x => `<option value="${x.slug}">${esc(x.name)}</option>`).join('')}</select>` : ''}
        <button class="chip ${sel('new') ? 'on' : ''}" data-act="frpick" data-p="${pi}" data-f="${fi}" data-t="new">+ New person</button>
        <button class="chip ${sel('skip') ? 'on' : ''}" data-act="frpick" data-p="${pi}" data-f="${fi}" data-t="skip">Skip</button></div>
      ${c?.type === 'new' ? `<input type="text" data-fr-name data-p="${pi}" data-f="${fi}" value="${esc(c.name)}" placeholder="Their name" aria-label="Name" ${c.name ? '' : 'autofocus'}>` : ''}
      ${c?.type === 'slug' && !c.auto ? `<div class="small muted">→ ${esc(charBy(c.slug)?.name || c.slug)}</div>` : ''}
    </div></div>`;
}
function frFooter() {
  const ok = S.fr.photos.every(p => p.faces.every(f => resolved(f.choice))), unsure = S.fr.photos.reduce((n, p) => n + p.faces.filter(f => !resolved(f.choice)).length, 0);
  const b = $('#fr-commit'); if (b) b.disabled = !ok; const n = $('#fr-note'); if (n) n.textContent = ok ? 'All set.' : `${unsure} face${unsure > 1 ? 's' : ''} still need${unsure > 1 ? '' : 's'} an answer.`;
}
document.addEventListener('input', e => { const i = e.target.closest('[data-fr-name]'); if (!i) return; S.fr.photos[+i.dataset.p].faces[+i.dataset.f].choice.name = i.value; frFooter(); });
document.addEventListener('change', e => { const s = e.target.closest('[data-fr-select]'); if (!s || !s.value) return; S.fr.photos[+s.dataset.p].faces[+s.dataset.f].choice = { type: 'slug', slug: s.value }; paintFaceReview(); });

/* ================= QUEUE ================= */
function mountQueue() { $('#main').innerHTML = `<div class="page"><div class="pagehead"><div class="grow"><h2>Queue</h2><p class="muted">Renders run one at a time to keep memory in check. You can close this tab; they keep going.</p></div><button class="btn" data-act="clearjobs">Clear finished</button></div><div id="q-list"></div></div>`; paintQueue(); }
function paintQueue() {
  const el = $('#q-list'); if (!el) return;
  if (!S.jobs.length) { el.innerHTML = `<div class="empty">${icon('queue')}<h2>Nothing running</h2><p>Set up an image in <a href="#/compose" style="color:var(--accent-2)">Create</a> and it shows up here with a live preview.</p></div>`; return; }
  el.innerHTML = S.jobs.map(j => {
    const pct = j.status === 'done' ? 100 : j.total ? Math.round(j.step / j.total * 100) : 0;
    const label = { queued: 'Waiting', running: j.stage || 'Starting', done: 'Finished', error: 'Failed', cancelled: 'Cancelled', interrupted: 'Interrupted' }[j.status];
    return `<div class="card job"><div class="pv">${j.preview ? `<img src="${j.preview}" alt="Live preview">` : j.outputs[0] ? `<img src="${j.outputs[0].thumb}" alt="Result">` : icon('img')}</div>
      <div class="col" style="gap:10px"><div class="row"><h2 class="grow">${esc(j.title || j.id)}</h2><span class="chip ${j.status === 'done' ? 'ok' : j.status === 'error' ? 'bad' : j.status === 'running' ? 'on' : ''}">${j.kind === 'video' ? 'Video' : j.mode === 'draft' ? 'Draft' : 'Final'} · ${label}</span></div>
        ${j.status === 'running' || j.status === 'queued' ? `<div class="prog" role="progressbar" aria-valuenow="${pct}" aria-valuemin="0" aria-valuemax="100"><div style="width:${pct}%"></div></div>
          <div class="row small muted"><span>${j.detail ? esc(j.detail) + ' · ' : ''}${j.total ? `step ${j.step}/${j.total}` : ''}</span><span class="grow"></span><span>${fmtSec(j.elapsed)} elapsed${j.eta ? ` · ~${fmtSec(j.eta)} left` : ''}</span></div>` : ''}
        <div class="timeline">${j.stages.map(s => `<span class="chip ${s.state}">${s.state === 'done' ? '✓ ' : ''}${esc(s.name)}</span>`).join('')}</div>
        ${j.error ? `<div class="qcard block"><div class="q">${icon('alert')}<span>${esc(j.error)}</span></div></div>` : ''}
        ${(j.candidates || []).length > 1 ? `<div><div class="small muted" style="margin-bottom:4px">Every attempt, with how well the face matched. The best was kept.</div><div class="thumbs">${j.candidates.map(c => `<figure style="margin:0;text-align:center"><img src="${c.url}" alt="Attempt, face match ${Math.round(c.score * 100)}%" ${c.chosen ? 'style="outline:2px solid var(--accent)"' : ''}><figcaption class="small ${c.chosen ? '' : 'muted'}">${Math.round(c.score * 100)}%${c.chosen ? ' ✓ kept' : ''}</figcaption></figure>`).join('')}</div></div>` : ''}
        ${j.outputs.length ? `<div class="thumbs">${j.outputs.map(o => `<img src="${o.thumb}" alt="Result" data-act="lbid" data-id="${esc(o.id)}">`).join('')}</div>` : ''}
        <div class="row">${(j.status === 'error' || j.status === 'cancelled') && j.kind !== 'video' && j.spec ? `<button class="btn primary" data-act="retryjob" data-id="${j.id}">Edit &amp; try again</button>` : ''}${j.status === 'interrupted' ? `<button class="btn primary" data-act="resumejob" data-id="${j.id}">Resume</button>` : ''}${j.status === 'running' || j.status === 'queued' ? `<button class="btn danger" data-act="canceljob" data-id="${j.id}">Cancel</button>` : ''}
          ${j.outputs.length ? `<button class="btn" data-act="nav" data-route="gallery">Open in gallery</button>` : ''}</div></div></div>`;
  }).join('');
}
Object.assign(viewActions, {
  addfaces: () => pickFiles(f => uploadFaces(f)),
  frcancel: () => { S.fr = null; closeModal(); },
  frpick: el => { const f = S.fr.photos[+el.dataset.p].faces[+el.dataset.f], t = el.dataset.t; f.choice = t === 'slug' ? { type: 'slug', slug: el.dataset.slug } : t === 'new' ? { type: 'new', name: '' } : { type: 'skip' }; paintFaceReview(); },
  frcommit: safe(async () => {
    const assignments = []; for (const p of S.fr.photos) for (const f of p.faces) { const c = f.choice; assignments.push(c.type === 'skip' ? { skip: true } : { upload_id: p.upload_id, index: f.index, ...(c.type === 'slug' ? { slug: c.slug } : { new_name: c.name.trim() }) }); }
    const r = await api('POST', '/api/faces/commit', { assignments }); S.fr = null; await loadState(); closeModal();
    toast(`Saved ${r.added} face${r.added === 1 ? '' : 's'}${r.created.length ? ` · new: ${r.created.map(s => charBy(s)?.name || s).join(', ')}` : ''}.`);
    if (S.route === 'library') paintLibrary();
  }),
  opench: safe(async el => { S.charOpen = await api('GET', '/api/characters/' + el.dataset.slug); paintCharModal(true); }),
  retryjob: el => { const j = S.jobs.find(x => x.id === el.dataset.id); if (!j?.spec) return; S.spec = clone(j.spec); S.spec.id = ''; store.set('spec', S.spec); S.check = null; go('compose'); toast('Opened the same settings so you can adjust them and try again.'); },
  resumejob: safe(async el => { await api('POST', `/api/jobs/${el.dataset.id}/resume`); toast('Back in the queue.'); }),
  canceljob: safe(async el => { await api('POST', `/api/jobs/${el.dataset.id}/cancel`); toast('Cancelling…'); }),
  clearjobs: safe(async () => { await api('POST', '/api/jobs/clear'); S.jobs = S.jobs.filter(j => j.status === 'running' || j.status === 'queued'); paintQueue(); paintNav(); }),
  rescan: safe(async el => { el.disabled = true; el.textContent = 'Scanning…'; const r = await api('POST', '/api/characters/' + el.dataset.slug + '/rescan', {}); S.charOpen = { ...S.charOpen, ...r.character }; await loadState(); paintCharModal(false); if (S.route === 'library') paintLibrary(); toast && toast(`Re-scanned ${r.faces} photos: ${r.rebuilt} faces found, ${r.no_face_found} without a face.`); }),
  describe: safe(async el => { el.disabled = true; el.textContent = 'Describing…'; const r = await api('POST', '/api/characters/' + el.dataset.slug + '/describe', {}); S.charOpen = { ...S.charOpen, ...r.character }; await loadState(); paintCharModal(false);
    const n = $('#describe-note'); if (n) n.textContent = (Object.keys(r.tags).length ? 'Filled: ' + Object.entries(r.tags).map(([k, v]) => k + ' = ' + v).join(', ') + '. ' : 'Nothing new to fill. ') + r.notes.join(' '); }),
  lbid: safe(async el => { await refreshGallery(); const i = S.gallery.findIndex(g => g.id === el.dataset.id); if (i >= 0) openLightbox(i); }),
});

/* ---- character detail ---- */
const TAGS = [['gender', 'Gender', 'woman'], ['age', 'Age', '28 year old'], ['hair', 'Hair', 'long auburn hair'], ['eyes', 'Eyes', 'green eyes'], ['skin', 'Skin', 'light freckled skin'], ['build', 'Build', 'athletic build']];
function paintCharModal(open) {
  const c = S.charOpen; if (!c) return;
  const others = S.state.characters.filter(x => x.slug !== c.slug);
  const html = `<div class="modal wide" role="dialog" aria-modal="true" aria-label="${esc(c.name)}">
    <header>${c.cover ? `<img class="avatar lg" src="${c.cover}" alt="">` : ''}<div class="grow"><h2>${esc(c.name)}</h2><div class="small muted">${c.health.usable} usable of ${c.health.faces} photos</div></div><button class="btn ghost iconbtn" data-act="close" aria-label="Close">${icon('x')}</button></header>
    <div class="body">
      ${c.health.tips.map(t => `<div class="qcard warn"><div class="q">${icon('alert')}<span>${esc(t)}</span></div></div>`).join('')}
      <div class="row between"><h3>Photos</h3><div class="row" style="gap:6px"><button class="btn sm" data-act="rescan" data-slug="${c.slug}" title="Find the faces again in the original photos with the real face model">Re-scan photos</button><button class="btn sm" data-act="addmore" data-slug="${c.slug}">${icon('plus')} Add photos of ${esc(c.name)}</button></div></div>
      <div class="facegrid">${c.face_list.map(f => `<div class="facecell"><img src="${f.url}" alt="Face"><button class="btn sm danger iconbtn" data-act="rmface" data-id="${f.id}" aria-label="Remove photo">${icon('trash')}</button><div class="q">${esc(f.angle.replace('_', ' '))} · ${Math.round(f.quality * 100)}%${f.issues.length ? ' ⚠' : ''}</div></div>`).join('')}</div>
      <h3>Consent</h3>
      <div class="card pad col" style="gap:8px"><label class="row" style="gap:8px"><input type="checkbox" data-consent="private" ${(c.consent || {}).given ? 'checked' : ''}> <span>${esc(c.name)} agreed to be in generated images <span class="faint">(required before any render)</span></span></label>
        <label class="row" style="gap:8px"><input type="checkbox" data-consent="publish" ${((c.consent || {}).scope || []).includes('publish') ? 'checked' : ''}> <span>Their pictures may be published <span class="faint">(allows export to the public videos repo)</span></span></label>
        ${(c.consent || {}).date ? `<div class="small muted">Recorded ${esc(c.consent.date)}${c.consent.by ? ' · by ' + esc(c.consent.by) : ''}</div>` : ''}</div>
      <div class="row between"><h3>Description <span class="faint" style="text-transform:none;letter-spacing:0">(Realistic Vision relies on this; FLUX.2 klein also uses the photos)</span></h3><button class="btn sm" data-act="describe" data-slug="${c.slug}">Describe from photos</button></div>
      <div class="small muted" id="describe-note">Fills empty fields from age, gender, hair and skin colour measured in the photos. Check them: lighting changes colours, and eyes and build can't be read.</div>
      <div class="facts" style="grid-template-columns:repeat(auto-fit,minmax(170px,1fr))">${TAGS.map(([k, l, ph]) => `<div class="field"><label>${l}</label><input type="text" data-tag="${k}" value="${esc(c.tags[k] || '')}" placeholder="${ph}"></div>`).join('')}</div>
      <div class="facts" style="grid-template-columns:1fr 1fr"><div class="field"><label>Name</label><input type="text" data-cname value="${esc(c.name)}"></div>
        <div class="field"><label>Also called <span class="faint">(comma separated; used when you type a name in a prompt)</span></label><input type="text" data-aliases value="${esc(c.aliases.join(', '))}"></div></div>
      <div class="field"><label>Notes</label><textarea data-cnotes>${esc(c.notes)}</textarea></div>
      ${others.length ? `<details><summary>Merge into another person</summary><div class="row" style="margin-top:8px"><select id="merge-into">${others.map(o => `<option value="${o.slug}">${esc(o.name)}</option>`).join('')}</select><button class="btn" data-act="mergechar" data-slug="${c.slug}">Merge</button></div><div class="hint" style="margin-top:4px">Use this if the same person ended up twice.</div></details>` : ''}
    </div>
    <footer><button class="btn danger" data-act="delchar" data-slug="${c.slug}">${isArmed('del:' + c.slug) ? 'Click again to delete' : 'Delete person'}</button><div class="grow small muted" id="saved-note"></div>
      <button class="btn primary" data-act="usechar" data-slug="${c.slug}">Use in a new image</button></footer></div>`;
  if (open) openModal(html, { kind: 'char' }); else $('#modal .scrim').innerHTML = html;
}
let saveTimer; const saveChar = () => { clearTimeout(saveTimer); saveTimer = setTimeout(safe(async () => {
  const m = $('#modal'); if (!S.charOpen || m.dataset.kind !== 'char') return;
  const tags = {}; $$('[data-tag]', m).forEach(i => tags[i.dataset.tag] = i.value);
  const patch = { tags, name: $('[data-cname]', m).value, aliases: $('[data-aliases]', m).value.split(','), notes: $('[data-cnotes]', m).value };
  const c = await api('PATCH', '/api/characters/' + S.charOpen.slug, patch); S.charOpen = { ...S.charOpen, ...c };
  await loadState(); const n = $('#saved-note'); if (n) n.textContent = 'Saved ✓'; if (S.route === 'library') paintLibrary();
}), 500); };
document.addEventListener('change', safe(async e => {
  if (!e.target.matches('#modal [data-consent]') || !S.charOpen) return;
  const m = $('#modal'), pub = $('[data-consent=publish]', m).checked, priv = $('[data-consent=private]', m).checked || pub;
  const c = await api('PATCH', '/api/characters/' + S.charOpen.slug, { consent: { given: priv, scope: pub ? ['publish'] : ['private'], by: S.charOpen.name } });
  S.charOpen = { ...S.charOpen, ...c }; await loadState(); paintCharModal(); toast(priv ? 'Consent recorded.' : 'Consent removed: this person can no longer be rendered.');
}));
document.addEventListener('input', e => { if (e.target.closest('#modal [data-tag], #modal [data-cname], #modal [data-aliases], #modal [data-cnotes]')) saveChar(); });
Object.assign(viewActions, {
  addmore: el => pickFiles(f => uploadFaces(f, el.dataset.slug)),
  rmface: el => arm('face:' + el.dataset.id, safe(async () => { S.charOpen = { ...(await api('DELETE', `/api/characters/${S.charOpen.slug}/faces/${el.dataset.id}`)), face_list: [] }; S.charOpen = await api('GET', '/api/characters/' + S.charOpen.slug); await loadState(); paintCharModal(); }), 'Delete photo'),
  delchar: el => arm('del:' + el.dataset.slug, safe(async () => { await api('DELETE', '/api/characters/' + el.dataset.slug); S.spec.characters = S.spec.characters.filter(c => c.slug !== el.dataset.slug); store.set('spec', S.spec); await loadState(); closeModal(); toast('Person deleted.'); if (S.route === 'library') paintLibrary(); })),
  mergechar: safe(async el => { const into = $('#merge-into').value; await api('POST', `/api/characters/${el.dataset.slug}/merge`, { into }); await loadState(); S.charOpen = await api('GET', '/api/characters/' + into); paintCharModal(); toast('Merged.'); if (S.route === 'library') paintLibrary(); }),
  usechar: el => { if (!S.spec.characters.some(c => c.slug === el.dataset.slug)) S.spec.characters.push({ slug: el.dataset.slug, pose_slot: null, identity_strength: 0.8 }); store.set('spec', S.spec); go('compose'); scheduleCheck(0); },
});

/* ================= GALLERY ================= */
async function refreshGallery() { S.gallery = (await api('GET', '/api/gallery')).items; }
function mountGallery() {
  $('#main').innerHTML = `<div class="page"><div class="pagehead"><div class="grow"><h2>Gallery</h2></div><div class="seg" id="g-filter" role="group" aria-label="Filter">${[['all', 'All'], ['fav', 'Favourites'], ['final', 'Finals'], ['draft', 'Drafts'], ['video', 'Videos']].map(([k, l]) => `<button data-act="gfilter" data-k="${k}" class="${S.galFilter === k ? 'on' : ''}">${l}</button>`).join('')}</div>
    <select id="g-char" style="width:auto" aria-label="Filter by person"><option value="">Everyone</option>${S.state.characters.map(c => `<option value="${c.slug}" ${S.galChar === c.slug ? 'selected' : ''}>${esc(c.name)}</option>`).join('')}</select></div><div id="g-grid"></div></div>`;
  $('#g-char').onchange = e => { S.galChar = e.target.value; paintGallery(); };
  safe(async () => { await refreshGallery(); paintGallery(); })();
}
const galItems = () => S.gallery.filter(g => (S.galFilter === 'all' || (S.galFilter === 'fav' && g.favourite) || g.mode === S.galFilter) && (!S.galChar || (g.spec.characters || []).some(c => c.slug === S.galChar)));
function paintGallery() {
  const el = $('#g-grid'); if (!el) return; const items = galItems();
  $$('#g-filter button').forEach(b => b.classList.toggle('on', b.dataset.k === S.galFilter));
  if (!items.length) { el.innerHTML = `<div class="empty">${icon('gallery')}<h2>${S.gallery.length ? 'Nothing matches' : 'No images yet'}</h2><p>${S.gallery.length ? 'Try another filter.' : 'Finished images are saved here with everything needed to remake them.'}</p></div>`; return; }
  el.innerHTML = `<div class="gal">${items.map((g, i) => `<button class="gi" data-act="lb" data-i="${i}" aria-label="Open image"><img src="${g.thumb_url}" alt="${esc(g.kind === 'video' ? 'Video' : (g.spec.prompt?.subject || 'Generated image'))}" loading="lazy">${g.kind === 'video' ? `<span class="chip tag on">▶ Video</span>` : g.mode === 'draft' ? `<span class="chip tag">Draft</span>` : ''}${g.favourite ? `<span class="fav">${icon('star')}</span>` : ''}</button>`).join('')}</div>`;
}
function openLightbox(i) { S.lightbox = { i }; paintLightbox(true); }
function lbStep(d) { const n = galItems().length; if (!n) return; S.lightbox.i = (S.lightbox.i + d + n) % n; paintLightbox(); }
function likenessChip(scores) {
  if (!scores || !scores.length) return '';
  const min = S.state.settings.likeness_min;
  return `<div><div class="lbl">Face match</div><div class="row wrap" style="gap:6px">${scores.map(x => `<span class="chip ${x.score >= min ? 'ok' : 'warn'}" title="Similarity to the saved photos">${esc(x.name)} ${Math.round(x.score * 100)}%${x.score >= min ? '' : ' · weak'}</span>`).join('')}</div></div>`;
}
function paintLightbox(open) {
  const items = galItems(), g = items[S.lightbox.i]; if (!g) return closeModal();
  const video = g.kind === 'video', isClip = /\.(mp4|webm)$/.test(g.url);
  const names = (g.spec.characters || []).map(c => charBy(c.slug)?.name || c.slug).join(', ') || 'Anonymous';
  const media = isClip ? `<video src="${g.url}" controls autoplay loop muted playsinline></video>` : `<img src="${g.url}" alt="">`;
  const html = `<div class="lightbox" role="dialog" aria-modal="true" aria-label="${video ? 'Video' : 'Image'}"><div class="im">${media}
      <button class="btn iconbtn nv" style="left:12px" data-act="lbprev" aria-label="Previous">${icon('left')}</button><button class="btn iconbtn nv" style="right:12px" data-act="lbnext" aria-label="Next">${icon('right')}</button></div>
    <div class="info"><div class="row"><span class="chip ${video ? 'on' : g.mode === 'draft' ? 'warn' : 'ok'}">${video ? 'Video' : g.mode === 'draft' ? 'Draft' : 'Final'}</span>${g.width ? `<span class="chip">${g.width}×${g.height}</span>` : ''}<div class="grow"></div><button class="btn ghost iconbtn" data-act="close" aria-label="Close">${icon('x')}</button></div>
      ${video ? `<div><div class="lbl">How it was made</div><div class="small">${esc({ pan_zoom: 'Camera move', wan_i2v: 'AI animation (Wan 2.2)', wan_t2v: 'AI video from text (Wan 2.1)' }[g.spec.mode] || g.spec.mode)} · ${g.spec.seconds}s${g.spec.prompt ? ' · ' + esc(g.spec.prompt) : ''}</div></div>`
        : `<div><div class="lbl">People</div><div>${esc(names)}</div></div>
      ${g.spec.prompt.subject ? `<div><div class="lbl">Prompt</div><div class="small">${esc([g.spec.prompt.subject, g.spec.prompt.scene].filter(Boolean).join(' · '))}</div></div>` : ''}
      ${likenessChip(g.likeness)}`}
      <div class="small muted">${video ? '' : `Seed <span class="mono">${g.spec.sampling.seed}</span> · `}${esc(g.engine)} · ${g.seconds ? fmtSec(g.seconds) : ''} · ${new Date(g.created * 1000).toLocaleString()}</div>
      <div class="grow"></div>
      ${!video && g.mode === 'draft' ? `<button class="btn primary" data-act="lbfinal">${icon('play')} Render the final of this draft</button>` : ''}
      ${!video ? `<button class="btn ${g.mode === 'draft' ? '' : 'primary'}" data-act="mkvideo">${icon('play')} Make a video from this</button>
      <button class="btn" data-act="lbremix">${icon('refresh')} Remix: open settings</button><button class="btn" data-act="lbvary">${icon('dice')} Same, new seed</button>` : ''}
      <div class="row"><button class="btn grow" data-act="lbfav">${icon('star')} ${g.favourite ? 'Unfavourite' : 'Favourite'}</button><a class="btn grow" href="${g.url}" download>${icon('download')} Save</a><button class="btn danger iconbtn" data-act="lbdel" aria-label="Delete">${icon('trash')}</button></div></div></div>`;
  if (open) openModal(html, { kind: 'lb' }); else $('#modal .scrim').innerHTML = html;
}
const lbItem = () => galItems()[S.lightbox.i];
function loadSpecFrom(g, newSeed) { S.spec = clone(g.spec); S.spec.id = ''; if (newSeed) S.spec.sampling.seed = rnd(); store.set('spec', S.spec); S.check = null; closeModal(); go('compose'); }
Object.assign(viewActions, {
  gfilter: el => { S.galFilter = el.dataset.k; paintGallery(); },
  lb: el => openLightbox(+el.dataset.i), lbprev: () => lbStep(-1), lbnext: () => lbStep(1),
  lbremix: () => loadSpecFrom(lbItem()), lbvary: () => loadSpecFrom(lbItem(), true),
  lbfinal: safe(async () => { loadSpecFrom(lbItem()); await runCheck(); if (S.check && !S.check.blocking) { S.review = true; paintReview(true); } else toast('A few questions need answers first.'); }),
  lbfav: safe(async () => { const g = lbItem(), r = await api('POST', '/api/gallery/favourite', { id: g.id, value: !g.favourite }); Object.assign(g, r); paintLightbox(); }),
  lbdel: safe(async () => { const g = lbItem(); await api('POST', '/api/gallery/delete', { id: g.id }); await refreshGallery(); closeModal(); paintGallery();
    toast('Image deleted.', { action: { label: 'Undo', fn: safe(async () => { await api('POST', '/api/gallery/restore', { id: g.id }); await refreshGallery(); paintGallery(); }) } }); }),
});

/* ================= VIDEO ================= */
const VMODES = [
  ['parallax', 'Depth parallax', 'The picture gains depth: near things drift more than far things. A minute or less, no extra models.'],
  ['pan_zoom', 'Camera move', 'A cinematic push, pull or pan over the picture. Takes seconds.'],
  ['wan_i2v', 'Animate with AI', 'The people and scene actually move (Wan 2.2). Takes hours on this machine: start it and leave it.'],
  ['wan_t2v', 'AI video from text', 'No picture needed (Wan 2.1). Lower detail. Also very slow.'],
];
const VMOVES = [['push_in', 'Push in'], ['pull_out', 'Pull out'], ['pan_left', 'Pan left'], ['pan_right', 'Pan right'], ['drift', 'Gentle drift']];
function openVideoModal(g) {
  const long = g && g.width ? Math.max(g.width, g.height) : 832;
  const k = 480 / long, w = Math.max(256, Math.round((g?.width || 480) * k / 16) * 16), h = Math.max(256, Math.round((g?.height || 832) * k / 16) * 16);
  S.video = { spec: { source: g ? g.id : null, mode: 'pan_zoom', strength: 0.03, move: 'push_in', prompt: '', seconds: 3, fps: 24, smooth: false, width: w, height: h, seed: rnd() }, check: null, srcUrl: g?.thumb_url };
  paintVideo(true); runVideoCheck();
}
let vTimer; const scheduleVideoCheck = () => { clearTimeout(vTimer); vTimer = setTimeout(runVideoCheck, 250); };
async function runVideoCheck() {
  if (!S.video) return;
  try { const r = await api('POST', '/api/video/check', { spec: S.video.spec }); S.video.check = r; S.video.spec.id = r.spec.id; paintVideo(); } catch (e) { toast(e.message, { err: true }); }
}
function paintVideo(open) {
  const v = S.video, c = v.check, sp = v.spec, wan = sp.mode.startsWith('wan');
  const modes = c?.modes || {}, est = c?.estimate;
  const html = `<div class="modal" role="dialog" aria-modal="true" aria-label="Make a video">
    <header>${v.srcUrl ? `<img src="${v.srcUrl}" alt="" style="height:44px;border-radius:6px">` : ''}<h2 class="grow">Make a video</h2><button class="btn ghost iconbtn" data-act="vclose" aria-label="Close">${icon('x')}</button></header>
    <div class="body">
      <div class="col">${VMODES.filter(m => m[0] !== 'wan_t2v' || true).map(([k, l, d]) => { const r = modes[k]; return `<label class="card pad row" style="gap:12px;cursor:pointer;${sp.mode === k ? 'border-color:var(--accent)' : ''}"><input type="radio" name="vmode" value="${k}" ${sp.mode === k ? 'checked' : ''} data-vbind="mode"><div class="grow"><b>${l}</b><div class="small muted">${d}</div>${r && !r.ready ? `<div class="small" style="color:var(--warn)">Not ready: ${esc(r.reason)}</div>` : (r && k === 'pan_zoom' && r.reason !== 'ready' ? `<div class="small" style="color:var(--warn)">${esc(r.reason)}</div>` : '')}</div></label>`; }).join('')}</div>
      ${sp.mode === 'parallax' ? `<div class="field"><label>Depth strength <span data-out>${Math.round(sp.strength * 1000) / 10}%</span></label><input type="range" min="0.01" max="0.08" step="0.005" value="${sp.strength}" data-vbind="strength" data-vtype="num" data-fmt="pct"></div>` : ''}
      ${sp.mode === 'pan_zoom' ? `<div class="field"><label>Camera</label><div class="row wrap" style="gap:6px">${VMOVES.map(([k, l]) => `<button class="chip ${sp.move === k ? 'on' : ''}" data-act="vmove" data-k="${k}">${l}</button>`).join('')}</div></div>`
        : wan ? `<div class="field"><label>What should happen? <span class="faint">(movement, expression, camera)</span></label><textarea data-vbind="prompt" placeholder="she turns toward the camera and smiles, her hair moves in the wind">${esc(sp.prompt)}</textarea></div>
           <div class="field"><label>Frame size</label><div class="seg">${[[320, 'Small'], [480, 'Standard']].map(([n, l]) => `<button data-act="vsize" data-n="${n}" class="${Math.max(sp.width, sp.height) === n ? 'on' : ''}">${l}</button>`).join('')}</div><div class="hint">${sp.width}×${sp.height}. Every extra pixel and second multiplies the time.</div></div>` : ''}
      <div class="row" style="gap:16px"><div class="field grow"><label>Length <span data-out>${sp.seconds}s</span></label><input type="range" min="1" max="${wan ? 5 : 10}" step="0.5" value="${sp.seconds}" data-vbind="seconds" data-vtype="num" data-fmt="s"></div>
        <div class="field"><label>Frame rate</label><select data-vbind="fps" data-vtype="num">${[16, 24, 30].map(f => `<option ${sp.fps === f ? 'selected' : ''}>${f}</option>`).join('')}</select></div></div>
      <div class="row between"><div><b>Smooth motion</b><div class="small muted">Adds in-between frames (30 fps). Slower.</div></div><button class="sw ${sp.smooth ? 'on' : ''}" data-act="vsmooth" role="switch" aria-checked="${sp.smooth}" aria-label="Smooth motion"></button></div>
      ${c ? c.questions.map(q => `<div class="qcard ${q.severity}"><div class="q">${icon('alert')}<span>${esc(q.text)}</span></div>${q.options.length ? `<div class="opts">${q.options.map((o, oi) => `<button class="btn sm" data-act="vanswer" data-q="${c.questions.indexOf(q)}" data-o="${oi}">${esc(o.label)}</button>`).join('')}</div>` : ''}</div>`).join('') : ''}
      ${est ? `<div class="facts"><div class="fact"><b>${est.minutes < 1 ? '< 1 min' : fmtMin(est.minutes)}</b><span>estimated time</span></div><div class="fact"><b>${est.frames}</b><span>frames</span></div><div class="fact"><b>~${est.peak_ram_gb} GB</b><span>peak RAM</span></div></div><div class="hint">${esc(est.note)}</div>` : ''}
    </div>
    <footer><button class="btn" data-act="vclose">Cancel</button><div class="grow"></div><button class="btn primary lg" data-act="vgo" ${!c || c.blocking ? 'disabled' : ''}>${icon('play')} Start video</button></footer></div>`;
  if (open) openModal(html, { kind: 'video' }); else if ($('#modal').dataset.kind === 'video') { const t = document.activeElement?.tagName === 'TEXTAREA' ? document.activeElement : null; if (t) return; $('#modal .scrim').innerHTML = html; }
}
document.addEventListener('input', e => {
  const b = e.target.closest('[data-vbind]'); if (!b || !S.video) return;
  let v = b.value; if (b.dataset.vtype === 'num') v = parseFloat(v);
  S.video.spec[b.dataset.vbind] = v;
  const out = b.parentElement.querySelector('[data-out]'); if (out) out.textContent = b.dataset.fmt === 's' ? v + 's' : b.dataset.fmt === 'pct' ? Math.round(v * 1000) / 10 + '%' : v;
  if (b.dataset.vbind === 'mode') { if (v.startsWith('wan')) S.video.spec.seconds = Math.min(S.video.spec.seconds, 3); paintVideo(); }
  scheduleVideoCheck();
});
Object.assign(viewActions, {
  mkvideo: () => openVideoModal(lbItem()),
  vclose: () => { S.video = null; closeModal(); },
  vmove: el => { S.video.spec.move = el.dataset.k; paintVideo(); scheduleVideoCheck(); },
  vsmooth: () => { S.video.spec.smooth = !S.video.spec.smooth; paintVideo(); scheduleVideoCheck(); },
  vsize: el => { const n = +el.dataset.n, sp = S.video.spec, k = n / Math.max(sp.width, sp.height); sp.width = Math.max(256, Math.round(sp.width * k / 16) * 16); sp.height = Math.max(256, Math.round(sp.height * k / 16) * 16); paintVideo(); scheduleVideoCheck(); },
  vanswer: safe(async el => { const o = S.video.check.questions[+el.dataset.q].options[+el.dataset.o]; for (const p of o.patch) S.video.spec[p.path] = p.value; paintVideo(); await runVideoCheck(); }),
  vgo: safe(async () => {
    const c = S.video.check;
    try { const j = await api('POST', '/api/video', { spec: S.video.spec, spec_hash: c.spec_hash, confirmed: true }); S.prevStatus[j.id] = j.status; S.video = null; closeModal(); toast('Video queued.'); go('queue'); }
    catch (e) { if (e.refused) { toast(e.message, { err: true }); await runVideoCheck(); } else throw e; }
  }),
});

/* ================= SETTINGS ================= */
const copy = safe(async text => { try { await navigator.clipboard.writeText(text); toast('Copied.'); } catch { toast('Select and copy the command manually.'); } });
function mountSettings() {
  const s = S.state.settings, e = S.state.engine, mods = S.state.models;
  const cmd = (c, note) => `<div class="row" style="gap:8px"><code class="promptbox mono grow" style="padding:6px 10px">${esc(c)}</code><button class="btn sm" data-act="copy" data-t="${esc(c)}">Copy</button></div>${note ? `<div class="hint" style="margin:-4px 0 4px">${note}</div>` : ''}`;
  $('#main').innerHTML = `<div class="page" style="max-width:900px"><div class="col" style="gap:16px">
    <div class="card pad col"><h3>Image engine</h3>
      ${['auto', ...e.available.map(a => a.name)].map(n => { const a = e.available.find(x => x.name === n); return `<label class="row" style="gap:10px;cursor:pointer"><input type="radio" name="eng" value="${n}" ${s.engine === n ? 'checked' : ''} ${a && !a.available && s.engine !== n ? 'disabled' : ''} data-setting="engine"><div><b>${n === 'auto' ? 'Automatic' : esc(a.label)}</b><div class="small ${a && !a.available ? '' : 'muted'}" style="${a && !a.available ? 'color:var(--warn)' : ''}">${n === 'auto' ? 'Real engine when everything is installed, otherwise the demo engine.' : a.available ? 'Ready.' : 'Not ready: ' + esc(a.reason) + ' (cannot be chosen)'}</div></div></label>`; }).join('')}
      <div class="hint">Active now: <b>${esc(e.label)}</b></div>${S.state.engine_problem ? `<div class="demo" style="margin-top:8px">${esc(S.state.engine_problem)} Pick “Automatic” to clear this.</div>` : ''}</div>
    <div class="card pad col"><h3>Setup (offline image generation)</h3>
      <div class="hint">Run these in a normal terminal in the project folder. Steps that use sudo or yay will ask for your password.</div>
      ${S.state.video_modes?.pan_zoom && !/ready/.test(S.state.video_modes.pan_zoom.reason) ? `<div class="qcard block"><div class="q">${icon('alert')}<span>${esc(S.state.video_modes.pan_zoom.reason)}</span></div></div>` : ''}
      ${cmd('sudo pacman -Syu', '0. Brings the system up to date. Needed if ffmpeg reports a missing library (a half-finished update)')}
      ${cmd('bash install-deps.sh', '1. Recommended: sd-cli (runs FLUX.2 / Z-Image / Wan on CPU or the Vulkan iGPU), face recognition, ffmpeg. Add "sd15" for the older PyTorch route')}
      ${cmd('./photogen models install --group klein', '2. FLUX.2 klein, the main model: ~5 GB. The only step that uses the internet')}
      ${cmd('./photogen models install --group tools', '3. Face recognition model (~0.3 GB)')}
      ${cmd('./photogen models install --group identity', 'Optional: face swap model (~0.55 GB). Puts the saved person\'s real face on Realistic Vision and FLUX images')}
      ${cmd('./photogen models install --group realistic', 'Optional: Realistic Vision (SD 1.5), ~2.4 GB. Fast photoreal model that handles adult and nude subjects')}
      ${cmd('./photogen doctor', '4. Shows what is ready and what is missing')}
      ${cmd('./photogen bench', '5. Times a small render and calibrates the estimates')}
      <div class="hint">Optional later: <code>--group zimage</code> (max realism, ~6.5 GB) · <code>--group video</code> (Wan, ~10 GB) · <code>PHOTOGEN_MODELS=/path</code> to keep models on another disk.</div>
      <table class="t"><thead><tr><th></th><th>Model</th><th>Group</th><th>Size</th><th>License</th></tr></thead><tbody>${mods.map(m => `<tr><td>${m.installed ? '<span class="chip ok">✓</span>' : '<span class="chip">·</span>'}</td><td>${esc(m.label)}</td><td>${esc(m.group)}</td><td>${m.gb} GB</td><td class="small muted">${esc(m.license)}</td></tr>`).join('')}</tbody></table></div>
    <div class="card pad col"><h3>Performance</h3>
      <div class="row between"><div><b>CPU threads</b><div class="small muted">This machine has 4.</div></div><input type="number" min="1" max="16" value="${s.threads}" data-setting="threads" style="width:80px"></div>
      ${S.state.engine.active === 'sdcpp' ? `<div class="row between"><div><b>Seconds per 1000 image tokens per step</b><div class="small muted">Used for time estimates with FLUX.2 / Z-Image. Set by <code>photogen bench</code>.</div></div><input type="number" step="1" min="1" value="${s.sdcpp_sec_per_ktok_step}" data-setting="sdcpp_sec_per_ktok_step" style="width:100px"></div>` : `<div class="row between"><div><b>Precision</b><div class="small muted">bf16 uses half the RAM. fp32 may be faster on CPUs without bf16 support. Benchmark both.</div></div><div class="seg">${['bf16', 'fp32'].map(d => `<button data-act="setdtype" data-v="${d}" class="${s.dtype === d ? 'on' : ''}">${d}</button>`).join('')}</div></div>
      <div class="row between"><div><b>Seconds per step per megapixel</b><div class="small muted">Used for time estimates. Set by <code>./photogen bench</code>.</div></div><input type="number" step="1" min="1" value="${s.sec_per_step_mp}" data-setting="sec_per_step_mp" style="width:100px"></div>`}</div>
    <div class="card pad col"><h3>Face matching</h3>
      <div class="field"><label>Auto-assign when at least <span data-out>${Math.round(s.match_auto * 100)}%</span> similar</label><input type="range" min="0.3" max="0.9" step="0.01" value="${s.match_auto}" data-setting="match_auto" data-pct></div>
      <div class="field"><label>Ask me when at least <span data-out>${Math.round(s.match_ask * 100)}%</span> similar (below that: new person)</label><input type="range" min="0.1" max="0.7" step="0.01" value="${s.match_ask}" data-setting="match_ask" data-pct></div>
      <div class="field"><label>Ignore face photos below quality <span data-out>${Math.round(s.min_face_quality * 100)}%</span></label><input type="range" min="0" max="0.8" step="0.01" value="${s.min_face_quality}" data-setting="min_face_quality" data-pct></div>
      <div class="hint">Face detection backend: <b>${esc(S.state.face_backend)}</b>${S.state.face_backend === 'mock' && S.state.face_backend_error ? ` <span class="muted">(${esc(S.state.face_backend_error)})</span>` : ''}</div></div>
    <div class="card pad col"><h3>Other</h3><div class="row between"><div><b>Notify when a render finishes</b></div><button class="sw ${s.notify ? 'on' : ''}" data-act="setnotify" role="switch" aria-checked="${s.notify}" aria-label="Notifications"></button></div>
      <div class="small muted">Shortcuts: <kbd>/</kbd> focus prompt · <kbd>D</kbd> draft · <kbd>G</kbd> generate (in review) · <kbd>Esc</kbd> close · <kbd>←</kbd><kbd>→</kbd> gallery</div></div>
  </div></div>`;
}
let setTimer; document.addEventListener('input', e => {
  const t = e.target.closest('[data-setting]'); if (!t) return;
  const v = t.type === 'range' || t.type === 'number' ? parseFloat(t.value) : t.value;
  const out = t.parentElement.querySelector('[data-out]'); if (out) out.textContent = t.hasAttribute('data-pct') ? Math.round(v * 100) + '%' : v;
  if (typeof v === 'number' && Number.isNaN(v)) return;          // field is mid-edit (empty): wait for a real number
  clearTimeout(setTimer); setTimer = setTimeout(() => saveSetting(t.dataset.setting, v, false), 400);
});
document.addEventListener('change', e => { const t = e.target.closest('[data-setting][type=radio]'); if (t) saveSetting(t.dataset.setting, t.value); });
const saveSetting = safe(async (k, v, remount = true) => { await api('POST', '/api/settings', { [k]: v }); await loadState(); paintTop(); if (remount && S.route === 'settings') { const y = $('#main').scrollTop; mountSettings(); $('#main').scrollTop = y; } });
Object.assign(viewActions, {
  copy: el => copy(el.dataset.t), setdtype: el => saveSetting('dtype', el.dataset.v), setnotify: () => saveSetting('notify', !S.state.settings.notify),
});
