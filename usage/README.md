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
