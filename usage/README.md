# Usage notes for Jeff

`index.html` is the page people open from the story mapping plugin's opt-in usage note
(core principles §11d, `shared/scripts/usage_note.py`). It's served by GitHub Pages at
https://mrjeffpatton.github.io/Story-Mapping-Plugin-Resources/usage/

- The note arrives in the link's `#n=` fragment, so it never reaches any server until the person presses **Send it to Jeff**.
- People can untick any line, say what's working and what's in the way, and leave an email only if they want to be contacted.
- `apps-script.gs` receives the note and adds a row (matching columns by header name) to the Google Sheet "Story Mapping Plugin — Usage Notes" (in the *Story Mapping and AI* folder). It caps text lengths, ignores bots that fill a hidden field, and stops anything in a cell from running as a formula.

## Connecting the sheet (once)

1. Open the sheet, then **Extensions → Apps Script**.
2. Replace the starter code with `apps-script.gs` and save.
3. **Deploy → New deployment → Web app**. Execute as: **Me**. Who has access: **Anyone**. Authorize when asked.
4. Copy the web app URL (it ends in `/exec`) into `CONFIG.endpoint` near the bottom of `index.html`.

## Updating the script (v0.10.0: fun rating, time and satisficing per step)

The page now also sends a 1–5 fun rating with "Want to say more?", and the note carries minutes and times satisficed per step.
Until the script is updated, all of that still lands in the sheet's last column (the raw note). To give it proper columns:

1. Open the sheet, then **Extensions → Apps Script**, and replace the code with the new `apps-script.gs`. Save.
2. **Deploy → Manage deployments**, pick the existing web app, click the pencil, set **Version: New version**, and **Deploy**. The URL stays the same, so the page doesn't change.

The script puts each value in the column whose header matches, so you can move, insert, hide or delete columns freely. Just don't rename the headers. Any header it can't find (the new ones, the first time) is added as a new column at the right end.

## Usage counts (v0.15.0): the Events and Summary tabs

From v0.15.0 the plugin also sends tiny anonymous events (`plugin/shared/scripts/log_event.py`, core principles §11g) to the same web app, as GET requests with `t=event`. Each one becomes a row on a new **Events** tab: Received, Event, Detail, Session, Map id, Plugin version, Where. The script makes the tab the first time an event arrives, at the end, so the usage notes stay on the first tab. "Map id" is the same anonymous id as the notes' "Idea id", so the two can be matched.

**To turn it on (once):**

1. Open the sheet, then **Extensions → Apps Script**, and replace the code with the new `apps-script.gs`. Save.
2. **Deploy → Manage deployments**, pick the existing web app, click the pencil, set **Version: New version**, and **Deploy**. The URL stays the same, and `log_event.py` already uses it.
3. In the Apps Script editor, choose `installHourlySummary` from the function menu and press **Run**. Authorize when asked. It builds a **Summary** tab and refreshes it every hour. (Run `refreshSummary` any time for an update now.)

Until step 2 is done, events are accepted and thrown away: nothing breaks.

**The Summary tab** has: the path from starting the plugin to the usage note, sessions and maps by week (new and returning), opening choices, how far the tour gets, skills (times started, sessions, maps, median minutes), how far maps get on the progress map, plugin versions, Claude Code vs. the Claude app, boards shared, and answers to the usage-note ask.

**Minutes per skill** run from a `skill_start` to the next skill (or the session's last event). A gap over 30 minutes is a break and stops the clock. Medians, not averages, so one forgotten tab doesn't skew things. The last skill of a session that ends with nothing after it isn't timed.

## Did it work? (v0.17.0)

Two more events arrive from v0.17.0: `skill_end` (`<skill>:reached`, `good-enough` or `stopped`) and `skill_win` (`<skill>:found-hole`, `changed-mind`, `dropped-idea`, `made-smaller`, `tested`, `measured` or `real-use`). The Summary tab gets two new tables: **Did it work? By skill** and **What it changed**.

The sheet ignores both events until the new `apps-script.gs` is pasted in and deployed (steps above: **Manage deployments → Edit → New version**, not a new deployment). People's own dashboards work either way. The secure edition sends nothing, so it never shows up here.

## A dashboard in Looker Studio (once)

Looker Studio is free and reads both this sheet and Google Analytics, so downloads and plugin use sit on one page.

1. Go to https://lookerstudio.google.com and choose **Create → Report**.
2. **Add data → Google Sheets** → this sheet → the **Events** tab. Add another for the **Summary** tab if you like its tables.
3. **Add data → Google Analytics** → the landing page's property (G-7FJN0TMFKR). The download buttons already send a `plugin_download` event.
4. Suggested charts:
   - **Scorecards:** page views and `plugin_download` events (Analytics); Count Distinct of Session where Event = session_start; Count Distinct of Map id.
   - **Sessions per week:** time series, dimension Received (ISO week), metric Count Distinct of Session, filtered to Event = session_start.
   - **Skills:** bar chart, dimension Detail, metric Record Count, filtered to Event = skill_start.
   - **Opening choice** and **tour stops:** bar charts, filtered to those events.
   - **Version mix:** pie or bar, dimension Plugin version, filtered to session_start.
   - **Minutes per skill:** a table from the Summary tab's Skills block.
5. Share the report only with yourself (or whoever you choose). The sheet stays private.

If the Events tab ever grows past a few hundred thousand rows, move it to BigQuery: Looker Studio connects to that the same way.
