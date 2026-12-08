// Per-video state machine: where the week stands and what is blocked. projects/<id>/state.json
const path = require('path'), { readJSON, writeJSON, projectDir, today } = require('./util.cjs');
const STAGES = ['picked', 'researched', 'outlined', 'scripted', 'checked', 'voiced', 'scened', 'drafted', 'rendered', 'assembled', 'packaged', 'reviewed', 'finalized', 'scheduled', 'live', 'archived'];
const NEXT = {
  picked: 'Research: fill research.json (traj research init, traj research check).', researched: 'Outline the chapters in script.md.', outlined: 'Write the script, then traj check script.',
  scripted: 'Run traj check script until there are no FAIL lines.', checked: 'Make the voices (traj voice plan), then ingest them.', voiced: 'Build the scenes (design briefs first), then drafts.',
  scened: 'Render drafts and check timing and exposure.', drafted: 'Render finals (overnight).', rendered: 'Assemble the video and the podcast audio.', assembled: 'traj package, then traj review audio.',
  packaged: 'Listen with the review page (traj review audio) and save review.json.', reviewed: 'traj finalize (sources, ledger, source wall).', finalized: 'Upload by hand, then traj links <id> youtube=<url> ...', scheduled: 'Publish at the planned time.', live: 'After 7 days, ingest analytics.', archived: 'Done.',
};
const file = (id) => path.join(projectDir(id), 'state.json');
const load = (id) => readJSON(file(id), { id, stage: 'picked', history: [], blockers: [] });
function advance(id, stage, ok = true, note = '') {
  if (!STAGES.includes(stage)) throw new Error('unknown stage ' + stage + ' (' + STAGES.join(', ') + ')');
  const s = load(id); s.stage = ok ? stage : s.stage; s.history.push({ stage, ok, when: new Date().toISOString(), note });
  s.next = NEXT[s.stage]; writeJSON(file(id), s); return s;
}
const status = (id) => { const s = load(id); s.next = NEXT[s.stage]; return s; };
module.exports = { STAGES, NEXT, load, advance, status };
