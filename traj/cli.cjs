#!/usr/bin/env node
const fs = require('fs'), path = require('path');
const U = require('./core/util.cjs'), cfg = require('./core/config.cjs'), state = require('./core/state.cjs');
const P = require('./script/parse.cjs'), L = require('./script/lint.cjs'), G = require('./research/gates.cjs'), LG = require('./truth/ledger.cjs');
const PK = require('./package/package.cjs'), FZ = require('./site/finalize.cjs'), SB = require('./site/build.cjs'), RV = require('./review/audio-review.cjs'), TS = require('./topic/score.cjs'), PC = require('./podcast/podcast.cjs'), QA = require('./qa/audio.cjs'), WK = require('./workflow/week.cjs');
const [cmd, sub, ...rest] = process.argv.slice(2), flags = process.argv.filter((a) => a.startsWith('--')), pos = (a) => a.filter((x) => !x.startsWith('--'));
const out = (...a) => console.log(...a), die = (m) => { console.error('traj: ' + m); process.exit(1); };
const showLint = (list) => { list.forEach((i) => out(`${i.level} ${i.code}: ${i.msg}`)); const s = L.summary(list); out(`\n${s.fail} fail, ${s.warn} warn`); return s.fail === 0; };
const needId = (x) => x || die('give a video id, e.g. es09');
const is = (f) => flags.includes(f);
async function main() {
  switch (cmd) {
    case 'new': { const type = (flags.find((f) => /^--type=/.test(f)) || '--type=short').split('=')[1], id = WK.create(type, sub); out('created', id, type); break; }
    case 'status': { if (!sub) { fs.readdirSync(path.join(U.ROOT, 'projects')).filter((d) => fs.existsSync(path.join(U.ROOT, 'projects', d, 'state.json'))).forEach((d) => { const s = state.status(d); out(d.padEnd(8), s.stage.padEnd(12), s.next); }); } else { const s = state.status(sub); out(JSON.stringify(s, null, 1)); } break; }
    case 'next': { const s = state.status(needId(sub)); out(s.stage + ': ' + s.next); break; }
    case 'check': {
      const id = needId(rest[0]);
      if (sub === 'script') { const v = P.load(id); v.errors.forEach((e) => out('PARSE:', e)); const ok = showLint(L.lint(v, { research: G.load(id) })); state.advance(id, 'checked', ok); process.exit(ok ? 0 : 1); }
      else if (sub === 'research') { const r = G.load(id); if (!r) die('no research.json (traj research init ' + id + ')'); const ok = showLint(G.validate(r, { long: P.load(id).format === 'long' })); if (ok) state.advance(id, 'researched'); process.exit(ok ? 0 : 1); }
      else if (sub === 'audio') { const v = P.load(id); const bad = QA.lines(id, v, U.ROOT); bad.forEach((b) => out(`shot ${b.shot}: ${b.probs.join('; ')}`)); out(bad.length ? 'FAIL' : 'audio lines ok'); process.exit(bad.length ? 1 : 0); }
      else die('check script|research|audio <id>'); break; }
    case 'research': { const id = needId(rest[0]); if (sub === 'init') out('wrote', G.init(id, is('--long'))); else die('research init <id> [--long]'); break; }
    case 'ledger': {
      if (sub === 'add') { const j = JSON.parse(rest[0]); out(JSON.stringify(LG.add(j), null, 1)); }
      else if (sub === 'due') LG.due().forEach((p) => out(p.id, p.resolve_by, p.text));
      else if (sub === 'resolve') out(JSON.stringify(LG.resolve(rest[0], rest[1], rest.slice(2).join(' ')), null, 1));
      else if (sub === 'report') LG.report().forEach((r) => out(`${r.band}: ${r.n} resolved, ${Math.round(r.rate * 100)}% right (expected ${r.expected})`));
      else die('ledger add <json> | due | resolve <id> <hit|miss|partial> <note> | report'); break; }
    case 'package': { const id = needId(sub), v = P.load(id), urls = {}; flags.filter((f) => /^--url-/.test(f)).forEach((f) => { const [k, val] = f.slice(6).split('='); urls[k] = val; }); out(JSON.stringify(PK.build(v, urls), null, 1)); state.advance(id, 'packaged'); break; }
    case 'review': { const id = needId(rest[0]); if (sub === 'audio') { const l = RV.make(P.load(id)); out(`${l.length} lines, ${l.filter((x) => x.must).length} must-listen, ${l.filter((x) => x.spot).length} spot-check. Open projects/${id}/qa/review/review.html`); }
      else if (sub === 'check') { const r = RV.check(id); out(r.ok ? 'review complete' : 'BLOCKED: ' + r.why); if (r.ok) state.advance(id, 'reviewed'); process.exit(r.ok ? 0 : 1); } else die('review audio|check <id>'); break; }
    case 'finalize': { const id = needId(sub), v = P.load(id), rv = RV.check(id); if (!rv.ok && !is('--no-review')) die('audio review gate: ' + rv.why);
      const r = FZ.run(v, G.load(id), { allowUnarchived: is('--allow-unarchived'), published: U.today() }); r.problems.forEach((p) => out(`FAIL ${p.code}: ${p.msg}`)); if (r.problems.length) process.exit(1); out('wrote', r.file); state.advance(id, 'finalized'); break; }
    case 'links': { const id = needId(sub), l = {}; rest.forEach((a) => { const [k, ...v] = a.split('='); l[k] = v.join('='); }); FZ.setLinks(id, l); SB.build(); out('links saved, site rebuilt'); break; }
    case 'correct': { const id = needId(sub); FZ.correct(id, rest[0], rest.slice(1).join(' ')); SB.build(); out('correction recorded, site rebuilt'); break; }
    case 'site': { if (sub === 'backfill') { rest.forEach((id) => out('backfilled', id, SB.backfill(id).claims.length, 'claims')); } out(JSON.stringify(SB.build(), null, 1)); break; }
    case 'topic': { if (sub === 'score') { const t = JSON.parse(rest[0]); out(JSON.stringify(TS.score(t))); } else if (sub === 'scan') { const l = await TS.hn(); l.forEach((x) => out(x.points, x.title)); if (!l.length) out('(scan unavailable; carry on with node essay/tools/news.cjs)'); } else die('topic score <json> | scan'); break; }
    case 'podcast': { const id = needId(sub), v = P.load(id); U.writeText(path.join(U.projectDir(id), 'podcast', 'notes.md'), PC.notes(v)); if (rest[0]) out(JSON.stringify(PC.build(v, rest[0], rest[1] || null))); else out('notes written; pass a mix wav [cover] to build the MP3'); break; }
    case 'week': { out('Mon-Wed short | Thu teaser | Fri-Sat short | Sun long + podcast + source wall'); WK.PLAN.forEach(([d, t]) => out(d, t)); break; }
    default: out('traj <new|status|next|check|research|ledger|package|review|finalize|links|correct|site|topic|podcast|week>');
  }
}
main().catch((e) => die(e.message));
