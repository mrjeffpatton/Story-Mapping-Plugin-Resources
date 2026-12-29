---
name: share-to-whiteboard
description: Pushes a story map from the person's story map file to a visual whiteboard — Miro, FigJam, or Mural — laid out as sticky notes with the frame and users above, activities and steps across the top, details below, and release slices as lanes; also regenerates the local HTML view. Use when someone says "put this on Miro", "send the map to FigJam", "Mural board", "whiteboard", "share the map with my team visually", or "show me the map".
---

# Share to a Whiteboard

The Markdown story map file is the master copy. This skill makes a visual copy — a local HTML view, or a board in Miro, FigJam, or Mural — so people can see the map and work with it together.

**The file stays the master copy.** Changes made on a board don't flow back automatically — but Claude can read Miro (and, where the connector allows, FigJam) back, walk through each difference with them, and write only what they confirm. Say so up front, and remember to ask later whether they've changed the board (core principles §2b).

**The Claude Whiteboard view is retired, for now** (core principles §5): the web board does much more. Don't offer it.

## Before you start

Do the **standard start** in `../../shared/core-principles.md` (§0; paths are relative to this skill's base directory). Also read `references/whiteboards.md`.

**Requires:** some map content (a journey, backbone, or orientation map).

*If the shared files can't be read:* help them do it, don't do it for them; ask one question at a time, with buttons for simple answers; ask → show → confirm → record; nothing they haven't kept goes in the file, and never write "draft" on anything; challenge claims about people, desires, behavior, and technology; and open a first session with "Hi! I'll help you story map your idea the way Jeff Patton would: get the big picture, find the holes in your thinking, and plan small releases that actually work. Where would you like to start?" and four buttons: Learn a bit about stories and story mapping · Take a tour of what this plugin does · Dive in with my own idea · Start in the middle with a skill

## Steps

1. **Ask where**, unless they already chose a board at the start (it's under **## Experience** as `Board:`). Use buttons: **A web page** · **Miro or FigJam** · **Mural**. They can type another connected tool. Then ask what to include: the whole map, just the backbone, one release, today's journey, or the orientation map. If this becomes their main board, update `Board:` under **## Experience**.
2. **Parse the file** with `python3 ../../shared/scripts/render_map.py <file> --json` to get activities, steps, cards, tags, releases, users, and frame reliably.
3. **Local view:** run `python3 ../../shared/scripts/render_map.py <file>` to write `<name>.storymap.html` next to the file; check it renders; tell them where it is.
4. **Whiteboard:** follow the tool's section in `references/whiteboards.md`:
   - Use the tool's connector if it's available in this session. If not, check whether one can be connected and suggest it.
   - Before creating anything, say what you'll create and where (new board or existing; board name) and get a yes.
   - Lay out the map using the standard layout below.
   - Share the board link and say what was created.
5. **Record** under **## Experience** (or a "Boards" line): tool, board link, date, what was included. Change Log line. Then record `whiteboard_shared` with the tool (core principles §11g).

## Standard layout

Mirror the visual view (`render_map.py`), so the board looks like the plugin's map. Use the **house style** in `../../shared/visuals.md`:
- very light card backgrounds, with the strong color as the card's edge (a thick left border where the tool allows it, otherwise a colored outline)
- text aligned to the top
- status at the bottom of the card
- panels with bold titles
- a **color key** next to the map

Use the exact colors in `PALETTE` in `render_map.py`. Everything in a card or box is top- and left-aligned, cards sit close together with no space between rows, and backgrounds stay very light (`../../shared/visuals.md`). Never write the word "draft". Claude's suggestions that haven't been kept yet get a gray outline, and the key explains it.

- **Top band — the big story:** the opportunity/epic canvas drawn as Jeff draws it — five columns, red problem zone (Users & Customers; Problems over Solutions Today; Business Challenges below), blue solution zone (Solution Idea; Budget below), green value zone (What Will Users Do To Get Value? over Adoption Strategy; User Metrics; Business Impact below). Light grey boxes outlined in their zone's color, box titles and content only (bold short titles and real lists, as in the map file). Beside it, the hypothesis: **Hypothesis** as a big bold title, "We believe", then four labeled parts — People & needs (light red), Solution (light blue), Outcome and Impact (light green) — with no space between them.
- **User cards:** one card per user — type (name + description), profile, or persona (Name — Type) — with the picture (house-style drawing, their own photo, or droid) if the tool allows images, and a small label above each card: User type, User profile, or Proto-persona.
- **User type cards above the map:** an almost-white card, two cards tall, above an activity naming who does it, with their picture inside (one of Jeff's stick figures from `../../shared/images/stick-figures/` for a person, a droid for a system or agent). Wide enough that words never split. Don't repeat it when the next activity has the same user. When several users share an activity (`— Dana, Grandparent Helper`), put all their cards above it, side by side.
- **Color key:** a row of small sample cards above the map (Activity, Step, Good, Better, Best, Recover, and Built or Not yet built if anything's built), showing only what's on the map.
- **Activities row:** light orange index cards with an orange edge, the same size as steps, each above its first step.
- **Steps row:** light blue index cards with a blue edge, left to right.
- **Body — cards with backs:** on Miro, every detail card is a Miro **card** (not a sticky): the front is the card's title, and **the back of the card is the card's description**, written as labeled lines (`Status: …`, `Why: …`, `Build notes: …`, `Risks & questions: …`, `Metrics: …`, `What we learned: …`, `Claude's notes: …`), from the card's back in the map file plus its tags. A card with a description shows a bit taller, which is the cue there's a back. Pictures can't go in a description: link to the web board instead. (`references/whiteboards.md` has what reading back must handle.) On boards with no card backs (FigJam, Mural), use notes, and put the back in a linked note.
- **Body:** detail cards under their step, top to bottom in file order, colored by kind: good or plain detail (light yellow), better (light green), best (light purple), recover (light red). The short verb phrase comes first, at the top. At the bottom, small and gray: the kind (GOOD, BETTER, BEST, RECOVER) and "✓ Built Nov 26 · 12:10", "Not yet built", or "+ Added after build". Small inside margins, so words are rarely cut off with "…". Begin is a true circle; End is a regular red octagon. `[S#]`, `[built]` and `[added]` tags are never shown as text tags.
- **Release lanes:** a dashed line across the map for each release. To the left of each lane: the release name, a short "Release metrics" list, and for a released release, its **What we learned** lines and "N changes from learning." Cards tagged `[learned]` get the learned color. That release's details sit in the lane under their step; untagged details go below the last lane in "not yet in a release."
- **Release strategy area** (below the map): per release, Output → Target outcome → Metrics → Impact, with target users above.
- **Development strategy** (if any): per release, the walking skeleton line and a small grid of cards × opening/mid/end game.
- **Risks & next best tests** (if any): a panel laid out as a table, Risk or question → What we need to learn → Next best test, with each test as its own card (name, what we'll do, result) and a thumbnail of the hypothesis at the top. The assumptions grid (confidence × cost if wrong) sits below it. See `../../shared/visuals.md`.
- **What we've built** (if any): the build history, newest first.
- **Measures** (if any): one column per activity, with each measure card under the activity where it's captured, colored by kind.
- **Tags:** keep tags in the card text (e.g., `[better]`, `[A3]`) or use the tool's tags.
- **Today's journey:** a separate area, same layout and house style: pains light red, joys light green, questions light purple, other context light gray.
- **Discussions, decisions, assumptions:** panels with bold titles to the right, if they want them.
- **Card size:** index-card proportions (5:3), about 200×120 px, 20 px gaps, a column per step — keeps the map from getting too wide.

## End

**Track it** (core principles §11g). *Reached* means the board is where they wanted it. Wins to watch for: `changed-mind` or `found-hole` when changes come back from other people.

Remind them the file is still the master copy, and that if they change the board you can help bring changes back into the file with them. Ask what they'd like to do next on the path.
