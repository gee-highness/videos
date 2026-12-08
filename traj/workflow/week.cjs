// Weekly rhythm: Mon-Wed shorts, Thu teaser, Fri-Sat shorts, Sun long (+podcast +source wall).
const path = require('path'), fs = require('fs');
const { ROOT, projectDir, writeText, ensureDir } = require('../core/util.cjs'), state = require('../core/state.cjs');
const PLAN = [['Mon', 'short'], ['Tue', 'short'], ['Wed', 'short'], ['Thu', 'teaser'], ['Fri', 'short'], ['Sat', 'short'], ['Sun', 'long']];
function nextId() { const d = path.join(ROOT, 'projects'); const n = fs.readdirSync(d).map((x) => /^es(\d+)$/.exec(x)).filter(Boolean).map((m) => +m[1]); return Math.max(0, ...n) + 1; }
const TPL = {
  long: (id) => `---\ntitle: \nformat: long\nlimit: 1200\nmusic: awe\ndescription: \n---\n# Cold open\n[music unease | the question]\n[shot 1 | wide push in]\nBRIAN | "…"\n\n# What happened\n[claim f1 fact]\n\n# Why it matters\n\n# What could happen next\n[claim s1 spec]\n[meter 3 | one sign pointing the other way]\n\n# What would change our mind\n\n# Close\n`,
  short: () => `---\ntitle: \nlimit: 90\nmusic: urgency\n---\n# Hook\n[music urgency | the stakes]\nBRIAN | "…"\n`,
  teaser: () => `---\ntitle: \nformat: teaser\nlimit: 45\nmusic: unease\n---\n# Hook\n[music unease | the question we answer Sunday]\nBRIAN | "…"\n`,
};
function create(type, id) { id = id || 'es' + String(nextId()).padStart(2, '0'); const d = projectDir(id); if (fs.existsSync(path.join(d, 'script.md'))) throw new Error(id + ' already has a script'); ensureDir(d); writeText(path.join(d, 'script.md'), (TPL[type] || TPL.short)(id)); state.advance(id, 'picked', true, type); return id; }
function start(topic) { return PLAN.map(([day, type]) => ({ day, type })); }
module.exports = { PLAN, create, start, nextId };
