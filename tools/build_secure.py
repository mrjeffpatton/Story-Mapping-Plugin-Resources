#!/usr/bin/env python3
"""Build the secure edition of the plugin from plugin/, check it, and zip it.

    python3 tools/build_secure.py            # writes download/story-mapping-claude-plugin-secure.zip
    python3 tools/build_secure.py --keep DIR # also leaves the unzipped build in DIR

There is only one plugin to maintain: plugin/. Never edit the secure edition by hand. Every change below names
the exact text it replaces and stops the build if that text has moved, so a later edit to plugin/ can't quietly
bring something back. Then check() scans the result and fails if anything in it could reach the network.
Standard library only.
"""
import argparse
import ast
import hashlib
import json
import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC, PARTS = ROOT / "plugin", ROOT / "tools" / "secure"
OUT = ROOT / "download" / "story-mapping-claude-plugin-secure.zip"
POLICY = ("default-src 'none'; img-src data:; style-src 'unsafe-inline'; script-src 'unsafe-inline'; "
          "form-action 'none'; base-uri 'none'")

# Not in the secure edition: anything that talks to the internet, and release tools nobody needs at run time.
DROP = ["shared/scripts/check_update.py", "shared/scripts/log_event.py", "shared/scripts/usage_note.py",
        "shared/scripts/make_examples.py", "shared/scripts/make_inline_images.py", "shared/scripts/make_placeholders.py",
        "shared/web"]


class Doc:
    """One file being edited. Every edit must match exactly once, or the build stops."""

    def __init__(self, root, rel):
        self.path, self.rel = root / rel, rel
        self.t = self.path.read_text(encoding="utf-8")

    def __enter__(self):
        return self

    def __exit__(self, exc, *_):
        if not exc:
            self.path.write_text(self.t, encoding="utf-8")

    def sub(self, old, new, count=1):
        n = self.t.count(old)
        if n != count:
            sys.exit(f"BUILD STOPPED: {self.rel}: expected {count} of this text, found {n}:\n  {old[:160]}")
        self.t = self.t.replace(old, new)

    def line(self, starts, new):
        """Replace the one line that starts with `starts` (None removes it)."""
        lines = self.t.split("\n")
        hits = [i for i, l in enumerate(lines) if l.startswith(starts)]
        if len(hits) != 1:
            sys.exit(f"BUILD STOPPED: {self.rel}: expected 1 line starting with this, found {len(hits)}:\n  {starts}")
        lines[hits[0]:hits[0] + 1] = [] if new is None else [new]
        self.t = "\n".join(lines)

    def between(self, start, end, new):
        """Replace from `start` up to (not including) `end`. end=None means the end of the file."""
        if self.t.count(start) != 1:
            sys.exit(f"BUILD STOPPED: {self.rel}: expected 1 of this start, found {self.t.count(start)}:\n  {start}")
        a = self.t.index(start)
        b = len(self.t) if end is None else self.t.find(end, a + len(start))
        if b < 0:
            sys.exit(f"BUILD STOPPED: {self.rel}: can't find the end marker:\n  {end}")
        self.t = self.t[:a] + new + self.t[b:]


def strip_standard(b):
    """Cut the parts marked as standard only: sharing usage with Jeff."""
    md, py = 0, 0
    for f in sorted(p for p in b.rglob("*") if p.suffix in {".md", ".py"}):
        t = f.read_text(encoding="utf-8")
        t2, n = re.subn(r"<!-- standard only -->.*?<!-- /standard only -->\n?", "", t, flags=re.S)
        t2, k = re.subn(r"^[ \t]*# <standard only>\n.*?^[ \t]*# </standard only>\n", "", t2, flags=re.S | re.M)
        md, py = md + n, py + k
        if n + k:
            f.write_text(t2, encoding="utf-8")
    if (md, py) != (1, 3):
        sys.exit(f"BUILD STOPPED: expected 1 standard-only part in the rules and 3 in tracker.py, found {md} and {py}")


def core(b):
    with Doc(b, "shared/core-principles.md") as d:
        d.sub("## 0. The standard start", (PARTS / "RULES.md").read_text(encoding="utf-8") + "## 0. The standard start")
        d.line("1. **Check for a newer version, first", "1. **Follow the secure edition rules above.** They apply in every step of every skill. There's no update check. Then **start tracking** (§11g): record `session_start` once per session. Quietly, no questions.")
        d.sub("word for word and before anything else except an update note (§11f), with its four buttons", "word for word and before anything else, with its four buttons")
        d.sub("Keep making suggestions — and do a little research.**", "Keep making suggestions — and offer a little research.**")
        d.sub("making inferences, and doing a little research is one of", "making inferences, and checking what's known is one of")
        d.sub("When framing, look quickly (a search or two) at whether", "When framing, ask before you search (secure edition rule 4). With a yes, look quickly, in general terms, at whether")
        d.sub("and still do a little research (§1), unless they tell you not to.", "and still offer a little research (§1; ask first).")
        d.between("- **Pictures in the conversation —", "- **No big runs of text.**",
                  "- **Pictures in the conversation — one page, never separate file cards.** File cards land wherever the app puts them, often grouped or out of order. "
                  "Put the explanation's text and its pictures together in **one** page: write the explanation as simple HTML with `{{picture:<name>}}` right under the paragraph each picture illustrates, then run "
                  "`python3 scripts/picture_page.py <file> -o <page>` and show the page. The script builds Jeff's pictures into it from the plugin's own `images/inline/` folder (`<name>` for `images/<name>.*`; `--list` shows them all). "
                  "Never load a picture from a web address, and never paste picture data yourself. If the script can't run, send the plugin's picture files one at a time, each right after its paragraph. If pictures can't be shown at all, describe each one in a sentence; the ideas still teach fine in words.\n")
        d.sub("In this order, as one inline visual (§4b):", "In this order, as one page (§4b):")
        d.sub("(loading `evidence-board.webp` from the resources repo, left-aligned) **at half its usual size**: `width:200px` instead of the full inline width.",
              "**at half its usual size**: `{{picture:evidence-board half}}`.")
        d.line("- **Miro, FigJam, or Mural** — or another visual tool", "- **A whiteboard your organization has connected** — offer this button only when Miro, FigJam, Mural or another visual tool is already connected in this session, and name it (*share-to-whiteboard*)")
        d.sub("show them in one inline visual (§4b), in this order:", "show them in one page (§4b), in this order:")
        d.sub("For clickable prototypes, *prototype-a-release*, or Lovable if they connect it.", "For clickable prototypes, *prototype-a-release*.")
        d.line("- **Saved by the page (primary).**", None)
        d.sub('- **"Send changes to Claude" (fallback).** The page always has this button. It copies the changes, and they paste them into the chat.',
              '- **"Send changes to Claude".** The page always has this button. It copies the changes, and they paste them into the chat. The page itself keeps them only in that browser, and sends nothing. Remind them about the button the first time you show the board.')
        d.between("**Counts from the page, too.**", "**Either way:**", "")
        d.sub("**Either way:** say briefly", "**When they paste changes:** say briefly")
        d.sub("Write the changes to the map file, mark the saved rows `applied: true` (or delete them), and redraw the board.", "Write the changes to the map file and redraw the board.")
        d.line("- **Help Jeff make this better.** The usage-note ask", None)
        d.sub("screenshot each section with a headless browser, crop to content, and lay the pages out in HTML before printing to PDF.",
              "screenshot each section with a headless browser, crop to content, and lay the pages out in HTML before printing to PDF. If there's no headless browser in the session, don't install one: lay the pages out in one HTML file and ask them to print it to PDF from their own browser.")
        d.between("## 11d. A usage note for Jeff", "## 11e. The activity log", "")
        d.between("`tracker.py` and `usage_note.py` add up active minutes", "## 11f. Is there a newer version?",
                  "`tracker.py` adds up active minutes from these lines for their usage dashboard (§11g). The log stays in the map file and goes nowhere else. A gap of more than **30 minutes** counts as a break. Nothing about the idea goes in the log.\n\n")
        d.between("## 11f. Is there a newer version?", "## 11g. Keep track", "")
        d.sub("**Never record anything else.**", """**Say so, once.** In the first session (no map file, or one with no `**Tracking note shown:**` line), say this right after the opening line (§5), before its buttons, as its own short paragraph:

> *Jeff practices what he preaches, so this plugin keeps track of how you use it and whether it helps. In this edition that record is yours alone: it stays in a file beside your story maps, and nobody else gets a copy, including Jeff. Say "show my usage" to see it, or "stop tracking" to turn it off.*

It's a statement, not a question: carry straight on to the buttons. Once there's a map file, record `- **Tracking note shown:** <version>` under **## Experience** and don't say it again for that map.

**Never record anything else.**""")


def skills(b):
    guard = ("> **Secure edition.** Nothing leaves the organization on the plugin's own account: no web search without a yes, no publishing, no new connectors, "
             "and nothing loaded from a web address. The full rules are at the top of `../../shared/core-principles.md`, and they win.\n\n")
    for f in sorted((b / "skills").glob("*/SKILL.md")):
        with Doc(b, f.relative_to(b)) as d:
            m = re.search(r"^## ", d.t, re.M)
            d.t = d.t[:m.start()] + guard + d.t[m.start():]
    with Doc(b, "skills/story-mapping-guide/SKILL.md") as d:
        d.sub("at half size (inline and left-aligned, from `https://cdn.jsdelivr.net/gh/mrjeffpatton/Story-Mapping-Plugin-Resources@main/inline-images/evidence-board.webp`)", "at half size (`{{picture:evidence-board half}}`, core principles §4b)")
        d.sub("a web page (recommended), Miro/FigJam/Mural, or \"show me examples first\"", "a web page (recommended), a whiteboard that's already connected (only if there is one), or \"show me examples first\"")
        d.sub("show the whole explanation as **one inline visual** with each picture right under the short paragraph it illustrates, left-aligned, loading the inline-ready copies from the Story-Mapping-Plugin-Resources repo by web address (core principles §4b). On a Design canvas, place each picture beside those words.",
              "show the whole explanation as **one page**, made with `picture_page.py`, with each picture right under the short paragraph it illustrates (core principles §4b).")
    with Doc(b, "skills/story-mapping-guide/references/tour.md") as d:
        d.sub("Publish it as an artifact where the session can (it's a page they'll look around), otherwise send or open the HTML file.", "Open or send the HTML file (it's a page they'll look around); never publish it.")
        d.sub("and update the published page, or open the new file, so it opens", "and open or send the new file, so it opens")
        d.sub("\"I'll pass that along to Jeff. He'll pretend not to be pleased.\"", "\"Jeff would pretend not to be pleased.\"")
        d.between(" Then, set apart, the feedback ask", " No saved place and no PDF summary", "")
        d.between("## The usage note", None, "## Logging the tour\n\nLog the tour in **## Activity Log** only if a map file exists.\n")
        d.t = d.t.rstrip() + "\n"
    with Doc(b, "skills/envision-the-experience/SKILL.md") as d:
        d.between("**Mention Lovable once,**", "## Gather what you need", "")
        d.line("- **Make it on a Design canvas**", "- **Make it a local file:** `<name>.comic.html` next to the map file. Don't use a Design canvas.")
        d.line("- **On Miro, FigJam or Mural,** put a link card", "- **On a connected whiteboard,** don't put a link to the comic: it's a local file. Say which file to open.")
        d.line("- Make them as artboards on a Design canvas", "- Make them as `<name>.screens.html` next to the map file. For something clickable, use **prototype-a-release**.")
        d.sub("no external assets except the house lettering fonts.", "no external assets at all, fonts included (secure edition rule 3).")
        d.sub("- **prototype-a-release** (or Lovable):", "- **prototype-a-release**:")
    with Doc(b, "skills/prototype-a-release/SKILL.md") as d:
        d.sub("If the Design type is available (see `../../shared/visuals.md`), build it there as an interactive prototype on their Design canvas, so they can adjust it. Otherwise, one self-contained HTML file", "Make one self-contained HTML file")
        d.sub("Inline CSS/JS, no external assets, works offline.", "Inline CSS/JS, no external assets, works offline. Include the security policy line from secure edition rule 3.")
        d.sub("Fake data from the persona and narrative", "Fake data, never real customer or employee data, from the persona and narrative")
    with Doc(b, "skills/release-and-learn/SKILL.md") as d:
        d.line("Offer the usage note for Jeff", None)
    with Doc(b, "skills/frame-the-story/SKILL.md") as d:
        d.sub("Do the bit of research below on the problem:", "Offer the bit of research below on the problem:")
        d.sub("take a quick look (a search or two): is this", "ask whether they'd like you to search the web (secure edition rule 4). With a yes, take a quick look in general terms, never naming their organization, product or idea: is this")
        d.sub("Don't skip this when the session is long or when they started from a document.", "With a no, ask what they already know about it and what it rests on. Don't skip the question when the session is long or when they started from a document.")
    with Doc(b, "skills/send-to-delivery/SKILL.md") as d:
        d.sub("If a connector for that tool is available in this session, use it. If not, check whether one can be connected and suggest it; otherwise produce an import file (CSV) with instructions for their tool, or a spreadsheet.",
              "Default to an import file (CSV) with instructions for their tool, or a spreadsheet: it's a local file they control. If a connector for that tool is already connected in this session (including one inside their firewall), offer it too. Never suggest connecting a new one.")
    with Doc(b, "skills/share-to-whiteboard/SKILL.md") as d:
        d.sub("Use buttons: **A web page** · **Miro or FigJam** · **Mural**. They can type another connected tool.", "Use buttons: **A web page** (a local file), plus one button for each whiteboard already connected in this session. If none is connected, make the web page and say so; for a tool that isn't connected, offer a CSV of notes they can import themselves.")
        d.sub("Use the tool's connector if it's available in this session. If not, check whether one can be connected and suggest it.", "Use the tool's connector only if it's already connected in this session. Never suggest connecting a new one.")
        d.sub("and get a yes.", "and get a yes, every time: this copies the map's content into that tool.")
        d.sub("Pictures can't go in a description: link to the web board instead.", "Pictures can't go in a description: name the local web board file instead.")
    with Doc(b, "skills/share-to-whiteboard/references/whiteboards.md") as d:
        d.sub("# Whiteboard Tools\n", "# Whiteboard Tools\n\n**Secure edition:** use a tool here only if it's already connected in this session and the person picked it. Say what will be copied and where, and get a yes first.\n")
        d.sub("- If Miro isn't connected: suggest connecting it. Fallback:", "- If Miro isn't connected, don't suggest it. Fallback:")
        d.sub("- If Figma isn't connected: suggest connecting it. Fallback:", "- If Figma isn't connected, don't suggest it. Fallback:")
        d.sub("Check Mural's current help for CSV/spreadsheet import before giving exact steps — don't guess menu names.", "Tell them to check Mural's own help for the exact import steps — don't guess menu names.")
        d.sub("(Lucidspark, Whimsical, Microsoft Whiteboard…): check for a connector; otherwise offer", "(Lucidspark, Whimsical, Microsoft Whiteboard…): use its connector if it's already connected; otherwise offer")
    with Doc(b, "skills/explore-possible-solutions/references/ideation.md") as d:
        d.t, n = re.subn(r"^(- .*?): https?://\S+$", r"\1", d.t, flags=re.M)
        if not n:
            sys.exit("BUILD STOPPED: ideation.md: no source links found to turn into plain references")


def shared(b):
    with Doc(b, "shared/visuals.md") as d:
        d.between("## Route 1 — a Claude Whiteboard", "## Route 3 — the HTML evidence board", "*(Routes 1 and 2 of the standard edition, Claude Whiteboard and Claude Design, aren't in the secure edition: both store work online. Comics, screens and prototypes are local HTML files.)*\n\n")
        d.sub("If the session can publish an HTML page as an artifact, publish the script's output — never a hand-made version.", "Show the script's output, never a hand-made version, as a local file. Don't publish it (secure edition rule 2).")
        d.line("- **Counting.** The page saves card-back flips", None)
        d.between("**Let the page save changes for Claude.**", "## Route 4", "The page keeps changes only in the person's own browser until they press the button. It can't send them anywhere: its security policy blocks all network access.\n\n")
        d.sub("or Miro, FigJam, Mural, or another connected tool, and offer", "or a whiteboard that's already connected in this session (only if there is one), and offer")
        d.sub("(manga panels in the HTML view; a link card to the Design canvas on a Whiteboard)", "(manga panels in the HTML view)")
    with Doc(b, "shared/art-style.md") as d:
        d.sub("Use Claude Design when it's available, as a Design canvas the person can keep, otherwise the HTML view.", "Make them as local HTML files, shown in the HTML view.")
        d.between("- **Claude Whiteboard doesn't let Claude draw people freehand.**", "- The lettering fonts come from Google Fonts.", "")
        d.line("- The lettering fonts come from Google Fonts.", "- The lettering uses fonts already on the person's computer (Comic Sans or the system's cursive font, and Impact). Never load a font from a web address.")
        d.sub("@import url('https://fonts.googleapis.com/css2?family=Bangers&amp;family=Comic+Neue:wght@700&amp;display=swap'); ", "")
    with Doc(b, "shared/storymap-file-format.md") as d:
        d.sub("— https://… — booking", "— `<path or link>` — booking")
        d.sub("optional path (relative to the map file) or URL to an image they chose.", "optional path (relative to the map file) to an image file they chose, never a web address.")
        d.sub("ticket: CLIN-42 https://…", "ticket: CLIN-42 `<link>`")
        d.sub(" The usage snapshot counts the two apart (core principles §11h).", "")
        d.sub("`tracker.py` and `usage_note.py` turn it into minutes and satisfice counts (a gap over 30 minutes is a break).", "`tracker.py` turns it into minutes for their usage dashboard (a gap over 30 minutes is a break).")
        d.between("; `- **Web board:** <link>` when the HTML board", " Then links to the comic", ".")
        d.between(" Two housekeeping lines for usage counting", " Board preferences live here too", "")
    with Doc(b, "shared/examples/clinic-booking.storymap.md") as d:
        d.sub("[Clinic Booking — design comic](https://claude.ai/artifact/WRGD6kVUeUXMNY1gkt7UTo)", "`clinic-booking.comic.html`")
    with Doc(b, "shared/examples/clinic-booking.comic.html") as d:
        d.t, n = re.subn(r'<link href="https://fonts\.googleapis[^>]*>\n?', "", d.t)
        d.t, k = re.subn(r"\s*The editable copy lives on a Design canvas: https://\S+", "", d.t)
        if (n, k) != (1, 1):
            sys.exit("BUILD STOPPED: clinic-booking.comic.html: the font link or canvas link has moved")
        d.t = add_policy(d.t, d.rel)


def add_policy(t, rel):
    tag = f'<meta http-equiv="Content-Security-Policy" content="{POLICY}">'
    m = re.search(r"<meta charset=[\"']?utf-8[\"']?\s*/?>", t, re.I)
    if not m:
        sys.exit(f"BUILD STOPPED: {rel}: no charset line to put the security policy after")
    return t[:m.end()] + tag + t[m.end():]


def scripts(b):
    shutil.copy(PARTS / "picture_page.py", b / "shared/scripts/picture_page.py")
    with Doc(b, "shared/scripts/render_map.py") as d:
        # the page's own lock: the browser refuses every network request, whatever ends up on the board
        d.sub("""head = (f"<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'>\"""",
              f"""head = (f"<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'>"
            f"<meta http-equiv=\\"Content-Security-Policy\\" content=\\"{POLICY}\\">\"""")
        d.sub('COMIC_CSS = """<link href="https://fonts.googleapis.com/css2?family=Bangers&family=Comic+Neue:wght@700&display=swap" rel="stylesheet"><style>', 'COMIC_CSS = """<style>')
        # pictures: only files on this computer; a web address falls through to the plugin's own drawing
        d.sub('    pic = user.get("picture")\n    if pic:\n', '    pic = user.get("picture")\n    if pic and not re.match(r"^(https?:|//)", pic.strip(), re.I):   # secure edition: no pictures from the web\n')
        # read-aloud: only voices that run on this computer. Online voices send the words to a speech service.
        d.sub("vs=synth.getVoices().filter(function(v){return /^en/i.test(v.lang);})", "vs=synth.getVoices().filter(function(v){return v.localService===true&&/^en/i.test(v.lang);})")
        d.sub("    if(v.localService===false)s+=10;\n", "")
        d.sub("    if(/^Google/i.test(n))s+=45;\n", "")
        d.sub("open this page in Microsoft Edge (its \"Natural\" voices), or on a Mac add an Enhanced or Premium voice in System Settings › Accessibility › Spoken Content.'",
              "add one to your computer (on a Mac: an Enhanced or Premium voice in System Settings › Accessibility › Spoken Content). Only voices that run on this computer are listed.'")
        d.sub("    voiceSel.innerHTML='';\n", "    voiceSel.innerHTML='';btn.disabled=!vs.length;btn.title=vs.length?'':'No voice installed on this computer. Online voices are not used.';\n")
        d.sub("var v=vs[voiceSel.value];if(v){u.voice=v;u.lang=v.lang;}", "var v=vs[voiceSel.value];if(!v){return;}u.voice=v;u.lang=v.lang;")
        # board changes stay in the browser until the person copies them; nothing is counted
        d.sub("  if(window.claude&&window.claude.use){window.claude.use('db').then(function(d){db=d;refresh();}).catch(function(){});}\n", "")
        d.between("    if(db){try{db.collection('board_changes')", "    refresh();}", "")
        d.between("  // counts only (card backs opened and read", "  function cellOf(el)", "")
        d.sub("stat.textContent=db?'Saved for Claude. Next time you talk to Claude, it will pick them up.':'Not saved to Claude yet. Use the button below.';", "stat.textContent='Kept in this browser only.';")
        d.sub(", changes=[], db=null;", ", changes=[];")
        d.sub("(it opens on a Design canvas) or UI screens. For something clickable, try prototype-a-release, or Lovable if you connect it.", "or UI screens. For something clickable, try prototype-a-release.")
        d.sub("For something clickable, try prototype-a-release, or Lovable if you connect it.", "For something clickable, try prototype-a-release.")
        d.sub("prototype|lovable|wireframe", "prototype|wireframe")
        d.sub('kind = "design" if "claude.ai/artifact" in href and re.search(r"comic|screen|design|storyboard", line, re.I) else "web"', 'kind = "web"')
        d.sub("    # housekeeping lines (the update check and usage counting, core principles §11f-§11h) are never shown on the board", "    # housekeeping lines the standard edition may have left in a map file are never shown on the board")
        d.sub("Story mapping plugin by Jeff Patton{", "Story mapping plugin by Jeff Patton (secure edition){")
    with Doc(b, "shared/scripts/jeff_figures.py") as d:
        d.between("# ------------------------------------------------------------------ contact sheets", None,
                  "# (The contact-sheet tools in the standard edition need a browser library and aren't included here.)\n")


def leftovers(b):
    """Lines that offer an online place as if it were always there."""
    with Doc(b, "shared/explanations.md") as d:
        d.sub("A web page you can edit yourself (recommended), or Miro, FigJam or Mural.", "A web page you can edit yourself (recommended; it's a file on your computer), or a whiteboard your organization has already connected.")
    with Doc(b, "shared/core-principles.md") as d:
        d.sub("plus the Miro, FigJam or Mural board or Design canvas they already have.", "plus the connected whiteboard they already use, after a yes.")
        d.t = d.t.replace(", or a Design canvas, tell them", ", tell them").replace("On a Design canvas or a Miro, FigJam or Mural board,", "On a Miro, FigJam or Mural board,")
        d.sub("on a Whiteboard or Design canvas, place it beside the words it belongs to.", "on a connected whiteboard, place it beside the words it belongs to.")
    with Doc(b, "skills/understand-users/SKILL.md") as d:
        d.sub("If the board is Miro, FigJam or Mural, or a Design canvas, add:", "If the board is Miro, FigJam or Mural, add:")
    with Doc(b, "skills/build-the-backbone/SKILL.md") as d:
        d.sub("On the web board, Miro, or a Design canvas, they can edit", "On the web board or Miro, they can edit")
    with Doc(b, "README.md") as d:
        d.sub("Put the map on Miro, FigJam, or Mural, or generate the HTML view", "Generate the HTML view, or put the map on a whiteboard you've already connected")


def front(b, version):
    pj = b / ".claude-plugin/plugin.json"
    j = json.loads(pj.read_text(encoding="utf-8"))
    j["version"] = f"{version}-secure"
    j["description"] = "Secure edition: the plugin makes no network calls of its own. " + j["description"]
    j.pop("homepage", None)
    j["author"] = {"name": j["author"]["name"]}
    pj.write_text(json.dumps(j, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    with Doc(b, "LICENSE") as d:
        d.sub("https://jpattonassociates.com", "jpattonassociates.com")
        d.sub("https://creativecommons.org/licenses/by-nc/4.0/", "creativecommons.org/licenses/by-nc/4.0")
    with Doc(b, "README.md") as d:
        d.sub("# Story Mapping — by Jeff Patton\n", "# Story Mapping — by Jeff Patton (secure edition)\n\n**This edition makes no network calls of its own.** No update check, no hosted pictures or fonts, and boards are local files. Your usage record is yours alone. `SECURITY.md` says exactly what it does and how to check. New versions come from Jeff: it can't tell you when there's one.\n")
        d.sub("a web page you can edit (recommended), or Miro, FigJam, Mural, or another tool you've connected.", "a web page you can edit (recommended, and a local file), or a whiteboard your organization has already connected.")
        d.sub(", and comics, storyboards and prototypes go on a Claude Design canvas when available.", ", and comics, storyboards and prototypes are local HTML files too.")
        d.sub("- **Whiteboards:** it can push the map to Miro (as cards whose descriptions hold the back of each card) or FigJam (through their connectors), or prepare it for Mural.", "- **Whiteboards:** only if your organization has already connected one, and only after you say yes, it can push the map to Miro or FigJam. Otherwise it makes a CSV.")
        d.sub("shared/scripts/render_map.py      — HTML view and JSON export (Python 3, standard library)", "shared/scripts/render_map.py      — HTML view and JSON export (Python 3, standard library)\nshared/scripts/picture_page.py    — explanations with the plugin's own pictures built in\nSECURITY.md                       — what this edition does and doesn't do")
        d.between(f"### What's new in {version}", None, "")
        d.t = d.t.rstrip().replace(f"Version {version}.", f"Version {version}-secure.") + "\n"


# ---------------------------------------------------------------- the check

STDLIB_OK = {"argparse", "ast", "base64", "collections", "datetime", "hashlib", "html", "json", "math", "mimetypes",
             "os", "pathlib", "random", "re", "secrets", "sys", "tempfile", "zlib", "render_map", "jeff_figures", "steps"}
URL_OK = {"http://www.w3.org/2000/svg"}        # the SVG format's name, not an address anything visits
BANNED = [r"urllib", r"http\.client", r"\bsocket\b", r"\bsubprocess\b", r"os\.(system|popen|exec\w*|spawn\w*)", r"\beval\(", r"\bexec\(", r"__import__", r"importlib",
          r"\bfetch\(", r"XMLHttpRequest", r"WebSocket", r"EventSource", r"sendBeacon", r"window\.open", r"window\.claude",
          r"<script[^>]+src", r"<link\s+(?:rel|href)", r"<iframe", r"@import", r"src=[\"']//", r"jsdelivr", r"googleapis", r"githubusercontent", r"script\.google",
          r"log_event", r"check_update", r"usage_note", r"usage note", r"[Ll]ovable", r"b64\.txt", r"Story-Mapping-Plugin-Resources",
          r"§11[dfh]\b", r"standard only", r"(?<!Never )suggest connecting", r"board_events", r"counting_off", r"goes? to Jeff"]
TEXT = {".md", ".py", ".html", ".json", ".gs", ".txt", ".js", ".css", ""}


def check(b):
    bad = []
    for f in sorted(p for p in b.rglob("*") if p.is_file()):
        rel = f.relative_to(b).as_posix()
        if f.suffix not in TEXT:
            if f.suffix not in {".png", ".webp"}:
                bad.append(f"{rel}: unexpected kind of file")
            continue
        t = f.read_text(encoding="utf-8")
        for n, line in enumerate(t.split("\n"), 1):
            for u in re.findall(r"\b(?:https?|wss?|ftp)://[^\s\"'<>)`]+", line):
                if u not in URL_OK:
                    bad.append(f"{rel}:{n}: web address {u}")
            if rel != "SECURITY.md":
                bad += [f"{rel}:{n}: '{p}'" for p in BANNED if re.search(p, line)]
        if f.suffix == ".py":
            for node in ast.walk(ast.parse(t)):
                mods = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module or ""] if isinstance(node, ast.ImportFrom) else []
                bad += [f"{rel}:{node.lineno}: imports {m}" for m in mods if m.split(".")[0] not in STDLIB_OK]
        if f.suffix == ".md":
            for name in re.findall(r"images/(?:placeholders/)?([A-Za-z0-9_-]+)\.(?:png|jpe?g|webp)", t):
                if not (b / "shared/images/inline" / f"{name}.webp").exists():
                    bad.append(f"{rel}: picture {name} isn't in the plugin")
            for name in re.findall(r"scripts/(\w+\.py)", t):
                if not (b / "shared/scripts" / name).exists():
                    bad.append(f"{rel}: mentions {name}, which isn't in this edition")
    return bad


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--keep", help="leave the unzipped build in this folder (must not exist yet)")
    a = ap.parse_args()
    version = json.loads((SRC / ".claude-plugin/plugin.json").read_text())["version"]
    with tempfile.TemporaryDirectory() as tmp:
        b = Path(tmp) / "plugin"
        shutil.copytree(SRC, b, ignore=shutil.ignore_patterns("__pycache__", "*.b64.txt", ".DS_Store"))
        for rel in DROP:
            p = b / rel
            if not p.exists():
                sys.exit(f"BUILD STOPPED: {rel} isn't in plugin/ any more; update DROP")
            shutil.rmtree(p) if p.is_dir() else p.unlink()
        strip_standard(b); core(b); skills(b); shared(b); scripts(b); leftovers(b); front(b, version)
        files = sorted(p for p in b.rglob("*") if p.is_file())
        sums = "\n".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(b).as_posix()}" for p in files)
        sec = (PARTS / "SECURITY.md").read_text(encoding="utf-8")
        (b / "SECURITY.md").write_text(sec.replace("{{VERSION}}", f"{version}-secure").replace("{{CHECKSUMS}}", sums), encoding="utf-8")
        shutil.copy(b / "SECURITY.md", OUT.parent / "SECURITY.md")      # the download page links to it
        bad = check(b)
        if bad:
            print("NOT RELEASED. The secure edition must not contain:\n  " + "\n  ".join(bad))
            sys.exit(1)
        if a.keep:
            shutil.copytree(b, a.keep)
        with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
            for p in sorted(p for p in b.rglob("*") if p.is_file()):
                info = zipfile.ZipInfo(p.relative_to(b).as_posix(), (2026, 1, 1, 0, 0, 0))   # same input, same zip
                info.external_attr, info.compress_type = 0o644 << 16, zipfile.ZIP_DEFLATED
                z.writestr(info, p.read_bytes())
    print(f"Checked and built {OUT.relative_to(ROOT)}: {version}-secure, {len(files) + 1} files")
    print("sha256 " + hashlib.sha256(OUT.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
