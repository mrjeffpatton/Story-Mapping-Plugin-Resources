# Whiteboard Tools

Tool capabilities change. Always check what the connected tools in this session actually offer (their tool names and descriptions) before planning, and follow each tool's own instructions over anything here.

## Miro

- Miro offers an MCP connector. Its canvas tools create and update board content; Miro's instructions ask you to read its canvas composer guidance first (a tool usually named like `canvas_get_canvas_composer_skill`) and follow it.
- Typical flow: create a board (or use one the person names) → lay out the map with the standard layout (frames, shapes for activities and steps, **Miro cards** for details, with the card's back as its description) → share the link. A big map takes a few calls; send one frame per call.
- **Miro cards:** a card has a title and a description, both writable and readable. Line breaks in the description survive. Tags on a Miro card can be read but not written. Cards synced from Jira or another tool are read-only in Miro except for their position: for those, the back lives in the ticket.
- **To bring board changes back:** read the board (a tool usually named like `canvas_read_as_svg`), compare with the file, and walk through each difference with the person. Confirm each change before writing it to the file. What reading back must handle (tested 2026-12-15):
  - **Text edited in Miro comes back as HTML:** titles and descriptions wrapped in `<p>…</p>`, blank lines as `<p><br /></p>`, and entities (`&#39;`, `&#34;`, `&amp;`). Strip the tags and unescape before comparing, or untouched cards look changed.
  - **Ignore tiny moves:** Miro nudges cards by a few pixels. Only report a move that changes the card's step (column) or release (lane).
  - **New cards:** place them by position: the column gives the step, the lane gives the release.
  - Titles with double quotes come back in single-quoted attributes: parse both.
- After pushing, remember to ask whether they've changed the board (core principles §2b).
- If Miro isn't connected: suggest connecting it. Fallback: the HTML view, or a CSV of notes (Miro can paste spreadsheet cells as sticky notes).

## FigJam (via the Figma connector)

- Figma's MCP connector includes FigJam support. Its instructions require loading Figma's own skills before certain tools (e.g., a FigJam skill before using its file-editing tool, a diagram skill before generating diagrams). Follow them.
- For a full sticky-note map with lanes, use FigJam file editing (create a new FigJam file, then place stickies and shapes in the standard layout). Simple diagram generation is better suited to flows than to a grid of notes — use it only for a backbone-only view if file editing isn't available.
- To bring changes back: read the FigJam file's content with the connector's FigJam read tool, compare, and confirm changes with the person.
- If Figma isn't connected: suggest connecting it. Fallback: the HTML view.

## Mural

- If a Mural connector is available in this session, use it with the standard layout.
- If not: produce a CSV with one row per note (columns: `text`, `type` [activity/step/detail/user/frame/release], `activity`, `step`, `release`, `tags`, `x`, `y`) and explain how to import it into Mural. Check Mural's current help for CSV/spreadsheet import before giving exact steps — don't guess menu names. As a simpler fallback, people can paste text lines as sticky notes in many whiteboards.
- Fallback: the HTML view.

## Other tools

For any other whiteboard (Lucidspark, Whimsical, Microsoft Whiteboard…): check for a connector; otherwise offer the HTML view plus a CSV of notes in the format above.

## Layout coordinates (for tools that need x/y)

With note width W=200, height H=120, gap G=20, left margin for lane labels L=220:
- Step column i (0-based, across all activities): x = L + i × (W + G)
- Top band (frame, users): y = 0 to 2 × (H + G)
- Who row: y = 3 × (H + G); activities: y = 3 × (H + G) + 50; steps: y = activities + H + G
- Release lane r (0-based): starts at y = steps + (H + G) + r × lane_height, where lane_height = (max details any step has in any lane, at least 1) × (H + G) + 40; draw a line across at the lane's top with its label at x = 0
- Details: stacked within their lane and step column
