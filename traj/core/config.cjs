// The channel and engine settings. Override any value in traj.config.json at the repo root.
const path = require('path'), { ROOT, readJSON } = require('./util.cjs');
const defaults = {
  channel: { name: 'The Trajectory', handle: '@TheTrajectory', handleFallback: '@TheTrajectoryShow', tagline: 'Where we stand. Where it is heading.', hashtag: '#TheTrajectory' },
  voices: { narrator: 'en-US-BrianMultilingualNeural', questioner: 'en-US-EmmaMultilingualNeural' },
  wpm: 116,                     // words a minute the narrator really speaks at (measured by essay check)
  fps: 25, drawingsPerSecond: 12.5,
  long: { min: 600, target: 900, max: 1200 },          // seconds
  shortLimit: 90, teaserRange: [60, 75],
  askEvery: 120,                // an Emma question at least every 120 s in long videos
  maxSentenceWords: 28,
  labels: { fact: { name: 'FACT', say: "Here's what we know.", colour: '#f5f5f5' }, reported: { name: 'REPORTED', say: 'reports', colour: '#9aa0a6' }, analysis: { name: 'ANALYSIS', say: "Here's how I read that.", colour: '#6ea8ff' }, spec: { name: 'SPECULATION', say: "Now we're speculating.", colour: '#ffb02e' } },
  bands: { unlikely: [0, 0.2], possible: [0.2, 0.5], likely: [0.5, 0.8], 'very likely': [0.8, 1] },
  loudness: { programme: -14, voiceShort: -16, music: -21, podcast: -16, truePeak: -1 },
  release: { day: 'Sunday', long: '17:00', shorts: ['12:00', '18:00'] },
  site: { base: 'https://example.vercel.app', dir: 'site' },
};
const merge = (a, b) => { for (const k of Object.keys(b || {})) a[k] = a[k] && typeof a[k] === 'object' && !Array.isArray(a[k]) && typeof b[k] === 'object' ? merge({ ...a[k] }, b[k]) : b[k]; return a; };
module.exports = merge(JSON.parse(JSON.stringify(defaults)), readJSON(path.join(ROOT, 'traj.config.json'), {}));
