#!/usr/bin/env node
// Reusable stock-footage library. Clips are saved once in assets/stock/clips and reused by every video.
//   node essay/stock.cjs find <term> [--pages 2]          list Mixkit clips for a term (no download)
//   node essay/stock.cjs get <term> [--n 6] [--tags a,b]   download new clips for a term into the library
//   node essay/stock.cjs add <file> --credit "Name, site" --licence "CC BY 4.0" [--url U] [--tags a,b] [--title T]
//   node essay/stock.cjs harvest <projectId>               copy a project's raw clips into the library
//   node essay/stock.cjs search <words...> [--max 12]      search the library (tags, title, description)
//   node essay/stock.cjs list [--tag t]                    list the library
//   node essay/stock.cjs sheet [--tag t | --ids a,b]       contact sheet (assets/stock/sheets/) to LOOK at
//   node essay/stock.cjs use <id> [projectId]              print the [clip] line (and copy to the project)
// Media files are git-ignored; index.json (titles, credits, licences, tags) is text and can be committed.
const fs = require('fs'), path = require('path'), cp = require('child_process');
const ROOT = path.resolve(__dirname, '..');
const LIB = path.join(ROOT, 'assets', 'stock');
const CLIPS = path.join(LIB, 'clips'), SHEETS = path.join(LIB, 'sheets'), INDEX = path.join(LIB, 'index.json');
const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) TheTrajectory-stock-library';
const MIXKIT_LICENCE = 'Mixkit Free Video License (commercial use allowed, no attribution required; https://mixkit.co/license/#videoFree)';

fs.mkdirSync(CLIPS, { recursive: true }); fs.mkdirSync(SHEETS, { recursive: true });
const load = () => (fs.existsSync(INDEX) ? JSON.parse(fs.readFileSync(INDEX, 'utf8')) : { schema: 1, clips: [] });
const save = (ix) => fs.writeFileSync(INDEX, JSON.stringify(ix, null, 1));
const slug = (s) => String(s).toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
const arg = (name, dflt) => { const i = process.argv.indexOf('--' + name); return i > 0 ? process.argv[i + 1] : dflt; };
const positional = () => { const out = []; const a = process.argv.slice(3); for (let i = 0; i < a.length; i++) { if (a[i].startsWith('--')) i++; else out.push(a[i]); } return out; };

function probe(file) {
  try {
    const j = JSON.parse(cp.execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration:stream=width,height', '-of', 'json', file], { encoding: 'utf8' }));
    const v = (j.streams || []).find((s) => s.width) || {};
    return { duration: +(+j.format.duration).toFixed(2), width: v.width, height: v.height };
  } catch (e) { return {}; }
}

async function mixkitPage(url) {
  const r = await fetch(url, { headers: { 'user-agent': UA } });
  if (!r.ok) return [];
  const html = await r.text();
  const items = [];
  for (const m of html.matchAll(/<script[^>]*ld\+json[^>]*>([\s\S]*?)<\/script>/g)) {
    let j; try { j = JSON.parse(m[1]); } catch (e) { continue; }
    const walk = (n) => {
      if (Array.isArray(n)) return n.forEach(walk);
      if (n && typeof n === 'object') {
        if (n['@type'] === 'VideoObject' && n.contentUrl) {
          const id = (n.contentUrl.match(/videos\/(\d+)\//) || [])[1];
          items.push({ id, title: (n.name || '').trim(), description: (n.description || '').trim(), url: (n['@id'] || '').replace(/#video$/, ''), file: n.contentUrl });
        }
        Object.values(n).forEach(walk);
      }
    };
    walk(j);
  }
  return items.filter((x) => x.id);
}

async function mixkitFind(term, pages) {
  const seen = new Map();
  const s = slug(term);
  for (const base of [`https://mixkit.co/free-stock-video/${s}/`, `https://mixkit.co/free-stock-video/discover/${s}/`]) {
    for (let p = 1; p <= pages; p++) {
      const items = await mixkitPage(p === 1 ? base : `${base}?page=${p}`);
      if (!items.length) break;
      items.forEach((i) => seen.set(i.id, i));
    }
  }
  return [...seen.values()];
}

async function download(url, dest) {
  const r = await fetch(url, { headers: { 'user-agent': UA } });
  if (!r.ok) throw new Error('HTTP ' + r.status + ' ' + url);
  fs.writeFileSync(dest, Buffer.from(await r.arrayBuffer()));
}

const cmds = {
  async find() {
    const term = positional().join(' '); if (!term) return console.log('usage: find <term>');
    const items = await mixkitFind(term, +arg('pages', 1));
    const have = new Set(load().clips.map((c) => c.id));
    items.forEach((i) => console.log(`${have.has('mixkit-' + i.id) ? '[have] ' : '       '}${i.id}  ${i.title}  |  ${i.description.slice(0, 110)}`));
    console.log(items.length + ' clips');
  },
  async seed() {
    // the standing vocabulary of B-roll for news and explainer videos; re-run any time, it only adds new clips
    const terms = fs.readFileSync(path.join(__dirname, 'stock-terms.txt'), 'utf8').split(/\r?\n/).map((x) => x.trim()).filter((x) => x && !x.startsWith('#'));
    const n = arg('n', '5');
    for (const t of terms) { process.argv = [process.argv[0], process.argv[1], 'get', ...t.split(' '), '--n', n]; console.log('== ' + t); await cmds.get(); }
  },
  async get() {
    const term = positional().join(' '); if (!term) return console.log('usage: get <term> [--n 6]');
    const n = +arg('n', 6); const extra = (arg('tags', '') || '').split(',').filter(Boolean);
    const ix = load(); const have = new Set(ix.clips.map((c) => c.id));
    const items = (await mixkitFind(term, 2)).filter((i) => !have.has('mixkit-' + i.id)).slice(0, n);
    for (const i of items) {
      const id = 'mixkit-' + i.id, dest = path.join(CLIPS, id + '.mp4');
      try {
        // 720p keeps the library small (long videos render at 720p and are upscaled); --quality 1080 keeps the 1080p file
        const q = arg('quality', '720'); const want = i.file.replace(/-1080\.mp4$/, '-' + q + '.mp4');
        try { await download(want, dest); } catch (e) { await download(i.file, dest); }
      } catch (e) { console.log('skip', id, e.message); continue; }
      const meta = probe(dest);
      const words = (i.title + ' ' + i.description).toLowerCase().match(/[a-z]{4,}/g) || [];
      const tags = [...new Set([slug(term), ...extra, ...words.slice(0, 14)])];
      ix.clips.push({ id, file: path.relative(LIB, dest).replace(/\\/g, '/'), title: i.title, description: i.description, source: 'Mixkit', url: i.url, licence: MIXKIT_LICENCE, credit: 'Mixkit', tags, added: new Date().toISOString().slice(0, 10), ...meta });
      save(ix); console.log('saved', id, i.title, meta.duration + 's', meta.width + 'x' + meta.height);
    }
    console.log(items.length + ' new clips; library now ' + ix.clips.length);
  },
  add() {
    const f = positional()[0]; if (!f || !fs.existsSync(f)) return console.log('usage: add <file> --credit --licence');
    const credit = arg('credit'), licence = arg('licence'); if (!credit || !licence) return console.log('--credit and --licence are required (we never keep a clip without them)');
    const ix = load(); const id = arg('id', slug(path.basename(f, path.extname(f))));
    if (ix.clips.find((c) => c.id === id)) return console.log('already in library: ' + id);
    const dest = path.join(CLIPS, id + path.extname(f)); fs.copyFileSync(f, dest);
    ix.clips.push({ id, file: path.relative(LIB, dest).replace(/\\/g, '/'), title: arg('title', id), description: arg('description', ''), source: arg('source', credit), url: arg('url', ''), licence, credit, tags: (arg('tags', '') || '').split(',').filter(Boolean), added: new Date().toISOString().slice(0, 10), ...probe(dest) });
    save(ix); console.log('added ' + id);
  },
  harvest() {
    const pid = positional()[0]; const dir = path.join(((r,i)=>{const a=require('path').join(r,'projects',i);return require('fs').existsSync(a)?a:require('path').join(r,'projects','test',i)})(ROOT, pid), 'media', 'raw');
    if (!fs.existsSync(dir)) return console.log('no ' + dir);
    const ix = load(); let n = 0;
    for (const f of fs.readdirSync(dir).filter((x) => /\.(mp4|mov|webm|mkv)$/i.test(x))) {
      const id = slug(pid + '-' + path.basename(f, path.extname(f)));
      if (ix.clips.find((c) => c.id === id)) continue;
      const dest = path.join(CLIPS, id + path.extname(f)); fs.copyFileSync(path.join(dir, f), dest);
      ix.clips.push({ id, file: path.relative(LIB, dest).replace(/\\/g, '/'), title: f, description: '', source: 'project ' + pid, url: '', licence: 'check projects/' + pid + '/media-review.md before reuse', credit: 'see media-review.md', tags: [pid], added: new Date().toISOString().slice(0, 10), needs_review: true, ...probe(dest) });
      n++;
    }
    save(ix); console.log('harvested ' + n + ' clips (flagged needs_review: confirm licence before reuse)');
  },
  search() {
    const words = positional().join(' ').toLowerCase().match(/[a-z0-9]+/g) || [];
    const sc = load().clips.map((c) => { const hay = (c.tags.join(' ') + ' ' + c.title + ' ' + c.description).toLowerCase(); return { c, s: words.reduce((a, w) => a + (hay.includes(w) ? 1 : 0), 0) }; }).filter((x) => x.s).sort((a, b) => b.s - a.s).slice(0, +arg('max', 12));
    sc.forEach(({ c, s }) => console.log(`${s}  ${c.id}  ${c.duration}s  ${c.title}  |  ${c.description.slice(0, 90)}`));
    if (!sc.length) console.log('nothing: run `get <term>` to add clips');
  },
  list() {
    const t = arg('tag'); const cl = load().clips.filter((c) => !t || c.tags.includes(t));
    cl.forEach((c) => console.log(`${c.id}  ${c.duration}s  ${c.width}x${c.height}  ${c.title}`)); console.log(cl.length + ' clips');
  },
  sheet() {
    const t = arg('tag'), ids = (arg('ids', '') || '').split(',').filter(Boolean);
    const cl = load().clips.filter((c) => (ids.length ? ids.includes(c.id) : !t || c.tags.includes(t))).slice(0, 24);
    if (!cl.length) return console.log('no clips');
    const out = path.join(SHEETS, (t || ids[0] || 'all') + '.png'); const args = ['-v', 'error', '-y'];
    cl.forEach((c) => args.push('-ss', '1', '-i', path.join(LIB, c.file)));
    const f = cl.map((c, i) => `[${i}:v]scale=320:180:force_original_aspect_ratio=decrease,pad=320:180:(ow-iw)/2:(oh-ih)/2,drawtext=text='${c.id.slice(-8)}':x=4:y=4:fontsize=14:fontcolor=white:box=1:boxcolor=black@0.6[v${i}]`).join(';');
    const cols = 4; const stack = cl.map((_, i) => `[v${i}]`).join('') + `xstack=inputs=${cl.length}:layout=` + cl.map((_, i) => `${(i % cols) * 320}_${Math.floor(i / cols) * 180}`).join('|') + '[o]';
    args.push('-filter_complex', f + ';' + stack, '-map', '[o]', '-frames:v', '1', out);
    try { cp.execFileSync('ffmpeg', args); console.log(out); } catch (e) { console.log('sheet failed (drawtext font?): ' + String(e.message).slice(0, 200)); }
  },
  use() {
    const [id, pid] = positional(); const c = load().clips.find((x) => x.id === id); if (!c) return console.log('unknown id');
    let p = path.join(LIB, c.file);
    if (pid) { const d = path.join(((r,i)=>{const a=require('path').join(r,'projects',i);return require('fs').existsSync(a)?a:require('path').join(r,'projects','test',i)})(ROOT, pid), 'media', 'raw'); fs.mkdirSync(d, { recursive: true }); p = path.join(d, path.basename(c.file)); fs.copyFileSync(path.join(LIB, c.file), p); }
    console.log(`[clip] ${path.relative(ROOT, p).replace(/\\/g, '/')} 0:00-0:0${Math.min(4, Math.floor(c.duration || 4))} mute | ${c.title}, ${c.credit}`);
    console.log('licence: ' + c.licence);
  },
};
const cmd = process.argv[2];
if (!cmds[cmd]) { console.log(fs.readFileSync(__filename, 'utf8').split('\n').slice(1, 12).join('\n')); process.exit(0); }
Promise.resolve(cmds[cmd]()).catch((e) => { console.error(e); process.exit(1); });
