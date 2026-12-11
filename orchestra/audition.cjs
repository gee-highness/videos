// 12-second audition of each mood, so the owner can judge by ear:  node orchestra/audition.cjs [mood ...] [--level=0.5]
// Writes orchestra/auditions/<mood>.mp3 (not committed) and prints loudness and peak per file.
const fs = require('fs'), path = require('path'), { execFileSync, spawnSync } = require('child_process');
const { score, moods } = require('./orchestra.cjs');
const lvl = process.argv.find((a) => a.startsWith('--level=')), level = lvl ? +lvl.slice(8) : 0.5;
const want = process.argv.slice(2).filter((a) => !a.startsWith('--')), list = want.length ? want : moods.filter((m) => m !== 'none');
const dir = path.join(__dirname, 'auditions'); fs.mkdirSync(dir, { recursive: true });
for (const m of list) {
  const wav = path.join(dir, m + '.wav'), mp3 = path.join(dir, m + (level !== 0.5 ? '-' + level : '') + '.mp3');
  score(wav, 12, [[0, m, level]], [], { seed: 11 });
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', wav, '-c:a', 'libmp3lame', '-b:a', '128k', mp3]); fs.rmSync(wav);
  const t = spawnSync('ffmpeg', ['-nostats', '-i', mp3, '-af', 'ebur128=peak=true', '-f', 'null', '-'], { encoding: 'utf8' }).stderr;
  const I = [...t.matchAll(/I:\s+(-?[\d.]+) LUFS/g)].pop(), P = [...t.matchAll(/Peak:\s+(-?[\d.]+) dBFS/g)].pop();
  console.log(m.padEnd(12), 'I', I ? I[1] : '?', 'LUFS  peak', P ? P[1] : '?', 'dBFS');
}
