/**
 * Story Mapping Plugin — usage notes → Google Sheet.
 * Plugin version: 0.13.1 (update this line with every release)
 *
 * Receives notes from https://mrjeffpatton.github.io/Story-Mapping-Plugin-Resources/usage/
 * and adds one row per note to the "Story Mapping Plugin — Usage Notes" sheet.
 *
 * Values go to columns by HEADER NAME (row 1), not by position. You can move, insert, hide or
 * delete columns freely; just don't rename the headers listed in FIELDS below. If a header is
 * missing, the script adds it as a new column at the right end.
 *
 * Deploy: Deploy → New deployment → Web app · Execute as: Me · Who has access: Anyone.
 * Copy the web app URL (ends in /exec) into CONFIG.endpoint in usage/index.html.
 * After changing this code: Deploy → Manage deployments → edit → Version: New version → Deploy.
 */
const SHEET_ID = '1vFoUAdi7vqxvqf32m_OzoWqyLywD6IvqUlTXdk7fjYQ';
const STEPS = ["Get some context", "Frame your idea", "Dig deeper on users", "Map the solution", "Expand the map",
  "Create your release strategy", "Development strategy & build", "Release and learn",
  "Map your users' journey today", "Envision your solution", "Identify metrics",
  "Test confidence & find your next best test",
  // added in plugin v0.13.0: framing split into problem and solution, and exploring possible solutions.
  // "Frame your idea" stays for notes from older versions.
  "Frame the problem", "Frame the solution", "Explore possible solutions"];
const MAX_TEXT = 4000;

function clip(v, n) {
  if (v === undefined || v === null) return '';
  const s = (typeof v === 'string') ? v : JSON.stringify(v);
  // keep formulas from running: a leading = + - @ is shown as text
  const t = s.slice(0, n || 200);
  return /^[=+\-@]/.test(t) ? "'" + t : t;
}
function num(v) { return (v === undefined || v === null || v === '') ? '' : (Number(v) || 0); }

/** Every column the script fills: [header, function(p, n) → value]. p is the whole payload, n the usage note. */
function fields() {
  const F = [
    ['Received', function () { return new Date(); }],
    ['Sent', function (p) { return clip(p.sent_at, 20); }],
    ['Plugin version', function (p, n) { return clip(n.plugin, 20); }],
    ['Idea id', function (p, n) { return clip(n.idea, 20); }],
    ['Started', function (p, n) { return clip(n.started, 20); }],
    ['Last worked on', function (p, n) { return clip(n.last, 20); }],
    ['Working days', function (p, n) { return num(n.working_days); }],
    ['Story maps in folder', function (p, n) { return num(n.ideas_in_folder); }],
    ['Where they are', function (p, n) { return clip(n.now, 80); }],
  ];
  STEPS.forEach(function (s) { F.push([s, function (p, n) { return clip((n.steps || {})[s], 10); }]); });
  F.push(
    ['Skills used', function (p, n) { return clip((n.skills_used || []).join(', '), 600); }],
    ['Board', function (p, n) { return clip(n.board, 40); }],
    ['Activities', function (p, n) { return num((n.map_size || {}).activities); }],
    ['Steps', function (p, n) { return num((n.map_size || {}).steps); }],
    ['Details', function (p, n) { return num((n.map_size || {}).details); }],
    ['Releases', function (p, n) { return num(n.releases); }],
    ['Built with Claude', function (p, n) { return n.built_with_claude === undefined ? '' : (n.built_with_claude ? 'yes' : 'no'); }],
    ['Discussions waiting', function (p, n) { return num(n.discussions_waiting); }],
    ["What's working", function (p) { return clip(p.working, MAX_TEXT); }],
    ["What's in the way", function (p) { return clip(p.in_the_way, MAX_TEXT); }],
    ['OK to contact', function (p) { return p.contact_ok ? 'yes' : 'no'; }],
    ['Email', function (p) { return p.contact_ok ? clip(p.email, 200) : ''; }],
    ['Raw note', function (p, n) { return clip(JSON.stringify(n), 6000); }],
    // added in plugin v0.10.0
    ['Fun (1-5)', function (p, n) {
      const f = Number(p.fun != null ? p.fun : n.fun);
      return f ? Math.max(1, Math.min(5, f)) : '';
    }],
    ['Fun: say more', function (p, n) { return clip(p.fun_more != null ? p.fun_more : n.fun_more, MAX_TEXT); }],
    ['Total minutes', function (p, n) {
      const m = n.step_minutes || {};
      return Object.keys(m).length ? STEPS.reduce(function (t, s) { return t + (Number(m[s]) || 0); }, 0) : '';
    }]
  );
  STEPS.forEach(function (s) { F.push(['Minutes: ' + s, function (p, n) { return num((n.step_minutes || {})[s]); }]); });
  STEPS.forEach(function (s) {
    F.push(['Satisficed: ' + s, function (p, n) {
      const has = Object.keys(n.step_minutes || {}).length || Object.keys(n.satisficed || {}).length;
      return has ? (Number((n.satisficed || {})[s]) || 0) : '';
    }]);
  });
  // added in plugin v0.12.0: the tour
  F.push(
    ['Tour last stop', function (p, n) { return n.tour ? num(n.tour.last_stop) : ''; }],
    ['Tour rating', function (p, n) { return n.tour ? num(n.tour.rating) : ''; }],
    ['Tour tried', function (p, n) { return n.tour ? clip((n.tour.tried || []).join(', '), 40) : ''; }],
    ['Tour next', function (p, n) { return n.tour ? clip(n.tour.next, 40) : ''; }]
  );
  return F;
}

const norm = function (h) { return String(h).trim().toLowerCase(); };

function doPost(e) {
  try {
    const raw = (e && e.postData && e.postData.contents) || '';
    if (raw.length > 20000) return reply({ ok: false, error: 'too large' });
    const p = JSON.parse(raw);
    if (p.website) return reply({ ok: true });                 // honeypot: bots fill hidden fields
    const n = p.note || {};
    const F = fields();
    const lock = LockService.getScriptLock();
    lock.waitLock(10000);
    try {
      const sheet = SpreadsheetApp.openById(SHEET_ID).getSheets()[0];
      let width = Math.max(1, sheet.getLastColumn());
      const headers = sheet.getRange(1, 1, 1, width).getValues()[0];
      const where = {};
      headers.forEach(function (h, i) { if (h !== '' && !(norm(h) in where)) where[norm(h)] = i; });
      // any header that's missing becomes a new column at the right end
      F.forEach(function (f) {
        if (!(norm(f[0]) in where)) {
          const col = (sheet.getLastColumn() || 0) + 1;
          sheet.getRange(1, col).setValue(f[0]);
          where[norm(f[0])] = col - 1;
        }
      });
      width = sheet.getLastColumn();
      const row = new Array(width).fill('');
      F.forEach(function (f) { row[where[norm(f[0])]] = f[1](p, n); });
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
