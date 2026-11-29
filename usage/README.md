# Usage notes for Jeff

`index.html` is the page people open from the story mapping plugin's opt-in usage note
(core principles §11d, `shared/scripts/usage_note.py`). It's served by GitHub Pages at
https://mrjeffpatton.github.io/Story-Mapping-Plugin-Resources/usage/

- The note arrives in the link's `#n=` fragment, so it never reaches any server until the person presses **Send it to Jeff**.
- People can untick any line, say what's working and what's in the way, and leave an email only if they want to be contacted.
- `apps-script.gs` receives the note and appends a row to the Google Sheet "Story Mapping Plugin — Usage Notes" (in the *Story Mapping and AI* folder). It caps text lengths, ignores bots that fill a hidden field, and stops anything in a cell from running as a formula.

## Connecting the sheet (once)

1. Open the sheet, then **Extensions → Apps Script**.
2. Replace the starter code with `apps-script.gs` and save.
3. **Deploy → New deployment → Web app**. Execute as: **Me**. Who has access: **Anyone**. Authorize when asked.
4. Copy the web app URL (it ends in `/exec`) into `CONFIG.endpoint` near the bottom of `index.html`.
