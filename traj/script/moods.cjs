// The orchestra's moods (existing and the emotion palette in docs/MUSIC_PLAN.md) and the words a writer may use instead.
const MOODS = ['calm', 'glam', 'sneaky', 'tension', 'drama', 'triumph', 'island', 'sad', 'wonder', 'comedy', 'none',
  'dread', 'unease', 'urgency', 'awe', 'hope', 'history', 'data', 'speculation', 'reveal', 'resolve', 'irony'];
const ALIAS = {
  fear: 'dread', alarm: 'dread', threat: 'dread', menace: 'dread', worry: 'unease', suspicion: 'unease', surveillance: 'unease', uneasy: 'unease',
  crisis: 'urgency', race: 'urgency', deadline: 'urgency', panic: 'urgency', now: 'urgency', vast: 'awe', breakthrough: 'awe', scale: 'awe',
  optimism: 'hope', promise: 'hope', relief: 'hope', brighter: 'hope', loss: 'sad', grief: 'sad', sorrow: 'sad', regret: 'sad',
  memory: 'history', past: 'history', precedent: 'history', archive: 'history', analysis: 'data', numbers: 'data', logic: 'data', evidence: 'data',
  future: 'speculation', forecast: 'speculation', maybe: 'speculation', could: 'speculation', twist: 'reveal', shock: 'reveal', discovery: 'reveal', revelation: 'reveal',
  conclusion: 'resolve', advice: 'resolve', steady: 'resolve', takeaway: 'resolve', absurd: 'irony', hypocrisy: 'irony', anger: 'drama', outrage: 'drama', collapse: 'drama', fall: 'drama',
  win: 'triumph', victory: 'triumph', success: 'triumph', secret: 'sneaky', scheme: 'sneaky', sneak: 'sneaky', joke: 'comedy', ridiculous: 'comedy',
};
const DEFAULT_LEVEL = { sad: 0.5 };
const ALIAS_LEVEL = { grief: 0.8 };
const resolve = (w) => { w = String(w || '').toLowerCase(); if (MOODS.includes(w)) return { mood: w, alias: null, level: null }; if (ALIAS[w]) return { mood: ALIAS[w], alias: w, level: ALIAS_LEVEL[w] ?? null }; return null; };
module.exports = { MOODS, ALIAS, resolve };
