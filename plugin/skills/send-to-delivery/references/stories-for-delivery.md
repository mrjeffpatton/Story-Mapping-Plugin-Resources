# Getting Stories Ready for Delivery

Sources: Jeff Patton's Story Mapping Workshop Guide (sections 3, 9, 10), "The New Backlog," and *User Story Mapping* chapters 4, 11, 15–17.

## Keep the map during delivery

- The map is the release's big picture; the delivery tool holds the small stories being built now.
- Keep the map visible. Mark progress on it. Use it to plan iterations and the next release.
- Build left to right, top to bottom — across the backbone and down the priorities — so the product grows a little everywhere ("not a car without brakes"). Start with the walking skeleton (opening game).

## Stories get right-sized through conversation

- Ideas don't arrive as small, well-formed stories with acceptance criteria. They become that through lots of discussion. Big vague stories are just right for early conversations.
- "You don't need to get stories right the first time." Story discussions improve them.
- **Break down just in time** (the Asteroids lesson): don't split everything at once.
- Each small part a team builds and tests should take just a few days.
- Small stories rarely deliver value alone — value comes when many are built and released. But the team learns from everything it builds. So make them small.

## Story workshops (backlog refinement)

- A small balanced group of 3–5: someone who understands the users (product owner, UX, BA), someone who understands the code, someone who can test — sometimes called "the three amigos." Testers play a critical role.
- Talk & doc: sketch, use whiteboards and sticky notes; don't project the backlog tool on the wall.
- Speak in examples: obvious, typical, complicated, terrible-day, happy-day.
- Discuss and visualize how it works *before* writing acceptance criteria; then use acceptance criteria to confirm shared understanding.
- Talk about technical details; estimate — it confirms shared understanding and can change what you build.
- Split stories into the smallest testable parts possible.

## Splitting and thinning

**Play good-better-best:** describe a barely-sufficient version, then ask what would make it better, then what would make it fabulous.

**Gerard Meszaros's four buckets** — almost any story can be split into:
1. **Bare necessity** — the minimum for the feature to be demonstrable (not releasable). *A form with only necessary fields and no validation.*
2. **Capability & flexibility** — different ways to do the task; optional sub-tasks. *Optional fields, date lookups, input translation.*
3. **Safety** — what makes it safer for the user and the business. *Input validation, business rules like credit card checks.*
4. **Usability, performance, appeal** — easier, faster, more desirable to use. *Auto-completion, attractive visual design, shortcut keys.*

Write each thing the software could do on its own card; some become acceptance criteria, others smaller stories.

## Acceptance criteria

Three questions:
1. What will we check to confirm this story is done?
2. How will we demonstrate it at the sprint review?
3. How will we measure success when it's released?

Answer as simple bullets. Teams that use BDD can write Given / When / Then. (Jeff recommends Gojko Adzic's *Specification by Example* for going deeper.)

## Export formats

**Jira (CSV import or connector)** — common columns: `Summary`, `Issue Type` (Epic / Story), `Description`, `Parent` or `Epic Link` (depends on Jira version), `Labels` (e.g., `storymap`, `R1`), `Acceptance Criteria` (custom field or appended to description). Ask which fields their project uses; Jira's CSV importer lets them map columns.

**Generic spreadsheet/CSV** — `Release, Activity, Step, Story, User type, Description, Acceptance criteria, Measures, Assumptions, Order`. This works for most trackers' importers and as a standalone release backlog.

Use the parsed map (`python3 ../../shared/scripts/render_map.py <file> --json`) to pull activities, steps, cards, and tags reliably.
