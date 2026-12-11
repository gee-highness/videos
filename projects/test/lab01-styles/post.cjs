// Frames + soundtrack + captions + channel/host placeholders + the look's grade -> out/<look>.mp4 (1080x1920).
// Run:  node projects/lab01-styles/post.cjs comic cinema ...   (also: cinema-picture = flat picture host over the 3D world)
const fs = require('fs'), path = require('path'), { execFileSync } = require('child_process');
const HERE = __dirname;
const L = JSON.parse(fs.readFileSync(path.join(HERE, 'audio', 'lines.json'), 'utf8'));
const abgr = (hex) => `&H00${hex.slice(5, 7)}${hex.slice(3, 5)}${hex.slice(1, 3)}`.toUpperCase().replace('&H', '&H');
const LOOK = {
  comic: { hi: '#ffd21f', box: '#150f33', label: 'A · COMIC POP', grade: 'rgbashift=rh=-4:bh=4,eq=contrast=1.05:saturation=1.08,noise=alls=7:allf=t' },
  cinema: { hi: '#ffb64d', box: '#14131a', label: 'B · CINEMATIC DUSK', grade: 'format=gbrp,split[a][b];[b]gblur=sigma=22,eq=brightness=-0.1[g];[a][g]blend=all_mode=screen:all_opacity=0.28,vignette=PI/5,noise=alls=5:allf=t' },
  clay: { hi: '#ffd166', box: '#4a3b34', label: 'C · CLAY STOP-MOTION', grade: 'eq=contrast=1.05:saturation=1.1:gamma_r=1.03,vignette=PI/6,noise=alls=6:allf=t' },
  neon: { hi: '#00f0ff', box: '#05060d', label: 'D · NEON NIGHT', grade: 'format=gbrp,split[a][b];[b]curves=all=\'0/0 0.55/0.05 1/1\',gblur=sigma=20[g];[a][g]blend=all_mode=screen:all_opacity=0.75,vignette=PI/5' },
  toy: { hi: '#ff5d8f', box: '#3a3555', label: 'E · TOY WORLD', grade: 'eq=contrast=1.07:saturation=1.12' },
};
LOOK['cinema-picture'] = { ...LOOK.cinema, label: 'B2 · CINEMATIC, PICTURE HOST' };
LOOK['cinema-me'] = { ...LOOK.cinema, label: 'B3 · CINEMATIC, YOUR HOST' };
LOOK['clay-me'] = { ...LOOK.clay, label: 'C2 · CLAY, YOUR HOST' };
LOOK.half = { ...LOOK.cinema, label: 'F · HALF 3D, HALF STUDIO', grade: 'null' };   // frames arrive already graded (half.sh)

const t = (s) => `${Math.floor(s / 3600)}:${String(Math.floor(s / 60) % 60).padStart(2, '0')}:${(s % 60).toFixed(2).padStart(5, '0')}`;

function captions(look) {
  const C = LOOK[look];
  let ass = `[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Anton,88,&H00FFFFFF,&H00FFFFFF,${abgr(C.box)},&H80000000,0,0,0,0,100,100,1,0,1,9,4,5,60,60,0,1
Style: Brand,Anton,40,&H00FFFFFF,&H00FFFFFF,${abgr(C.box)},&H00000000,0,0,0,0,100,100,3,0,3,10,0,5,0,0,0,1
Style: Name,Anton,46,${abgr(C.box)},&H00FFFFFF,${abgr(C.hi)},&H00000000,0,0,0,0,100,100,2,0,3,12,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 1,${t(0)},${t(L.duration)},Brand,,0,0,0,,{\\pos(540,110)}YOUR CHANNEL NAME
Dialogue: 1,${t(0)},${t(L.duration)},Brand,,0,0,0,,{\\pos(540,182)\\fs28}STYLE ${C.label}
Dialogue: 2,${t(0.5)},${t(3.1)},Name,,0,0,0,,{\\fad(150,150)\\move(1300,1430,830,1430,0,250)}HOST NAME
`;
  // three words at a time, the spoken one lit
  for (const line of L.lines) {
    for (let i = 0; i < line.words.length; i += 3) {
      const group = line.words.slice(i, i + 3);
      const groupEnd = i + 3 < line.words.length ? line.words[i + 3][1] : line.end + 0.1;
      group.forEach((w, k) => {
        const from = k === 0 ? group[0][1] : w[1], to = k + 1 < group.length ? group[k + 1][1] : groupEnd;
        const text = group.map((g, j) => (j === k ? `{\\1c${abgr(C.hi)}}${g[0].toUpperCase()}{\\1c&H00FFFFFF}` : g[0].toUpperCase())).join(' ');
        ass += `Dialogue: 0,${t(from)},${t(to)},Cap,,0,0,0,,{\\pos(540,1140)${k === 0 ? '\\fscx82\\fscy82\\t(0,90,\\fscx100\\fscy100)' : ''}}${text}\n`;
      });
    }
  }
  const file = path.join(HERE, 'audio', `${look}.ass`);
  fs.writeFileSync(file, ass);
  return `audio/${look}.ass`;
}

for (const look of process.argv.slice(2)) {
  const picture = look === 'cinema-picture';
  const frames = `media/frames/${picture ? 'cinema-nohost' : look}/%04d.png`;
  const ass = captions(look);
  const audio = `audio/${picture || look === 'half' || look === 'cinema-me' ? 'cinema' : look.replace('-me', '')}-mix.wav`;
  fs.mkdirSync(path.join(HERE, 'out'), { recursive: true });
  const base = `[0:v]scale=1080:1920:flags=lanczos,unsharp=5:5:0.5`;
  const finish = `${LOOK[look].grade},ass=${ass}:fontsdir=../../essay/fonts,fps=25,format=yuv420p[v]`;
  const args = ['-y', '-v', 'error', '-framerate', '12.5', '-i', frames, '-i', audio];
  let graph = `${base},${finish}`;
  if (picture) {
    args.push('-loop', '1', '-i', 'out/cinema-host.png');
    // the still picture slides in and breathes by a few pixels; nothing else about it moves
    graph = `${base}[bg];[2:v]scale=1080:1920[h];[bg][h]overlay=x='-700*pow(max(0\\,1-t/0.5)\\,2)':y='8*sin(2*PI*t/2.6)+10':shortest=1,${finish}`;
  }
  execFileSync('ffmpeg', [...args, '-filter_complex', graph, '-map', '[v]', '-map', '1:a', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium',
    '-c:a', 'aac', '-b:a', '192k', '-t', String(L.duration), '-movflags', '+faststart', `out/${look}.mp4`], { cwd: HERE, stdio: 'inherit' });
  console.log('out/' + look + '.mp4', (fs.statSync(path.join(HERE, 'out', look + '.mp4')).size / 1e6).toFixed(1), 'MB');
}
