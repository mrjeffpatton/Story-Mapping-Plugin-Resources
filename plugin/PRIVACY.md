# Privacy — what the story mapping plugin sends and fetches

Your story map file stays where you keep it. The plugin never sends its contents to Jeff: no titles, cards, users or notes. Two small things are made from it, and only if you say yes: a short map id when you're counted (3, below), and the usage note, if you press Send (4). What you say to Claude goes to Anthropic, as in any Claude conversation, and if you choose to share your map to Miro, FigJam or Mural, what you share goes there.

Besides that, the plugin talks to the web in five small ways. Here's each one, and how to turn it off.

## 1. Is there a newer version?

Once per session, `shared/scripts/check_update.py` asks GitHub for `latest.json` in Jeff's [Story-Mapping-Plugin-Resources](https://github.com/mrjeffpatton/Story-Mapping-Plugin-Resources) repo. Nothing about you is sent; GitHub sees the request like any web request. Only the version number is read from the answer.

**Turn it off:** block the request, or ignore the note. Nothing breaks without it.

## 2. Pictures in the conversation

When Claude explains something with Jeff's pictures, it loads small copies from the jsDelivr CDN (`cdn.jsdelivr.net`), pinned to a fixed version of Jeff's repo. jsDelivr sees the request like any web request. Nothing about you or your idea is sent.

## 3. Counting what gets used — only if you say yes

Claude asks once: **Yes, count me** or **No thanks**. Nothing is sent before you answer, and nothing at all if you say no.

If you say yes, `shared/scripts/log_event.py` sends a few tiny events to a Google Apps Script web app that adds a row to a Google Sheet only Jeff can see:

- **What's sent:** the event (a session started, which way in you picked, a tour stop, a skill started, a progress-map step changed, a board shared, your answer to the usage-note ask), the plugin version, a random session id, a short id for your map (made from its title and start date; it can't be read back, but it isn't random), and whether it's Claude Code or the Claude app.
- **What's never sent:** your name, email, company, titles, cards, users, notes, file names, or anything you typed. The sheet doesn't record IP addresses; Google, which runs it, receives the request like any web request.
- **Change your mind:** say "don't count me" any time. To never be counted anywhere, set `STORY_MAPPING_NO_COUNTING=1`. `python3 shared/scripts/log_event.py --dry-run skill_start frame-the-story` shows exactly what an event would contain and whether it would go, and sends nothing.

## 4. The usage note — only if you press Send

Once per idea, Claude may offer an anonymous usage note: which steps and skills you've used, and roughly how long. You see exactly what it says, on a page where you can untick anything, and nothing is sent until you press **Send it to Jeff**. An email goes with it only if you type one in.

## 5. Fonts on the web page

When the web page (the HTML evidence board) shows a design comic, your browser loads two comic fonts from Google Fonts (`fonts.googleapis.com`). Google sees the request like any web request. Nothing about you or your idea is sent. Without them, the comic falls back to your computer's own fonts.

## Questions

Ask Jeff: [jpattonassociates.com](https://jpattonassociates.com).
