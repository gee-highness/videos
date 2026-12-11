/* The treatment rules (owner, 9 Dec 2026), checked for every script (docs/LONGFORM.md section 17, CLAUDE.md):
   LOFT   no shot outside the studio loft: every picture is the host or a 3D shot that names a loft zone, a real image/screenshot/clip,
          or a motion graphic; street, outdoors and other places are flagged (the city only as a view through the loft window).
   HOST   the host is on screen 20 to 50% of the running time (shots whose picture line names the host, or [host]).
   BROLL  every [shot] screenshot and [clip] carries a credit; a clip is 3 to 8 s; no AI-made or illustration pictures.
   Front matter `treatment: legacy` skips the checks (videos finished in the old style).
   shots: [{ id, desc, seconds, media?: { kind: 'clip'|'shot', credit, seconds }, host?: bool, card?: bool }] */
const OUTSIDE = /\b(street|outdoors?|outside(?! the window)|exterior|doorstep|pavement|sidewalk|skyline|hallway|park|beach|road|garden|forest|stadium|airport|building site|city at (dusk|night))\b/i;
const ZONE = /\b(loft|studio|story wall|wall|news desk|desk|lounge|research|window|door|host|screen|board|shelf|chair|sofa|couch|table|room)\b/i;
const GRAPHIC = /\b(chart|graph|map|timeline|counter|list|card|headline|screenshot|photo|image|clip|footage|diagram|ticker|meter|motion graphic)\b/i;
const FAKE = /\b(ai[- ]generated|midjourney|stable diffusion|dall-?e|illustration|cartoon)\b/i;

function problems(shots, meta = {}) {
  if (String(meta.treatment || '').toLowerCase() === 'legacy') return [];
  const out = [], add = (code, msg) => out.push(`${code}: ${msg}`);
  let total = 0, host = 0;
  shots.forEach((s) => {
    const d = (s.desc || '').toLowerCase(), real = !!s.media, sec = s.seconds || 0; total += sec;
    const isHost = s.host || /\bhost\b/.test(d); if (isHost) host += sec;
    if (OUTSIDE.test(d) && !/\bwindow\b/.test(d)) add('LOFT', `shot ${s.id} is outside the loft ("${s.desc.slice(0, 60)}"): every shot is inside the loft (zones: story wall, news desk, research desk, lounge, window)`);
    else if (!real && !s.card && !ZONE.test(d) && !GRAPHIC.test(d)) add('LOFT', `shot ${s.id} does not say where in the loft it is, or that it is a real image, screenshot, clip or motion graphic ("${s.desc.slice(0, 60)}")`);
    if (FAKE.test(d)) add('BROLL', `shot ${s.id} mentions AI-made or illustrated pictures: use real credited images, screenshots, clips, motion graphics or the Blender loft`);
    if (s.media) {
      if (!s.media.credit) add('BROLL', `shot ${s.id} ${s.media.kind === 'clip' ? 'clip' : 'screenshot'} has no credit: [${s.media.kind}] file ... | Source, Author`);
      if (s.media.kind === 'clip' && s.media.seconds && (s.media.seconds > 8.5 || s.media.seconds < 2.5)) add('BROLL', `shot ${s.id} clip is ${s.media.seconds.toFixed(1)} s: keep borrowed clips 3 to 8 s`);
    }
  });
  if (total > 0) { const share = host / total * 100; if (share < 20 || share > 50) add('HOST', `the host is on screen about ${share.toFixed(0)}% of the video (rule: 20 to 50%); name the host in the picture line (or [host]) for host shots and use B-roll for the rest`); }
  return out;
}
module.exports = { problems };
