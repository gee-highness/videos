// Soundtrack per look: the shared voices, an orchestral bed composed to the same beats, hits on the reveals.
// Run from the repo root (needs orchestra samples):  node projects/lab01-styles/mix.cjs
const fs = require('fs'), path = require('path'), { execFileSync, spawnSync } = require('child_process');
const orchestra = require('../../orchestra/orchestra.cjs');
const HERE = __dirname, AUDIO = path.join(HERE, 'audio');
const L = JSON.parse(fs.readFileSync(path.join(AUDIO, 'lines.json'), 'utf8'));
const at = (beat) => L.lines.find((x) => x.beat === beat).start;
// look: [mood for the first three beats, mood for the giving, key]
const SCORE = { comic: ['sneaky', 'triumph', 2], cinema: ['calm', 'triumph', 2], clay: ['comedy', 'calm', 5], neon: ['tension', 'wonder', 9], toy: ['glam', 'island', 5] };
if (!orchestra.available()) throw new Error('orchestra samples missing: bash orchestra/fetch.sh');

for (const [look, [a, b, key]] of Object.entries(SCORE)) {
  const music = path.join(AUDIO, `${look}-music.wav`), out = path.join(AUDIO, `${look}-mix.wav`);
  const numberAt = L.lines[0].words[4][1], yearAt = L.lines[1].words.at(-2)[1];
  orchestra.score(music, L.duration, [[0, a], [at('give') - 0.2, b]],
    [[numberAt, 'ding'], [yearAt, 'chime'], [at('ask') - 0.1, 'riser'], [at('give') + 1.4, 'chime']], { seed: 7, key });
  const inputs = L.lines.flatMap((x) => ['-i', path.join(AUDIO, x.wav)]);
  const delays = L.lines.map((x, i) => `[${i}:a]adelay=${Math.round(x.start * 1000)}|${Math.round(x.start * 1000)},aformat=channel_layouts=stereo[v${i}]`).join(';');
  const n = L.lines.length;
  const graph = `${delays};${L.lines.map((_, i) => `[v${i}]`).join('')}amix=inputs=${n}:normalize=0,apad,atrim=0:${L.duration},loudnorm=I=-16:TP=-1.5:LRA=7,aresample=44100,asplit=2[voice][key];` +
    `[${n}:a]volume=-1dB[m];[m][key]sidechaincompress=threshold=0.03:ratio=5:attack=15:release=300[duck];[voice][duck]amix=inputs=2:normalize=0,alimiter=limit=0.89:level=false,atrim=0:${L.duration}[out]`;
  execFileSync('ffmpeg', ['-y', '-v', 'error', ...inputs, '-i', music, '-filter_complex', graph, '-map', '[out]', '-ar', '44100', '-c:a', 'pcm_s16le', out]);
  const r = spawnSync('ffmpeg', ['-nostats', '-i', out, '-af', 'ebur128', '-f', 'null', '-'], { encoding: 'utf8' }).stderr;
  console.log(look, 'loudness', (/Integrated loudness:\s*\n\s*I:\s+(-?[\d.]+)/.exec(r) || [])[1], 'LUFS');
}
