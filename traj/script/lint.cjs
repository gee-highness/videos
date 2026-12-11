// Lint rules for scripts (docs/TRAJECTORY_ENGINE.md section C). Every finding: { level: FAIL|WARN, code, msg, shot?, line? }.
const fs = require('fs'), path = require('path');
const { words, sentences, projectDir, mmss, readJSON } = require('../core/util.cjs');
const cfg = require('../core/config.cjs'), { spoken } = require('./parse.cjs');
const FUTURE = /\b(will|going to|is set to|are set to|shall)\b/i;
const ADVICE = /\b(you should (buy|sell|invest)|guaranteed returns?|financial advice|can't lose|cannot lose|get rich)\b/i;
const ACCUSE = /\b(is|was|are|were) (guilty|a criminal|a fraud|a liar|corrupt)\b/i;

function lint(v, opts = {}) {
  const out = [], add = (level, code, msg, s) => out.push({ level, code, msg, shot: s ? s.id : undefined, line: s ? s.line : undefined });
  const long = v.format === 'long', labels = long && v.meta.labels !== 'off', P = projectDir(v.id);
  v.errors.forEach((e) => out.push({ level: 'FAIL', code: 'SYNTAX', msg: e.msg, line: e.line }));
  const research = opts.research !== undefined ? opts.research : readJSON(path.join(P, 'research.json'), null);
  const factIds = research ? new Set((research.facts || []).map((f) => f.id)) : null;
  const quotes = research ? (research.quotes || []).map((q) => q.text) : null;
  require('../../essay/treatment.cjs').problems(v.shots.map((s) => { const m = s.clip ? { kind: 'clip' } : s.shot ? { kind: 'shot' } : null; if (m) { const t = String(s.clip || s.shot), c = t.split('|'); m.credit = (c[1] || '').trim(); const r = /([\d:.]+)-([\d:.]+)/.exec(c[0]); if (r && m.kind === 'clip') { const tc = (x) => x.includes(':') ? x.split(':').reduce((a, q) => a * 60 + +q, 0) : +x; m.seconds = tc(r[2]) - tc(r[1]); } } return { id: s.id, desc: s.desc, seconds: s.duration, host: !!s.host, media: m || undefined }; }), v.meta).forEach((x) => add('WARN', x.split(':')[0], x.slice(x.indexOf(':') + 2)));
  // ----- length
  const limit = parseFloat(v.meta.limit) || (long ? cfg.long.max : cfg.shortLimit);
  if (long) { if (v.metrics.seconds < cfg.long.min) add('FAIL', 'LENGTH', `${mmss(v.metrics.seconds)} is under the 10 minute floor (${v.metrics.words} words; a 15 minute video needs about ${Math.round(cfg.long.target / 60 * cfg.wpm)})`);
    else if (v.metrics.seconds > cfg.long.max) add('FAIL', 'LENGTH', `${mmss(v.metrics.seconds)} is over the 20 minute ceiling`);
    else if (v.metrics.seconds < cfg.long.target - 120) add('WARN', 'LENGTH', `${mmss(v.metrics.seconds)} is short of the 15 minute target`); }
  else { const t = v.metrics.seconds - v.shots.filter((x) => x.low).reduce((a, x) => a + x.duration, 0);
    if (t > limit * 1.15) add('FAIL', 'LENGTH', `${Math.round(t)}s is over the ${limit}s limit even without [low] shots`);
    else if (v.metrics.seconds > limit) add('WARN', 'LENGTH', `${v.metrics.seconds}s runs over ${limit}s: [low] shots are dropped (${Math.round(t)}s left); confirm with essay check`); }
  if (!v.shots.length) add('FAIL', 'EMPTY', 'no shots: start each picture with [img] ...');
  if (long && v.chapters.length < 5) add('WARN', 'CHAPTERS', `only ${v.chapters.length} chapters; a 15 minute video wants 6 to 8`);
  // ----- music (docs: every video is scored in advance)
  v.shots.forEach((s, k) => { if ((k === 0 || s.chapterStart) && !s.music) add('FAIL', 'MUSIC', `shot ${s.id} opens ${s.chapterStart ? '"' + s.chapterStart + '"' : 'the video'} with no cue: add [music mood | what it should do]`, s);
    if (s.music && !s.music.why) add('WARN', 'MUSIC', `shot ${s.id} [music ${s.music.mood}] has no plan after the |`, s); });
  if (long) { const sp = v.shots.filter((s) => s.claims.some((c) => c.label === 'spec')); if (sp.length && !sp.some((s) => s.music && s.music.mood === 'speculation')) add('WARN', 'MUSIC', 'speculation claims with no [music speculation] cue (the channel sound for "now we are speculating")'); }
  // ----- cues, speech, pacing
  let lastAsk = 0;
  v.shots.forEach((s) => {
    const sp = spoken(s.text).toLowerCase();
    s.cues.forEach((c) => { if (!sp.includes(c.phrase.toLowerCase())) add('FAIL', 'SYNC', `[cue "${c.phrase}"] is not in shot ${s.id}'s narration`, s); });
    if (s.narration.length && /,[^,]+,[^,]+,[^,]+/.test(s.text) && !s.cues.length) add('WARN', 'SPEECH', `shot ${s.id} has a long comma list: split it or cue each item`, s);
    sentences(spoken(s.text)).forEach((x) => { if (words(x) > cfg.maxSentenceWords) add('WARN', 'SPEECH', `shot ${s.id}: a ${words(x)} word sentence ("${x.slice(0, 40)}..."): split it for the ear`, s); });
    if (ADVICE.test(s.text)) add('WARN', 'LEGAL', `shot ${s.id}: reads as financial advice; rephrase or add a disclaimer`, s);
    if (ACCUSE.test(s.text)) add('WARN', 'LEGAL', `shot ${s.id}: states wrongdoing as fact; label it a claim with a named source and add the reply`, s);
    if (s.low && s.music) add('WARN', 'MUSIC', `shot ${s.id} is [low] and carries a cue, lost if dropped`, s);
    if (s.speaker === 'emma') lastAsk = s.start;
    if (long && s.end - lastAsk > cfg.askEvery && s.n > 1 && s.speaker !== 'emma' && s.start - lastAsk > cfg.askEvery && !s._asked) { s._asked = true; add('WARN', 'PACING', `no Emma question for ${Math.round(s.start - lastAsk)}s before shot ${s.id}: add [ask]`, s); lastAsk = s.start; }
  });
  const avg = v.metrics.seconds / Math.max(1, v.shots.length); if (avg > 8.5) add('WARN', 'PACING', `average shot ${avg.toFixed(1)}s (aim 3 to 8): add pictures with [cue]`);
  // ----- truth system
  if (labels) {
    v.shots.forEach((s) => { if (s.speaker === 'emma') return;
      s.narration.forEach((x) => { if (x.claim) return;
        const digits = /\d/.test(x.text);
        if (digits) add('FAIL', 'LABEL', `shot ${s.id}: a sentence with a number has no label: [claim fact|reported|analysis|spec id]`, s);
        else if (words(x.text) > 12) add('WARN', 'LABEL', `shot ${s.id}: unlabeled sentence ("${x.text.slice(0, 40)}...")`, s); });
      s.claims.forEach((c) => {
        if (c.label === 'fact' && FUTURE.test(c.text)) add('FAIL', 'LABEL', `shot ${s.id}: a FACT with "will/going to" is a forecast: label it spec`, s);
        if ((c.label === 'fact' || c.label === 'reported') && !c.id) add('FAIL', 'LABEL', `shot ${s.id}: a ${c.label} claim needs a research id: [claim ${c.label} f12]`, s);
        if (c.id && factIds && c.label !== 'spec' && c.label !== 'analysis' && !factIds.has(c.id)) add('FAIL', 'RESEARCH', `shot ${s.id}: claim ${c.id} is not in research.json facts`, s); });
      if (s.meter && !s.meter.counter) add('FAIL', 'SPEC', `shot ${s.id}: a meter needs a counter-signal: [meter 3 | what points the other way]`, s); });
    if (!research) add('WARN', 'RESEARCH', 'no research.json: claims cannot be checked (traj research init)');
    v.scenarios.forEach((sc) => { if (sc.claims && sc.evidence < 3) add('FAIL', 'SPEC', `scenario "${sc.title || sc.when}": a speculation needs 3 evidence cards before it (has ${sc.evidence})`); if (sc.claims && !sc.meter) add('FAIL', 'SPEC', `scenario "${sc.title || sc.when}": no [meter n | counter-signal]`); });
    v.shots.forEach((s) => { if (s.claims.some((c) => c.label === 'spec') && !s.scenario) { if (s.evidence.length < 3) add('FAIL', 'SPEC', `shot ${s.id}: speculation outside a [scenario] needs 3 [evidence] lines and a [meter]`, s); if (!s.meter) add('FAIL', 'SPEC', `shot ${s.id}: speculation with no [meter]`, s); } });
    const closing = v.shots.slice(-6).some((s) => /change our mind|would prove|watch for/i.test(s.text)); if (!closing) add('WARN', 'STRUCTURE', 'no "what would change our mind" section near the end');
    if (!v.shots.some((s) => s.speaker === 'emma')) add('WARN', 'PACING', 'no Emma questions: the podcast layer is missing');
  }
  if (quotes) v.shots.forEach((s) => { if (s.quote && !quotes.some((q) => q.replace(/\s+/g, ' ').trim() === s.quote.text.replace(/\s+/g, ' ').trim())) add('FAIL', 'QUOTE', `shot ${s.id}: the quote is not verbatim in research.json quotes`, s); });
  return out;
}
const summary = (list) => ({ fail: list.filter((x) => x.level === 'FAIL').length, warn: list.filter((x) => x.level === 'WARN').length });
module.exports = { lint, summary };
