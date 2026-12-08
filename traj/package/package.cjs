// traj package <id>: the folder the owner uploads from by hand. Drafts only: titles and descriptions are the owner's to edit.
const fs = require('fs'), path = require('path');
const { writeText, writeJSON, projectDir, mmss, words, sentences, ensureDir, esc } = require('../core/util.cjs'), cfg = require('../core/config.cjs');
const { PLATFORMS, SAFE } = require('./platforms.cjs'), { spoken } = require('../script/parse.cjs');
const clean = (t) => spoken(t).replace(/\s+/g, ' ').trim();
const cap = (s, n) => (s.length <= n ? s : s.slice(0, n - 1).replace(/\s+\S*$/, '') + '…');
function hook(v) { const first = v.shots.find((s) => s.narration.length && s.speaker !== 'emma'); return first ? sentences(clean(first.text))[0] : v.meta.title || v.id; }
function titles(v) {
  const t = v.meta.title || v.id, h = hook(v).replace(/[.!?]+$/, '');
  return [t, cap(h, 60), cap(`${t.replace(/\.$/, '')}: what happens next`, 60)].filter((x, i, a) => a.indexOf(x) === i);
}
function hashtags(v, n) { const tags = (v.meta.tags || '').split(/\s+/).filter(Boolean).map((x) => '#' + x.replace(/^#/, '')); const base = [cfg.channel.hashtag, ...tags.filter((x) => x.toLowerCase() !== cfg.channel.hashtag.toLowerCase())]; return base.slice(0, n).join(' '); }
function chapters(v) { return v.chapters.map((c) => `${mmss(c.start)} ${c.title}`).join('\n'); }
function build(v, urls = {}) {
  const dir = ensureDir(path.join(projectDir(v.id), 'package')), caps = ensureDir(path.join(dir, 'captions')), type = v.format === 'long' ? 'long' : (v.meta.format === 'teaser' ? 'teaser' : 'short');
  const wall = `${cfg.site.base}/v/${v.id}`, u = { ...urls, wall }, T = titles(v), made = [];
  writeText(path.join(dir, 'titles.txt'), T.map((t, i) => `${i + 1}. ${t} (${t.length} characters)`).join('\n') + '\n\nPick one and edit it. Keep under 60 characters for YouTube.\n');
  if (type === 'long') {
    const desc = [`${hook(v)}`, '', clean(v.meta.title || ''), '', 'CHAPTERS', chapters(v), '', `EVERY SOURCE, claim by claim: ${wall}`, 'Labels: FACT (two sources), REPORTED (one source), ANALYSIS (our reading), SPECULATION (a forecast, with a signal meter).', '',
      'DISCLOSURE: narration is a synthetic voice; pictures are 3D renders and licensed footage, credited on the source wall.', '', hashtags(v, 5)].join('\n');
    writeText(path.join(dir, 'description.txt'), desc + '\n'); made.push('description.txt');
    writeText(path.join(dir, 'chapters.txt'), chapters(v) + '\n'); made.push('chapters.txt');
    writeText(path.join(dir, 'pinned-comment.txt'), `Every source for this video, claim by claim: ${wall}\nWhich future do you think is likeliest? Tell me below. Corrections will be pinned here.\n`); made.push('pinned-comment.txt');
  } else {
    for (const [k, p] of Object.entries(PLATFORMS)) {
      const text = [hook(v), '', cap(clean(v.shots.slice(1, 4).map((s) => s.text).join(' ')), 180), '', p.cta(cfg, u), `Sources: ${p.links.includes('clickable') || ['facebook', 'x', 'threads', 'linkedin'].includes(k) ? wall : '(on the source wall, link in bio)'}`, '', hashtags(v, p.tags)].join('\n');
      writeText(path.join(caps, `${p.ext}.txt`), text + '\n'); made.push(`captions/${p.ext}.txt`);
    }
    writeText(path.join(dir, 'pinned-comment.txt'), `${type === 'teaser' ? 'The full video is on the channel on Sunday. ' : ''}Every source: ${wall}\n`); made.push('pinned-comment.txt');
  }
  writeText(path.join(dir, 'sources-line.txt'), `Every source for this video: ${wall}\n`);
  const items = type === 'long' ? ['Upload the video; paste a title and description.txt; add chapters.', 'Upload captions (.srt) if made.', 'Pick a thumbnail.', 'Set the premiere for Sunday 17:00.', 'Paste pinned-comment.txt.', 'Upload the podcast MP3 (podcast/episode.mp3) with notes.md.', 'traj links <id> youtube=<url> podcast=<url>.', 'Check the source wall page is live.']
    : ['Export per platform (traj package <id> --export) or use the master.', ...Object.values(PLATFORMS).map((p) => `${p.name} (${p.ext}): caption = captions/${p.ext}.txt; links: ${p.links}`), 'Post the same day, within two hours.', 'traj links <id> shorts=<url> reels=<url> ...', 'Check the source wall page is live.'];
  writeText(path.join(dir, 'post-checklist.md'), `# Post checklist: ${v.meta.title || v.id} (${type})\n\n${items.map((x) => '- [ ] ' + x).join('\n')}\n\nSafe frame (1080x1920): keep text inside left ${SAFE.left}, right ${SAFE.right}, top ${SAFE.top}, bottom ${SAFE.bottom} px.\n`);
  writeJSON(path.join(dir, 'package.json'), { schema: 1, id: v.id, type, titles: T, files: made, wall });
  return { dir, type, files: made.length + 4 };
}
module.exports = { build, titles, hook, hashtags };
