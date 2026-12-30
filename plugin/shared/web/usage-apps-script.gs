/**
 * Story Mapping Plugin — usage notes and usage counts → Google Sheet.
 * Plugin version: 0.20.1 (update this line with every release)
 *
 * Usage counts (plugin v0.15.0): the plugin sends small anonymous events (shared/scripts/log_event.py) as
 * GET requests with t=event. Each one becomes a row on the "Events" tab. refreshSummary() rebuilds the
 * "Summary" tab from them; run installHourlySummary() once to keep it fresh. The usage notes stay on the
 * first tab, as before.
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

function doGet(e) {
  const q = (e && e.parameter) || {};
  if (q.t === 'event') return logEvent(q);
  return reply({ ok: true, about: 'Story Mapping Plugin usage notes. POST a note here.' });
}

// ---------- usage counts (plugin v0.15.0) ----------

const EVENTS_TAB = 'Events';
const SUMMARY_TAB = 'Summary';
const EVENT_NAMES = ['session_start', 'opening_choice', 'tour_stop', 'skill_start', 'step_progress',
  'whiteboard_shared', 'usage_note', 'counting_off',
  'pace', 'card_backs', 'card_back', 'board_view',   // 0.16.0
  'skill_end', 'skill_win'];                          // 0.17.0: did it work?
const EVENT_HEADERS = ['Received', 'Event', 'Detail', 'Session', 'Map id', 'Plugin version', 'Where'];
const GAP_MINUTES = 30;   // a longer gap is a break, not time in a skill

/** Short, plain words only: anything else is dropped. */
function plain(v, n) {
  return String(v || '').replace(/[^A-Za-z0-9 &:'._-]/g, '').trim().slice(0, n);
}

function tab(ss, name, headers) {
  let sh = ss.getSheetByName(name);
  if (!sh) {
    sh = ss.insertSheet(name, ss.getSheets().length);   // at the end, so the notes tab stays first
    if (headers) { sh.appendRow(headers); sh.setFrozenRows(1); }
  }
  return sh;
}

/** One name per step. The plugin sent short names for some ("expand", "users") before v0.20.1: they're put right here,
 *  for new events and for rows already on the Events tab. Same table as the plugin's shared/scripts/steps.py. */
const STEP_NAMES = {
  'Get some context': ['context', 'get context'],
  'Frame your idea': ['frame', 'framing', 'frame the story', 'frame the idea'],
  'Frame the problem': ['frame problem', 'problem'],
  'Frame the solution': ['frame solution', 'solution'],
  'Explore possible solutions': ['explore solutions', 'explore', 'solutions'],
  'Dig deeper on users': ['understand users', 'users', 'dig deeper'],
  'Map the solution': ['map solution', 'build the backbone', 'backbone', 'map'],
  'Expand the map': ['expand'],
  'Create your release strategy': ['slice release strategy', 'slice a release strategy', 'release strategy', 'slice', 'releases'],
  'Development strategy & build': ['plan development strategy', 'development strategy', 'development', 'dev', 'build', 'send to delivery', 'delivery'],
  'Release and learn': ['learn'],
  "Map your users' journey today": ['map todays journey', 'todays journey', 'journey'],
  'Envision your solution': ['envision the experience', 'envision'],
  'Identify metrics': ['metrics'],
  'Test confidence & find your next best test': ['test confidence', 'test risky assumptions', 'confidence', 'risks']
};
function plainWords(s) {
  return String(s || '').toLowerCase().replace(/['\u2019]/g, '').replace(/[^a-z0-9]+/g, ' ').trim();
}
const STEP_LOOKUP = (function () {
  const o = {};
  Object.keys(STEP_NAMES).forEach(function (step) {
    [step].concat(STEP_NAMES[step]).forEach(function (n) { o[plainWords(n)] = step; });
  });
  return o;
})();
/** "expand:done" → "Expand the map:done". Anything it doesn't know is left alone. */
function stepDetail(d) {
  const at = String(d).indexOf(':');
  const words = plainWords(at < 0 ? d : String(d).slice(0, at)).split(' ');
  const rest = [];
  while (words.length && !STEP_LOOKUP[words.join(' ')]) rest.unshift(words.pop());
  if (!words.length) return d;
  const status = plainWords(rest.join(' ') + ' ' + (at < 0 ? '' : String(d).slice(at + 1)));
  return STEP_LOOKUP[words.join(' ')] + ':' + (/\b(done|reached)\b/.test(status) ? 'done'
    : /\b(satisficed|good enough)\b/.test(status) ? 'satisficed' : 'started');
}

function logEvent(q) {
  const ev = plain(q.e, 30);
  if (EVENT_NAMES.indexOf(ev) < 0) return reply({ ok: false, error: 'unknown event' });
  // card_backs carries counts only, like "cards=87;with_back=74;why=2/0": a little longer, with = ; / allowed
  let d = ev === 'card_backs' ? String(q.d || '').replace(/[^A-Za-z0-9=;\/:._-]/g, '').slice(0, 300) : clip(plain(q.d, 60), 60);
  if (ev === 'step_progress') d = stepDetail(d);
  const row = [new Date(), ev, d, plain(q.s, 20), plain(q.m, 20), plain(q.v, 20), plain(q.h, 20)];
  const lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    tab(SpreadsheetApp.openById(SHEET_ID), EVENTS_TAB, EVENT_HEADERS).appendRow(row);
  } finally {
    lock.releaseLock();
  }
  return reply({ ok: true });
}

/** Rebuilds the Summary tab from the Events tab. Run it by hand, or once on a timer: installHourlySummary(). */
function refreshSummary() {
  const ss = SpreadsheetApp.openById(SHEET_ID);
  const ev = tab(ss, EVENTS_TAB, EVENT_HEADERS);
  const data = ev.getLastRow() > 1 ? ev.getRange(2, 1, ev.getLastRow() - 1, 7).getValues() : [];
  const rows = data.map(function (r) {
    return { t: new Date(r[0]), e: String(r[1]), d: String(r[2]), s: String(r[3]), m: String(r[4]), v: String(r[5]), h: String(r[6]) };
  }).map(function (r) { if (r.e === 'step_progress') r.d = stepDetail(r.d); return r; })
    .filter(function (r) { return !isNaN(r.t) && r.s && r.h !== 'test'; }).sort(function (a, b) { return a.t - b.t; });

  const uniq = function (list) { return Object.keys(list.reduce(function (o, x) { if (x) o[x] = 1; return o; }, {})); };
  const count = function (pred, key) { return uniq(rows.filter(pred).map(function (r) { return r[key]; })).length; };
  const median = function (xs) {
    if (!xs.length) return '';
    const a = xs.slice().sort(function (x, y) { return x - y; }), mid = Math.floor(a.length / 2);
    return Math.round(a.length % 2 ? a[mid] : (a[mid - 1] + a[mid]) / 2);
  };
  const weekOf = function (d) {
    const x = new Date(d.getFullYear(), d.getMonth(), d.getDate());
    x.setDate(x.getDate() - ((x.getDay() + 6) % 7));          // Monday
    return Utilities.formatDate(x, ss.getSpreadsheetTimeZone(), 'yyyy-MM-dd');
  };
  const out = [];
  const block = function (title, headers, body) {
    out.push([title]); out.push(headers);
    (body.length ? body : [headers.map(function () { return ''; })]).forEach(function (b) { out.push(b); });
    out.push([]);
  };
  const isE = function (name) { return function (r) { return r.e === name; }; };

  // the funnel: from starting the plugin to the usage note
  const started = count(isE('session_start'), 's');
  block('From start to usage note (sessions, or maps where noted)', ['Stage', 'Count'], [
    ['Sessions started', started],
    ['Sessions that started a skill', count(isE('skill_start'), 's')],
    ['Maps (ideas) worked on', count(function (r) { return r.m; }, 'm')],
    ['Maps that started Map the solution', count(function (r) { return r.e === 'step_progress' && r.d.indexOf('Map the solution:') === 0; }, 'm')],
    ['Maps that started a release strategy', count(function (r) { return r.e === 'step_progress' && r.d.indexOf('Create your release strategy:') === 0; }, 'm')],
    ['Usage notes opened', rows.filter(function (r) { return r.e === 'usage_note' && r.d === 'opened'; }).length],
    ['Opted out of counting', count(isE('counting_off'), 's')]
  ]);

  // by week
  const weeks = {};
  const firstSeen = {};
  rows.forEach(function (r) {
    const w = weekOf(r.t);
    weeks[w] = weeks[w] || { sessions: {}, newS: {}, back: {}, maps: {}, newMaps: 0 };
    if (r.e === 'session_start') { weeks[w].sessions[r.s] = 1; (r.d === 'returning' ? weeks[w].back : weeks[w].newS)[r.s] = 1; }
    if (r.m) { weeks[w].maps[r.m] = 1; if (!firstSeen[r.m]) { firstSeen[r.m] = w; weeks[w].newMaps++; } }
  });
  block('By week (week starting Monday)', ['Week', 'Sessions', 'New (no map yet)', 'Returning (with a map)', 'Maps worked on', 'New maps'],
    Object.keys(weeks).sort().reverse().map(function (w) {
      const k = weeks[w];
      return [w, Object.keys(k.sessions).length, Object.keys(k.newS).length, Object.keys(k.back).length, Object.keys(k.maps).length, k.newMaps];
    }));

  // which way in
  const tally = function (name) {
    const t = {};
    rows.filter(isE(name)).forEach(function (r) { t[r.d || '(none)'] = t[r.d || '(none)'] || {}; t[r.d || '(none)'][r.s] = 1; });
    return Object.keys(t).map(function (k) { return [k, Object.keys(t[k]).length]; }).sort(function (a, b) { return b[1] - a[1]; });
  };
  block('Opening choice', ['Choice', 'Sessions'], tally('opening_choice'));

  // tour: how many sessions reached each stop
  const furthest = {};
  rows.filter(isE('tour_stop')).forEach(function (r) { furthest[r.s] = Math.max(furthest[r.s] || 0, Number(r.d) || 0); });
  const tourRows = [];
  for (let n = 1; n <= 8; n++) tourRows.push([n, Object.keys(furthest).filter(function (s) { return furthest[s] >= n; }).length]);
  block('Tour: sessions that reached each stop', ['Stop', 'Sessions'], tourRows);

  // skills: how often, and median minutes (skill_start to the next event in the same session; gaps over 30 minutes don't count)
  const bySession = {};
  rows.forEach(function (r) { (bySession[r.s] = bySession[r.s] || []).push(r); });
  const skill = {};
  Object.keys(bySession).forEach(function (s) {
    const list = bySession[s];
    list.forEach(function (r, i) {
      if (r.e !== 'skill_start') return;
      const k = skill[r.d] = skill[r.d] || { starts: 0, sessions: {}, maps: {}, mins: [] };
      k.starts++; k.sessions[s] = 1; if (r.m) k.maps[r.m] = 1;
      // time runs until the next skill starts or the session's last event, skipping breaks
      let mins = 0, j = i;
      while (j + 1 < list.length && list[j + 1].e !== 'skill_start' && list[j + 1].e !== 'session_start') {
        const gap = (list[j + 1].t - list[j].t) / 60000;
        if (gap > GAP_MINUTES) break;
        mins += gap; j++;
      }
      if (j + 1 < list.length && list[j + 1].e === 'skill_start') {
        const gap = (list[j + 1].t - list[j].t) / 60000;
        if (gap <= GAP_MINUTES) mins += gap;
      }
      if (mins > 0) k.mins.push(mins);
    });
  });
  block('Skills', ['Skill', 'Times started', 'Sessions', 'Maps', 'Median minutes', 'Timed starts'],
    Object.keys(skill).map(function (k) {
      const x = skill[k];
      return [k, x.starts, Object.keys(x.sessions).length, Object.keys(x.maps).length, median(x.mins), x.mins.length];
    }).sort(function (a, b) { return b[1] - a[1]; }));

  // 0.17.0: did it work? How skills ended, and what they changed
  const outcome = {};
  rows.forEach(function (r) {
    if (r.e !== 'skill_end' && r.e !== 'skill_win') return;
    const p = r.d.split(':'), k = outcome[p[0]] = outcome[p[0]] || { reached: 0, good: 0, stopped: 0, wins: 0 };
    if (r.e === 'skill_win') k.wins++;
    else if (p[1] === 'reached') k.reached++;
    else if (p[1] === 'good-enough') k.good++;
    else k.stopped++;
  });
  block('Did it work? By skill', ['Skill', 'Reached its goal', 'Good enough for now', 'Stopped early', 'Times it changed something'],
    Object.keys(outcome).map(function (k) { const x = outcome[k]; return [k, x.reached, x.good, x.stopped, x.wins]; })
      .sort(function (a, b) { return b[4] - a[4] || b[1] - a[1]; }));
  const wins = {};
  rows.filter(isE('skill_win')).forEach(function (r) { const w = r.d.split(':')[1] || ''; wins[w] = wins[w] || { n: 0, maps: {} }; wins[w].n++; wins[w].maps[r.m || r.s] = 1; });
  block('What it changed', ['Win', 'Times', 'Maps'],
    Object.keys(wins).map(function (w) { return [w, wins[w].n, Object.keys(wins[w].maps).length]; }).sort(function (a, b) { return b[1] - a[1]; }));

  // how far maps get: the latest status of each step, per map
  const latest = {};
  rows.filter(isE('step_progress')).forEach(function (r) {
    const parts = r.d.split(':'), step = parts[0], status = parts[1] || '';
    if (r.m) (latest[step] = latest[step] || {})[r.m] = status;
  });
  block('Progress: maps by step', ['Step', 'Maps started or satisficed', 'Maps mostly done'],
    Object.keys(latest).map(function (step) {
      const m = latest[step], ids = Object.keys(m);
      return [step, ids.filter(function (i) { return m[i] !== 'done'; }).length, ids.filter(function (i) { return m[i] === 'done'; }).length];
    }).sort(function (a, b) { return (b[1] + b[2]) - (a[1] + a[2]); }));

  block('Plugin version (sessions)', ['Version', 'Sessions'],
    (function () {
      const t = {};
      rows.filter(isE('session_start')).forEach(function (r) { (t[r.v] = t[r.v] || {})[r.s] = 1; });
      return Object.keys(t).sort().reverse().map(function (v) { return [v, Object.keys(t[v]).length]; });
    })());
  block('Where (sessions)', ['Where', 'Sessions'],
    (function () {
      const t = {};
      rows.filter(isE('session_start')).forEach(function (r) { (t[r.h] = t[r.h] || {})[r.s] = 1; });
      return Object.keys(t).map(function (h) { return [h, Object.keys(t[h]).length]; });
    })());
  block('Boards shared', ['Where to', 'Sessions'], tally('whiteboard_shared'));
  block('Usage note ask', ['Answer', 'Sessions'], tally('usage_note'));
  // 0.16.0: pace, views, and the back of the card
  block('Pace', ['Pace', 'Sessions'], tally('pace'));
  block('Board views and slices', ['What', 'Sessions'], tally('board_view'));
  block('Card backs: flips, reads and edits', ['What', 'Sessions'], tally('card_back'));
  block('Card backs: sections in use (latest snapshot per map)', ['Section', 'Cards (person)', 'Cards (Claude)', 'Maps using it', 'Read (sessions)'],
    (function () {
      const latest = {};
      rows.filter(isE('card_backs')).forEach(function (r) { latest[r.m || r.s] = r.d; });
      const sec = {}, reads = {};
      let cards = 0, withBack = 0;
      Object.keys(latest).forEach(function (m) {
        String(latest[m]).split(';').forEach(function (kv) {
          const p = kv.split('='); if (p.length < 2) return;
          if (p[0] === 'cards') { cards += Number(p[1]) || 0; return; }
          if (p[0] === 'with_back') { withBack += Number(p[1]) || 0; return; }
          const n = p[1].split('/');
          const x = sec[p[0]] = sec[p[0]] || { person: 0, claude: 0, maps: 0 };
          x.person += Number(n[0]) || 0; x.claude += Number(n[1]) || 0;
          if ((Number(n[0]) || 0) + (Number(n[1]) || 0) > 0) x.maps += 1;
        });
      });
      rows.filter(isE('card_back')).forEach(function (r) {
        if (r.d.indexOf('read:') === 0) (reads[r.d.slice(5)] = reads[r.d.slice(5)] || {})[r.s] = 1;
      });
      const out2 = Object.keys(sec).map(function (k) { return [k, sec[k].person, sec[k].claude, sec[k].maps, Object.keys(reads[k] || {}).length]; });
      out2.unshift(['(all cards)', cards, '', '', 'with a back: ' + withBack]);
      return out2;
    })());

  const sh = tab(ss, SUMMARY_TAB, null);
  sh.clear();
  const width = 6;
  const grid = [['Story mapping plugin: usage summary', 'Updated', new Date(), '', '', '']].concat(
    [new Array(width).fill('')],
    out.map(function (r) { const x = r.slice(0, width); while (x.length < width) x.push(''); return x; }));
  sh.getRange(1, 1, grid.length, width).setValues(grid);
  sh.getRange(1, 1).setFontWeight('bold').setFontSize(13);
  grid.forEach(function (r, i) {
    if (i > 1 && r[0] !== '' && r.slice(1).every(function (c) { return c === ''; }) && grid[i + 1] && grid[i + 1][0] !== '')
      sh.getRange(i + 1, 1).setFontWeight('bold');
  });
  return 'Summary updated: ' + rows.length + ' events';
}

/** Run once: rebuilds the Summary tab every hour. */
function installHourlySummary() {
  ScriptApp.getProjectTriggers().forEach(function (t) {
    if (t.getHandlerFunction() === 'refreshSummary') ScriptApp.deleteTrigger(t);
  });
  ScriptApp.newTrigger('refreshSummary').timeBased().everyHours(1).create();
  return refreshSummary();
}

function reply(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}
