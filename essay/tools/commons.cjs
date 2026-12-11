#!/usr/bin/env node
/* Fetch credited, freely licensed photos from Wikimedia Commons for a project's plan.json media list.
   node essay/tools/commons.cjs <id> [name ...]
   plan.json "media": [{ "name": "court", "search": "Daniel Patrick Moynihan United States Courthouse", "count": 2 }]
   -> projects/<id>/media/raw/court-1.jpg, court-2.jpg (1600 px), media/raw/credits.json ("Author, licence" per file)
      and projects/<id>/image-credits.md. Files already there are kept. Only CC0, CC BY, CC BY-SA and public domain, 1200 px or wider.
   Look at every picture before using it: no real faces in B-roll (docs/BROLL_STYLE.md). */
const fs = require('fs'), path = require('path');
const ROOT = path.join(__dirname, '..', '..');
const [id, ...only] = process.argv.slice(2);
if (!id) { console.log(fs.readFileSync(__filename, 'utf8').split('*/')[0]); process.exit(1); }
const P = fs.existsSync(path.join(ROOT, 'projects', id)) ? path.join(ROOT, 'projects', id) : path.join(ROOT, 'projects', 'test', id);
const plan = JSON.parse(fs.readFileSync(path.join(P, 'plan.json'), 'utf8'));
const RAW = path.join(P, 'media', 'raw'); fs.mkdirSync(RAW, { recursive: true });
const CJ = path.join(RAW, 'credits.json'), credits = fs.existsSync(CJ) ? JSON.parse(fs.readFileSync(CJ, 'utf8')) : {};
const UA = 'video-media-kit/1.0 (non-commercial research tool)';
const free = (l) => /^(cc0|cc[- ]by(-sa)?[- ]?[0-9.]*|public domain|pd)/i.test(l.trim());
const get = async (u) => {
  for (let i = 0; ; i++) {
    try { const r = await fetch(u, { headers: { 'User-Agent': UA } }); if (!r.ok) throw new Error(r.status + ' ' + u); return r; }
    catch (e) { if (i >= 2) throw e; await new Promise((ok) => setTimeout(ok, 1500 * (i + 1))); }
  }
};
let missed = 0;
const clean = (h) => h.replace(/<[^>]+>/g, '').replace(/\s+/g, ' ').trim();

(async () => {
  const rows = [];
  for (const m of plan.media || []) {
    if (!m.name || !m.search || (only.length && !only.includes(m.name))) continue;
    const want = Math.max(1, Math.min(6, +m.count || 2));
    const have = Array.from({ length: want }, (_, i) => `${m.name}-${i + 1}.jpg`).filter((f) => fs.existsSync(path.join(RAW, f)));
    if (have.length >= want) { console.log(`${m.name}: already have ${have.length}`); continue; }
    const q = 'https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=search&gsrnamespace=6&gsrlimit=20&gsrsearch=' +
      encodeURIComponent(m.search + ' filetype:bitmap') + '&prop=imageinfo&iiprop=url|size|extmetadata&iiurlwidth=1600';
    let pages = [];
    try { pages = Object.values(((await (await get(q)).json()).query || {}).pages || {}).sort((a, b) => a.index - b.index); } catch (e) { console.log(`${m.name}: search failed (${e.message}): is the laptop online?`); missed++; continue; }
    let n = have.length;
    for (const p of pages) {
      if (n >= want) break;
      const ii = (p.imageinfo || [])[0]; if (!ii || ii.width < 1200) continue;
      const md = ii.extmetadata || {}, lic = clean((md.LicenseShortName || {}).value || ''), who = clean((md.Artist || {}).value || '') || 'unknown author';
      if (!free(lic)) continue;
      const f = `${m.name}-${n + 1}.jpg`;
      try { fs.writeFileSync(path.join(RAW, f), Buffer.from(await (await get(ii.thumburl || ii.url)).arrayBuffer())); } catch { continue; }
      credits[f] = `${who.slice(0, 60)}, ${/public domain|^pd/i.test(lic) ? 'public domain' : lic}`;
      rows.push(`| ${f} | ${p.title.replace('File:', '')} | ${who} | ${lic} | ${ii.descriptionurl} |`); n++;
    }
    if (!n) { missed++; console.log(`${m.name}: nothing usable found: try other search words (a named building, place or object)`); } else console.log(`${m.name}: ${n} of ${want}`);
  }
  fs.writeFileSync(CJ, JSON.stringify(credits, null, 1));
  const md = path.join(P, 'image-credits.md');
  if (!fs.existsSync(md)) fs.writeFileSync(md, '# Image credits (Wikimedia Commons)\nCheck each file page before posting.\n\n| file | Commons file | author | licence | page |\n|---|---|---|---|---|\n');
  if (rows.length) fs.appendFileSync(md, rows.join('\n') + '\n');
  if (missed) { console.log(`FAILED: ${missed} search(es) found nothing`); process.exitCode = 1; }
  console.log('media done: ' + rows.length + ' new');
})();
