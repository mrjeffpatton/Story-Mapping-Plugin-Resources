# The Evidence Board — how every visual is made

Jeff calls the big shared visualization the **evidence board** — like the board detectives build in a crime drama. As they find new evidence, they rush in and update the board. Jeff's workshop handout says the same about a team's work wall: keep it fresh, add new information after every round, take the stale stuff down, compress and stack what you don't need every day.

So: keep **one evidence board per idea**, alive the whole time, through every step and every session, and update it the moment something is kept. When someone asks for it to be reorganized, do it.

**Which kind of board is their choice.** In the opening (core principles §5), introduce the board with `images/evidence-board.webp` and ask how they'd like to see it: a web page (the HTML view, recommended), or Miro, FigJam, Mural, or another connected tool, and offer to show rough examples first. Record the choice under **## Experience** as `- **Board:** web page` (or `Miro`…) and use it from then on. If they never chose (an older map file), use the web page. **The Claude Whiteboard view is retired for now** (Route 1): a map that says `Board: Claude Whiteboard` switches to the web page, with one line saying so (core principles §5).

## The house style — every board, every route

- **Cards.** Everything on the board is a card. Some look like sticky notes; some are **panels**.
- **Panels.** A panel is a movable card that holds a lot of information, usually a table. It has a clear **bold title**, for example Assumptions & evidence, Decisions made, Risks & next best tests, Discussions we still need to have, What we've built, or Claude's suggestions.
- **Top- and left-aligned**, always: everything in a box, card or panel starts at the top left. (Only the Begin circle and End stop sign center their words.)
- **Boxes read at a glance:** a short **bold title or phrase**, then the description; several things as a real list; an assumption reference on the item it supports, or once below a list it covers (core principles §8).
- **Very light backgrounds everywhere.** Canvas boxes are light grey, outlined in their zone's color. User cards are almost white. Map cards are pale versions of their kind's color.
- **Every color means something.** Card backgrounds are always very light so the words are easy to read. The strong color is the heavy edge on the left. One palette everywhere (it lives in `render_map.py` as `PALETTE`):

| Card | Background | Edge |
|---|---|---|
| Activity | light orange | orange |
| Step | light blue | blue |
| Good, or a plain detail | light yellow | gold |
| Better | light green | green |
| Best | light purple | purple |
| Recover (what goes wrong) | light red | red |
| Journey: pain / joy / question / context | light red / green / purple / gray | matching |
| Canvas boxes | light grey | red problem · blue solution · green value |
| Hypothesis parts | light red · light blue · light green | — |
| User cards | almost white | dark gray |

- **User tags sit at the bottom of the card too:** a small neutral label (gray outline, white fill) with the user's figure and name, from `[for: …]`, beside GOOD/BETTER/BEST and the status. No tag means everyone. Never put who a card is for into its words. On a Whiteboard the footer reads "For Coach · BETTER".
- **Status sits at the bottom of the card:** "✓ Built Nov 26 · 12:10", "Not yet built" (shown on unbuilt cards in a release where building has started, dimmed with a dashed outline), or "+ Added after build". Each release lane shows "x of y built".
- **Claude's suggestions that haven't been kept yet** have a dashed outline (a gray outline on a Whiteboard). The word "draft" never appears.
- **What just changed glows.** On the web page, everything new or edited since the last redraw gets a yellow highlighter background that fades over about 30 seconds, once (a reload doesn't make it glow again), and the page scrolls to the first change. The script does this: it keeps a small `<page>.html.seen.json` beside the page to compare with. `--focus <part>` opens the page at a part of the board (frame, users, map, details, releases, envision, risks, metrics, build…); `--no-glow` turns the highlighting off (the tour uses it). People who've set their computer to reduce motion get a plain highlight that disappears instead of the fade. Whiteboards and Miro/FigJam/Mural can't animate: say in a line what changed and where.
- **A color key sits next to whatever it explains**: above every map and journey map, under the canvas, above the measures. It shows only what's actually on that piece. The script draws the keys. Never remove them.
- **Section headings are way-finders, like street signs.** Each section's heading sits at its top left, bold, one size below the board title, and stays readable at any zoom. On a Whiteboard the script makes them board text (container titles shrink as you zoom out); in the HTML view they stay stuck to the top while you scroll the section.
- **A legend for the letters.** Next to the progress map sits **What the letters mean**: F fact, A assumption, D discussion, M metric, T next best test, R release, and where the Decisions are. Each line says where to find all of that kind (on the web page, a link). It shows only the letters actually on the board. The script draws it. Never remove it.
- **Facts & assumptions share one panel:** facts first, then assumptions, with a line saying an assumption is a potential fact, and that assumptions that must be true for the idea to succeed are risks.
- **The progress map comes first,** at the top of every board, with a link to download the PDF summary beside it (core principles §11c, §11b). It's a hub (the split framing dot, Explore possible solutions above, users and today's journey below as a triangle), then a line of evenly spaced steps. Color says which side (red problem, blue solution, green the start, split both); fill says how far.
- **Real lists.** A paragraph that's really a list becomes a list. In narrow spaces (small cards, canvas boxes, user-card quadrants), drop the bullets and start each item on a new line.
- **Explanations on any page** follow core principles §4b: pictures threaded through the text, bold headlines, pull quotes, and supporting detail folded under twisties (`<details>`).

**Never draw a canvas, hypothesis, user card, map, release strategy, or development strategy by hand** — no improvised HTML, inline widgets, Visualizer drawings, or text lists of something already drawn. Use the routes below; they all come from the plugin's own script, so everyone sees Jeff's layouts.

## The script

`shared/scripts/render_map.py` (paths below are relative to a skill's base directory):

```bash
python3 ../../shared/scripts/render_map.py <file>                        # full HTML evidence board → <name>.storymap.html
python3 ../../shared/scripts/render_map.py <file> --only <piece>         # one piece → <name>.<piece>.html
python3 ../../shared/scripts/render_map.py <file> --draft <draftfile>    # include Claude's suggestions not kept yet (dashed outline)
python3 ../../shared/scripts/render_map.py <file> --whiteboard [--draft <draftfile>]   # Claude Whiteboard elements (JSON)
python3 ../../shared/scripts/render_map.py <file> --json                 # the parsed file, for exports
```

Pieces: `frame`, `canvas`, `hypothesis`, `users`, `journey`, `map`, `releases`, `dev`, `built`, `risks`, `measures`, `discussions`, `confidence`, `narrative`, `all`. Add `--view orientation` to open the map in the orientation view.

## Route 1 — a Claude Whiteboard (retired for now, v0.16.0)

*Not offered. The web board (Route 3) does much more: editing, card backs, folding slices, the orientation view. Kept here, with `--whiteboard` in the script, so it can come back when the Whiteboard catches up.*

If they chose a Claude Whiteboard and this session can create artifacts from the **Whiteboard** type (check the artifact tool's list of types, quickly and silently), the evidence board is a Claude Whiteboard. It's one shared space where people see changes live and can rearrange things themselves. If the type isn't available here, say so in a line and use the web page.

**Creating it** (once per idea, usually at the start of the first step):
1. Create one artifact from the Whiteboard type, titled "`<Title>` — evidence board". Follow the type's own instructions when writing to it.
2. Generate the elements: `render_map.py <file> --whiteboard --draft <draftfile>` → `{"meta", "elements", "notes"}`. Ids are `e1, e2, …` in back-to-front order.
3. Write `board/meta` (from `meta`) first, then the elements, at most 50 per call, keeping each call under 64 KB. Follow anything in `notes` (e.g., upload a person's chosen picture and place it where the note says).
4. Record the board's link in the map file under **## Experience** as `- **Evidence board:** <link>`. In later sessions, reopen that board — never make a second one.
5. **Remind them how it works**: *"You can move or change anything on the board, and I'll pick up your changes. If you'd like it reorganized, just tell me."* Say the "you can change it yourself" part again every time you give them summaries, suggestions or assumptions (core principles §2b).

**Updating it as you go** — after every confirmed change:
- Read the board first (its meta and elements) — people may have moved or edited things.
- Write only what changed: update the cards whose text changed, add new cards beside their neighbours, remove what's been taken down — keep ids and anything people moved. Use the `--whiteboard` output as the reference for *where* new things go and how they look; never rebuild the whole board.
- In a fast group session it's fine to batch a few confirmed changes into one update.
- Keep it readable as it grows: collapse finished detail, move stale material to a "set aside" area at the edge. Don't delete what people put there.

**Reading changes back:** people can change the board themselves. Tell them so ("You can change anything right on the board — I'll read your changes back and record them"). When they ask, or before working on that part of the map, read the board, compare it with the file, and play back each difference: *"On the board, 'Filter by doctor' moved from R2 to R1 — keep that?"* Write only what they confirm. The Markdown file stays the master copy.

**How the script handles the Whiteboard** (so the board matches the house style):
- **Top-left words.** A Whiteboard block always centers its own words top to bottom, so the script lays the words over an empty block as a separate text element, grouped with the block so they move together. Blocks are sized for their words, with small inside margins.
- **Outlines, not edges.** Blocks can't have a separate left edge or a dashed outline, so each card's whole outline is its edge color, and Claude's suggestions get a gray outline (the color key says so).
- **Corners.** The Whiteboard only has square and fully rounded blocks; the script uses square.
- **Begin and End.** Begin is a true circle, sized so the words fit without stretching it. End is a regular octagon in a lighter red (the same lightness as the Begin circle), drawn as a picture (the Whiteboard has no octagon shape), with dark red words laid over it.
- **Pictures.** Claude doesn't draw people freehand on the Whiteboard. User types and user profiles get Jeff's pen-style figures (`pen-style.md`), which the script places as **pen strokes** made by `jeff_figures.py`, so they show without a frame. Proto-personas get Jeff's pen head too, with a line pointing to the manga picture in the HTML view. A person's own chosen picture is uploaded instead (see `notes`). Systems and agents get a droid.
- **Envision the experience** is its own section: the narrative, a link card to the design comic on its Design canvas, and the UI screens.

## Route 2 — Claude Design (for pieces people will refine visually)

When the Design type is available, use it for **design comics, UI screens, storyboards, and prototypes**, and — if they'd like richer cards — the epic canvas and user cards with faces. One Design canvas per idea, an artboard per piece. Pin each piece to the evidence board with a link card. Tell them they can edit directly on it, and read changes back the same way.

## Route 3 — the HTML evidence board (the web page; always available)

The full HTML view (`render_map.py <file> --draft <draftfile>`) *is* the evidence board. Regenerate it after every confirmed change *and every time you suggest something* (with `--draft`), write it next to their map file (on their computer, if connected), and show it. It highlights what changed and scrolls to it by itself; add `--focus <part>` to open it at the part you're talking about. Use `--only <piece>` to show just the piece being worked on. If the session can publish an HTML page as an artifact, publish the script's output — never a hand-made version.

**What the web board does on its own** (v0.16.0):
- **The back of the card.** Every map card has a folded corner, top right: dark with a count when its back holds something, pale when it's empty. Click it to flip the card, enlarged over the map, to its back (why, looks like, build notes, risks & questions, sketches, metrics, what we learned, notes, Claude's notes). Every section can be edited there; changes come back like any board edit. The tags on a card (metrics, assumptions, discussions, who it's for, build status) show on the back with their full text.
- **Fold release slices.** Each release name has a twistie. A closed slice is one bar across the map: "34 cards hidden · 34 of 34 built · **55 changes from learning**". A bar above the map offers **Close built releases** · **Open all** · **Close all**. Which slices are closed is saved like other board changes (`- **Closed slices:** R1, R2` under **## Experience**).
- **What we learned.** A released release shows its What we learned lines under its release metrics, linked to the **What we learned** panel after Impact in the release strategy.
- **Learned cards.** Cards tagged `[learned]` get the learned color (teal) and a small "learned" mark; the lane shows "N changes from learning."
- **Orientation map.** A toggle above the map, **Full map** · **Orientation map**: just the backbone, activities with their steps hanging below, faint dots per step for its cards (filled when built) and the releases they're in. Good for big maps and first looks. The choice is saved (`- **Map view:** orientation`).
- **Counting.** The page saves card-back flips, reads and edits, view switches and folded slices with the other board changes (as `card_back` and `board_view` rows), so Claude can relay them as counts (core principles §11h). Counts only, never words.

**People can change the map on the web page** (core principles §8b): drag cards between release lanes or up and down a column, click a card to edit it, + add a card, edit step and activity names, and drag user cards to reorder them. The page keeps a list of their changes and shows a **Send changes to Claude** button that copies them for pasting into the chat. After 30 idle minutes it shows *"Done for the day? Tell Claude."*

**Let the page save changes for Claude.** When you publish the board as an artifact and the artifact tool offers capabilities, declare `{db:{}, user:{}}` for it (publish first, then declare, the first time). The page then also saves each change to its `board_changes` collection (`{change, text, applied:false}`). Record the artifact's link under **## Experience** as `- **Web board:** <link>`. At the standard start, read that collection with the artifact tool's database read action; for each row not yet applied, update the map file, then set `applied: true`. Republish the regenerated page to the same artifact, so the link never changes. Where the page can't save (a local file, no capability), the button is the way back.

## Route 4 — Miro, FigJam, Mural (or another connected tool)

When they chose one, at the start or later. See *share-to-whiteboard*. Keep the HTML view up to date as well, because it's always the complete version.

## Claude's suggestions (not kept yet)

Suggestions they haven't kept yet live in `<name>.draft.md` beside the map file, in the same format. Everything in it that isn't in the map file is drawn with a **dashed outline**, or a gray outline on a Whiteboard, and the color key explains it. There are no tags and no "draft" labels.

**Suggested rewrites of kept content** (core principles §2g) go in the same file under the same heading. The board keeps the kept text and shows the suggested version beside it in a dashed box labeled **Suggested rewrite** (canvas boxes, the hypothesis, release fields). Never replace kept content with a suggestion until they keep it.

Ask in the conversation whether to keep them (core principles §1). When they keep something, write it to the map file, remove it from the draft file, log it in **## Claude's Suggestions** if it came from Claude, and redraw it with a plain outline right away. On a Whiteboard, editing a dashed card counts as keeping the edited version, after a one-line playback. Kept content is never replaced by a suggestion. When a step is done, the draft file should be empty, so delete it.

## Layouts (what every route shows)

- **The frame:** the opportunity/epic canvas on the left, the **hypothesis to its right**, and the **user models below the canvas**; the map goes below the users.
- **Text fit:** when a canvas box's words don't fit, **make the box bigger first** (the script grows the row or column, keeping the layout aligned), then shrink the font a little (in the HTML view, down to a readable minimum). Text is never cut off and never spills out of its box. On the Whiteboard the smallest text size is already in use, so boxes just grow.
- **Opportunity/epic canvas:** five columns, the top two-thirds and a bottom third. Red problem zone: Users & Customers (full height, column 1), Problems over Solutions Today (column 2), Business Challenges along the bottom of columns 1–2. Blue solution zone: Solution Idea (full height, column 3), Budget below. Green value zone: What Will Users Do To Get Value? over Adoption Strategy (column 4), User Metrics (full height, column 5), Business Impact along the bottom of columns 4–5. **Box titles and content only.**
- **Problem first:** only the red problem zone is filled; the solution and value zones show as one calm "Solutions come later" placeholder, and the color key shows only Problem. The **problem hypothesis** sits where the hypothesis goes (people and problem in red, impact in green). When a solution is chosen, the zones fill and the full hypothesis replaces it.
- **Solutions we've considered** sits below the canvas and hypothesis: small cards (name, a sentence, the pain it came from, a Small/Medium/Large chip). The chosen one is highlighted ("Going forward"), Claude's suggestions have a dashed outline, parked ones are dimmed. On a Whiteboard they stack below the discussions.
- **Several hypotheses** (one per kind of user with very different needs): side by side under **HYPOTHESES**, each drawn exactly like a single hypothesis, with who it's for in small capitals above it. The square brackets never show.
- **Hypothesis:** **Hypothesis** as a big bold title, "We believe" in normal text below it, then four parts, each with a small label beside it: **People & needs** — "[user] [their own words] [problem]" with no trailing colon (light red); **Solution** — "If we build [solution]" (light blue); **Outcome** — "They will [outcome]" (light green); **Impact** — "Resulting in [impact]" (light green). The parts sit one under the other with no space between them, each just tall enough for its words.
- **User cards:** a small label above every card says what it is — **User type**, **User profile**, or **Proto-persona**. *Type* — a small, almost-white card with a title and a short description, wide enough that words never split, with its picture **inside** the card: a pen-style stick figure for a person, tailored to who they are, a droid for a system or agent. *Profile* and *proto-persona* — a canvas: name and user type across the top, then a 2×2 below: **Picture** upper left, **About** upper right, **Behavior** lower left, **Motivations** lower right. Profile pictures are Jeff's pen-style heads (`pen-style.md`); proto-persona pictures are manga (`art-style.md`); their chosen picture replaces the drawing. Profile and persona cards are playing-card shaped: tall, and wide enough for their words (500px in the HTML view, 600 on a Whiteboard), keeping the 2×2. In the quadrants each item starts on its own line, including "Different because". **Most important users first**, in the map file's order; on the web page people can drag the cards to reorder them, and a line above the cards says so. Systems and agents get one of the plugin's original droids. **Organizations** get a building in Jeff's pen style that reflects their size, a plain outline for a type, a shaded side for a profile, and a place in color with its name on a sign for a made-up example, with the label **Organization type**, **Organization profile** or **Example organization**; profiles and examples have only two boxes, **Picture** and **About**. They never sit above an activity on the map; cards that exist because of them carry their name as a "for" tag.
- **Maps:** index-card-sized cards, all the same size, in the house-style colors above, with only a small gap between columns and **no space between rows**. User type cards sit above the activities (two cards tall, picture inside, not repeated when the user doesn't change; when several kinds of user do the same activity, their cards sit side by side above it), then the activities above their first step, then the steps, then the details. On every card the **short verb phrase comes first**, at the top left; on detail cards, the kind (Good, Better, Best, Recover) goes in small gray capitals at the **bottom**, with the status. Cards are big enough, and the text small enough, that words are rarely cut off with "…". A color key sits above the map. **Begin** is a green circle at the left of the steps row and **End** a red stop sign (a regular octagon) at the right, with their words inside. Release lanes divided by dashed lines, with the release name and "Release metrics" at the left of each lane.
- **Releases:** target users, then Output → Target outcome → Metrics → Impact.
- **Development strategy:** walking skeleton, risks and dependencies, then cards × opening / mid / end game.
- **Risks & next best tests:** one panel, laid out as a table with three columns: **Risk or question → What we need to learn → Next best test**. Each next best test is its own **test card**: the test's name, what we'll do, the decision rule, and at the bottom whether it has run and what we found. Across the top of the panel sit a **thumbnail of the hypothesis** ("What we're testing") and the latest five-question check as dot meters (3 or less in red). Any question rated 3 or below with no test yet gets a row whose "learn" and "test" cells are discussions we still need to have. Below the panel, folded under twisties, are "How confidence has changed" and "Our bets". On a Whiteboard the table is three blocks per row, and dashed arrows run from each bet to its test.
- **Our bets** (folded away under Risks): every untested assumption as a yellow sticky on a 3×3 grid, confidence low → high across, cost if wrong high → low down. The low-confidence, high-cost corner is red and labeled "Riskiest — test these first." Unrated assumptions sit below the grid, and settled ones (confirmed or disproved) sit faded below that. "How confidence has changed" (also folded) holds the Confidence Log trail and earlier five-question checks.
- **Measures:** one column per activity, in map order, with each measure as a card under the activity where it's captured (anything not tied to one activity goes under "The whole story"). Each card shows its ID and kind (colored by kind), the step, how it's captured, the target (or "baseline first"), and the releases that use it.
- **Placeholders:** every section and canvas box keeps its heading even when empty, labeled "A discussion we still need to have" or "A discussion we skipped — we'll have it later." Never a bare empty box. An empty **User Metrics** box adds: "It'll be a lot easier when we have a map. It'll contain lots of things we can measure about your solution."
- **What we've built:** a panel with a timeline, newest first. Each entry is a slice or release that went live, with its date, time and what it included. A filled dot marks a whole release.
- **Claude's suggestions:** a folded panel listing every suggestion that was kept, with its status, so people can review them whenever they like.
- **Progress map:** the eight-step timeline across the top, the any-time line below it (with a dotted line dropping down after framing), the loop from Release and learn back to the release strategy, a key at the lower left, a ◀ now marker, and a short note under each dot. As short as possible vertically; as wide as the frame.
- **Envision the experience:** the narrative (with a "Read it to me" button: play, pause, speed, voice), the design comic (manga panels in the HTML view; a link card to the Design canvas on a Whiteboard), and the UI screens, each with a pill saying which release it's scoped to.
- **Risks & next best tests** also carries a note that there are more confidence questions than Jeff's five (core principles; *test-risky-assumptions*).
- **Pictures:** user types and profiles in Jeff's pen style (`pen-style.md`); proto-personas, design comics and storyboards in the manga house art style (`art-style.md`). Read the right one before drawing any person or comic panel.

The HTML view's footer shows the plugin version. If the visuals don't look like this, check the installed version first.
