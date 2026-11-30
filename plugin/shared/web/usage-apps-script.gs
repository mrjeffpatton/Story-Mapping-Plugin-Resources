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
    const lock = LockService.getScriptLock();
    lock.waitLock(10000);
    try {
      SpreadsheetApp.openById(SHEET_ID).getSheets()[0].appendRow(row);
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
