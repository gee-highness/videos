// Podcast episode: audio-only mix with ID3 chapters + cover (laptop, ffmpeg). Notes written anywhere.
const { spawnSync } = require('child_process'), fs = require('fs'), path = require('path');
const { projectDir, writeText, mmss } = require('../core/util.cjs'), cfg = require('../core/config.cjs');
function notes(v) { const ch = v.chapters.map((c) => `${mmss(c.start)} ${c.title}`).join('\n'); return `${v.meta.title || v.id}\n\n${v.meta.description || ''}\n\nChapters\n${ch}\n\nEvery source: ${cfg.site.base}/v/${v.id}/index.html\nVideo: (add link)\n`; }
function ffmeta(v, total) { let m = ';FFMETADATA1\ntitle=' + (v.meta.title || v.id) + '\nartist=' + cfg.channel.name + '\n'; v.chapters.forEach((c, i) => { const e = (v.chapters[i + 1] ? v.chapters[i + 1].start : total) * 1000; m += `[CHAPTER]\nTIMEBASE=1/1000\nSTART=${Math.round(c.start * 1000)}\nEND=${Math.round(e)}\ntitle=${c.title}\n`; }); return m; }
function build(v, mixWav, cover, out) { const d = path.join(projectDir(v.id), 'podcast'); fs.mkdirSync(d, { recursive: true }); writeText(path.join(d, 'notes.md'), notes(v));
  const total = v.shots.length ? v.shots[v.shots.length - 1].end : 0, mf = path.join(d, 'chapters.ffmeta'); writeText(mf, ffmeta(v, total));
  const args = ['-y', '-i', mixWav, '-i', mf]; if (cover && fs.existsSync(cover)) args.push('-i', cover); args.push('-map_metadata', '1', '-map', '0:a'); if (cover && fs.existsSync(cover)) args.push('-map', '2:v', '-c:v', 'mjpeg', '-id3v2_version', '3');
  args.push('-af', `loudnorm=I=${cfg.loudness.podcast}:TP=-1.5:LRA=11`, '-c:a', 'libmp3lame', '-b:a', '128k', out || path.join(d, v.id + '.mp3')); const r = spawnSync('ffmpeg', args, { encoding: 'utf8' }); return { ok: r.status === 0, err: r.stderr && r.stderr.slice(-400), file: out || path.join(d, v.id + '.mp3') }; }
module.exports = { notes, ffmeta, build };
