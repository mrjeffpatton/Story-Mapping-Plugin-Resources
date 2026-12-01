/**
 * Story Mapping Plugin — usage notes → Google Sheet.
 *
 * Receives notes from https://mrjeffpatton.github.io/Story-Mapping-Plugin-Resources/usage/
 * and appends one row per note to the "Story Mapping Plugin — Usage Notes" sheet.
 *
 * Deploy: Deploy → New deployment → Web app · Execute as: Me · Who has access: Anyone.
 * Copy the web app URL (ends in /exec) into CONFIG.endpoint in usage/index.html.
 */
const SHEET_ID = '1vFoUAdi7vqxvqf32m_OzoWqyLywD6IvqUlTXdk7fjYQ';
const STEPS = ["Get some context", "Frame your idea", "Dig deeper on users", "Map the solution", "Expand the map",
  "Create your release strategy", "Development strategy & build", "Release and learn",
  "Map your users' journey today", "Envision your solution", "Identify metrics",
  "Test confidence & find your next best test"];
const MAX_TEXT = 4000;
// Columns added in plugin v0.10.0, after the original 34: fun, more about the fun, total minutes,
// then minutes per step and times satisficed per step. ensureHeaders() labels them if row 1 is blank there.
const FIRST_NEW_COLUMN = 35;
const NEW_HEADERS = ['Fun (1-5)', 'Fun: say more', 'Total minutes']
  .concat(STEPS.map(function (s) { return 'Minutes: ' + s; }))
  .concat(STEPS.map(function (s) { return 'Satisficed: ' + s; }));

function num(v) { return (v === undefined || v === null || v === '') ? '' : (Number(v) || 0); }

function ensureHeaders(sheet) {
  const range = sheet.getRange(1, FIRST_NEW_COLUMN, 1, NEW_HEADERS.length);
  const have = range.getValues()[0];
  if (have.every(function (v) { return v === ''; })) range.setValues([NEW_HEADERS]);
}

function clip(v, n) {
  if (v === undefined || v === null) return '';
  const s = (typeof v === 'string') ? v : JSON.stringify(v);
  // keep formulas from running: a leading = + - @ is shown as text
  const t = s.slice(0, n || 200);
  return /^[=+\-@]/.test(t) ? "'" + t : t;
}

function doPost(e) {
  try {
    const raw = (e && e.postData && e.postData.contents) || '';
    if (raw.length > 20000) return reply({ ok: false, error: 'too large' });
    const p = JSON.parse(raw);
    if (p.website) return reply({ ok: true });                 // honeypot: bots fill hidden fields
    const n = p.note || {};
    const steps = n.steps || {};
    const ms = n.map_size || {};
    const row = [
      new Date(),
      clip(p.sent_at, 20),
      clip(n.plugin, 20), clip(n.idea, 20), clip(n.started, 20), clip(n.last, 20),
      n.working_days != null ? Number(n.working_days) || 0 : '',
      n.ideas_in_folder != null ? Number(n.ideas_in_folder) || 0 : '',
      clip(n.now, 80),
    ].concat(STEPS.map(function (s) { return clip(steps[s], 10); })).concat([
      clip((n.skills_used || []).join(', '), 600),
      clip(n.board, 40),
      ms.activities != null ? Number(ms.activities) || 0 : '',
      ms.steps != null ? Number(ms.steps) || 0 : '',
      ms.details != null ? Number(ms.details) || 0 : '',
      n.releases != null ? Number(n.releases) || 0 : '',
      n.built_with_claude === undefined ? '' : (n.built_with_claude ? 'yes' : 'no'),
      n.discussions_waiting != null ? Number(n.discussions_waiting) || 0 : '',
      clip(p.working, MAX_TEXT),
      clip(p.in_the_way, MAX_TEXT),
      p.contact_ok ? 'yes' : 'no',
      p.contact_ok ? clip(p.email, 200) : '',
      clip(JSON.stringify(n), 6000),
    ]);
    const mins = n.step_minutes || {};
    const sat = n.satisficed || {};
    const fun = p.fun != null ? p.fun : n.fun;
    const total = STEPS.reduce(function (t, s) { return t + (Number(mins[s]) || 0); }, 0);
    row.push(fun ? Math.max(1, Math.min(5, Number(fun) || 0)) : '',
             clip(p.fun_more != null ? p.fun_more : n.fun_more, MAX_TEXT),
             Object.keys(mins).length ? total : '');
    STEPS.forEach(function (s) { row.push(num(mins[s])); });
    STEPS.forEach(function (s) { row.push(Object.keys(mins).length || Object.keys(sat).length ? (Number(sat[s]) || 0) : ''); });
    const lock = LockService.getScriptLock();
    lock.waitLock(10000);
    try {
      const sheet = SpreadsheetApp.openById(SHEET_ID).getSheets()[0];
      ensureHeaders(sheet);
      sheet.appendRow(row);
    } finally {
      lock.releaseLock();
    }
    return reply({ ok: true });
  } catch (err) {
    return reply({ ok: false, error: String(err) });
  }
}

function doGet() {
  return reply({ ok: true, about: 'Story Mapping Plugin usage notes. POST a note here.' });
}

function reply(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}
