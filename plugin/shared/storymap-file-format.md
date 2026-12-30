# The Story Map File

Every skill reads and writes one Markdown file: the **story map file**. It's the master copy of the map and everything gathered around it. It lives on the person's own computer, where they can open and edit it in any text editor. A complete worked example is in `shared/examples/clinic-booking.storymap.md`.

## Where the file lives

- Name it `<short-name>.storymap.md` (e.g., `clinic-booking.storymap.md`), in a folder they choose.
- At the start of any skill, find the file:
  1. If they name or attach a file, use it.
  2. Otherwise, look in the connected folder(s) for `*.storymap.md`. If there's exactly one, confirm it's the right one. If several, ask which.
  3. If none exists, the skill creating the first content (usually *frame-the-story*, *map-todays-journey*, or *orientation-map*) creates it from `shared/templates/storymap-template.md`, after titling the evidence board (suggest a title; never "what should we call this story map?") and asking where to keep it.
- If you can't reach their computer (no connected folder), work in the workspace and send them the file at the end of each skill, telling them to keep it and bring it back next time.
- **Always re-read the file before writing.** They may have edited it by hand. Respect their edits; never overwrite them. If something they wrote breaks the format, ask before "fixing" it.
- Make targeted edits to the section you're working on. Don't rewrite the whole file.
- Update `updated:` in the front matter and add a line to the **Change Log** each time you record confirmed content.

## The suggestions file

Claude's suggestions that haven't been kept yet go in `<name>.draft.md` beside the map file. It uses the same format and holds only the sections being suggested. The visual view draws them with a dashed outline and never the word "draft" (`--draft`). Kept items move to the map file and are logged in **Claude's Suggestions**, then removed from this file. Delete the file when it's empty.

## Writing rules

- Only content they've **kept** goes in the file, meaning confirmed, or "keep your suggestions for now" (see core principles). Everything kept that came from Claude is logged in **Claude's Suggestions**.
- Use their words. Light tidying is fine; changing meaning is not.
- Every map card is a **short verb phrase**.
- Facts carry an ID (`F1`, `F2`, …) and their source. Assumptions carry an ID (`A1`, `A2`, …). Both are listed in **Assumptions & Evidence** (shown on the board as **Facts & assumptions**, facts first). An assumption is a potential fact: when one is confirmed, give it an F# and note "was A4". When a discussion (D#) is answered, mark it *done* with where the answer went ("→ F5", "→ Decisions 2026-12-01").
- Keep the headings and field labels below exactly — the visual view and whiteboard export depend on them.
- New sections are allowed: any other `## Heading` is shown in the visual view as a plain panel, in file order.
- **Empty sections stay.** Keep every heading from the template, even when empty: in what people see, an empty section shows its heading with "A discussion we still need to have" — or, if they skipped it, "A discussion we skipped — we'll have it later" with its D#. So when someone skips something, always add the matching discussion with its **Where**.

## Section order

```
# <Title> — Story Map
## Progress             (the progress map — core principles §11c)
## Source Material      (documents and notes they've shared)
## Big Story            (### Opportunity/Epic Canvas, ### Hypothesis or ### Problem Hypothesis, ### Solutions We've Considered)
## Users                (### one per user type / profile / persona)
## Other Context
## Today's Journey
## Story Map
## Releases
## Development Strategy
## Discussions We Still Need to Have
## Decisions
## Assumptions & Evidence
## Confidence Log
## Risks & Tests
## Measures
## Narrative
## Experience
## Delivery
## Build History
## Claude's Suggestions
## Where We Stopped      (only when they've taken a break — core principles §11b)
## Activity Log         (time and satisficing per step, for the person's usage dashboard — core principles §11e)
## Change Log
```

## Front matter

```markdown
---
title: Clinic Booking
type: storymap            # storymap | orientation
created: 2026-11-16
updated: 2026-11-17
---
```

## Source Material

```markdown
- **Idea notes** — `notes/clinic-booking-idea.docx` — Jeff's write-up of the idea: users, problems, early ideas (shared 2026-11-17)
- **Call log analysis** — https://… — booking call volumes by hour
```

Every skill checks these before asking questions.

## Big Story

Historically Jeff called it the opportunity canvas; going forward he calls it the epic canvas — the thing we use to frame the big story. Use the heading **Opportunity/Epic Canvas** (older files may say "Opportunity Canvas"; both are read).

```markdown
### Opportunity/Epic Canvas
- **Users & Customers:** **People who watch together** — members who mostly watch with other people
- **Problems:** …
- **Solutions Today:** …
- **Solution Idea:** …
- **What Will Users Do To Get Value?:** …
- **Adoption Strategy:** …
- **User Metrics:** …
- **Business Challenges:** …
- **Budget:** …
- **Business Impact:**
  - **Differentiator:** a differentiator over other streaming services, at least until they copy it
  - **More people watching together**
  - **Improved customer satisfaction**
  - **New customers:** some new customers who join for this capability
  [A4]

### Hypothesis
We believe
[busy parents at our clinics] has [trouble booking visits quickly by phone]:
If we build [phone booking with next-available slots]
They will [book online without calling, in under 2 minutes]
Resulting in [fewer front-desk calls and fewer visits lost to urgent care]
```

Canvas boxes follow the house style for filling in boxes (core principles §8): a short **bold title or phrase** first, then the description; several things become a real list (indented `  - ` lines under the field); an assumption reference covering the whole list goes on its own indented line below it.

### Starting with a problem

People can start with just a problem. Then only the **problem side** of the canvas is filled in (Users & Customers, Problems, Solutions Today, Business Challenges), and the board shows the solution side as one calm "Solutions come later" placeholder. Instead of the hypothesis, write the **problem hypothesis**, three bracketed parts:

```markdown
### Problem Hypothesis
We believe
[parents of young children at our clinics] can't [get a visit booked quickly by phone],
and if we solve it, it will result in [fewer visits lost to urgent care and fewer front-desk calls]
```

### More than one hypothesis

When two kinds of user have very different needs, split the hypothesis: one `###` each, with who it's for in the heading. The board shows them side by side under **HYPOTHESES**, each drawn the same way, with its name above it.

```markdown
### Hypothesis — Self-improvers
We believe
[product people learning what good looks like] have [no easy way to see where they stand]
If we build [a free, anonymous self-assessment]
They will [take it, try one or two recommendations, and come back]
Resulting in [a growing audience and evidence of value]

### Hypothesis — Coaches
We believe
[coaches and product leaders responsible for a group] have [no easy way to see where each person stands]
If we build [an organization version with invites and group averages]
They will [run a round, coach where the gaps are, and run another]
Resulting in [paying organizations]
```

"Coaches' Hypothesis" works too. Bullets in front of the lines are fine. Keep the square brackets in the file: the board takes them off.

When they choose a solution, fill in the solution side of the canvas and **replace** the problem hypothesis with the full five-line `### Hypothesis`: the same people, problem and impact, with the solution and outcome lines added in the middle.

### Solutions We've Considered

Possible solutions are small cards (explore-possible-solutions). Only the one they go forward with gets the full solution side of the canvas.

```markdown
### Solutions We've Considered
| Solution | Description | From | Size | Status | Who |
|---|---|---|---|---|---|
| Call-back with a slot | Leave your number; we call back with today's best open slot | on hold, re-dialing | Medium | chosen | you |
| Book online | Phone booking with next-available slots | on hold | Medium | [own board](clinic-booking--book-online.storymap.md) | you |
| Sick-visit block | Hold back an hour each day for same-day sick visits | no slots | Small | parked | Claude |
```

- **From:** the pain or step from today's journey it answers (optional).
- **Size:** Small, Medium or Large, in their language (Petit, Moyen, Grand).
- **Status:** `candidate`, `chosen` (exactly one), `parked`, or a link to the map file where it has its own board.
- **Who:** `you` or `Claude`. Claude's cards show with a dashed outline until they're kept.

**A second solution gets its own map file,** named `<name>--<solution>.storymap.md`: a copy carrying everything about the problem (the problem side of the canvas, the problem hypothesis, users, today's journey, facts, assumptions, discussions, and this table), with the new solution marked `chosen`, the solution side empty, and a `## Where We Stopped` note saying "New solution to explore: <name>. Start by framing the solution." Each file links to the other in its Status column.

The hypothesis is always these five lines, with the filled-in parts in square brackets. Whatever words they use between the user and the problem ("has", "have", "are", "keep running into") are kept exactly as written. The visual view colors them to match the canvas: user and problem light red, solution blue, outcome and impact green. Leave unknown canvas boxes out and add a discussion for each (`Where: Canvas: <box title>`); the view shows the box with its discussion label.

## Users

One `###` per user type, **most important first**: the order here is the order on every board. Claude's first guess puts proto-personas, then profiles, then types (within each, the ones that most need to succeed; organizations after people, then systems and agents). When people reorder them (on the web page, or by telling Claude), rewrite the sections in their order. The **Card** field decides how it's drawn. A type, its profile and its persona are the same user in rising detail, so each user type has **one** card: a profile replaces its type card, and a persona replaces its profile (and can step back down to a profile). Never keep a profile and a persona of the same type.

```markdown
### Front Desk Staff
- **Card:** type
- **Kind:** person
- **Description:** confirms and adjusts bookings; handles exceptions

### Patient Coordinator
- **Card:** profile
- **Kind:** person
- **Why different:** books for patients who can't book themselves, several a day
- **About:** works at a care home; no medical background
- **Behavior:** books 5–10 visits a week, mid-morning [F3]
- **Motivations:** pains — juggling calls; joys — every resident seen this week

### Dana — Busy Parent
- **Card:** persona
- **Kind:** person
- **Picture:** pictures/dana.jpg
- **Why different:** books for her kids, on a phone, under time pressure
- **About:** 38, two kids, works early shifts — proto-persona (hypothesis)
- **Behavior:** …
- **Motivations:** …

### Clinic Scheduling System
- **Card:** type
- **Kind:** system          # person | organization | system | agent
- **Droid:** sentinel       # optional: sentinel | scrapper | worrier | tinker
- **Description:** holds availability; sends reminders

### Security-first organization
- **Card:** profile              # type, profile or example
- **Kind:** organization
- **Figure:** building: mixed    # small | medium | large | mixed
- **Why different:** nothing may leave the building without someone's say-so
- **About:** any size; someone inside worries what an AI might share outside [A9]

### Riverside Clinics — Family clinic group
- **Card:** example              # one made-up organization, headed Name — Type
- **Kind:** organization
- **Figure:** building: medium   # small | medium | large
- **About:** six clinics, 90 people, one IT person who also fixes the printers [A11]
```

- **Organizations** (`Kind: organization`): a kind of organization whose constraints change what's needed. A `type` has a name and maybe a one-sentence Description; a `profile` has **About** only, no Behavior or Motivations; an `example` is one made-up organization, headed `Name — Type`, also with **About** only, and it replaces the profile. The label above the card says **Organization type**, **Organization profile** or **Example organization**, and the picture is a building (outlined for a type, with a shaded side for a profile, in color with its name on a sign for an example). Never put one after the `—` on an activity (people and systems do the work); tag the cards that exist because of it: `[for: Security-first organization]`.
- **Works at:** optional, on a person's card: the organization type they belong to. Shown in About.
- **Card:** `type` (name + description), `profile` (type at the top; a 2×2 below — Picture upper left, About upper right, Behavior lower left, Motivations lower right), or `persona` (heading `Name — Type`, name and user type at the top, same 2×2). Older files that use **Activities/Jobs** and **Pains/Rewards/Motivations** still work: they're read as Behavior and Motivations.
- **Picture:** optional path (relative to the map file) or URL to an image they chose. Without one, profiles and personas get a drawn picture in the plugin's house art style (`shared/art-style.md`), and systems/agents a robot.
- **Droid:** for systems and agents, which of the plugin's original droids to draw (see understand-users). Optional; the view picks one if omitted.
- Older labels (General, Behaviors, Motivations, Type, Persona) still work.

## Other Context

```markdown
- **Product principles:** never make a parent feel judged for booking
- **Constraints:** must use the existing scheduling system's availability feed [A6]
- **Dependencies:** …
```

## Today's Journey and Story Map

Both use the same shape:

```markdown
## Story Map
Begins: Dana decides her son should see a doctor · Ends: she arrives knowing what to expect
Goal level: functional

### Activity: Book a visit — Dana, Grandparent Helper
#### Step: Choose the child and reason
- Pick the child from saved profiles [R1] [good]
- Describe symptoms in own words [R2] [better]
- No reason fits — leave a note for the nurse [recover] [R1]
#### Step: Pick a time
- See next available slots [R1] [M1]
```

- **Who does an activity:** after the dash, the user's name as it appears in **## Users**. When several kinds of user do the same activity, list them all, separated by commas (`— Dana, Grandparent Helper`). The map shows their cards side by side above the activity.

The name after `—` on an activity is **who** does it: a user type, persona name, or system as named in **## Users**.

Tags on detail lines:

| Tag | Meaning |
|---|---|
| `[R1]`, `[R2]` … | in that release (first release tag = the release it first appears in) |
| `[good]` `[better]` `[best]` | good-better-best option level |
| `[recover]` | a step for recovering when something goes wrong |
| `[A3]` | depends on assumption A3 |
| `[M2]` | instrumented by measure M2 |
| `[D3]` | depends on discussion D3 (a gap or question still to be talked through) |
| `[built 2026-11-26 12:10]` | built and working, with the date and time. Shown as "✓ Built Nov 26 · 12:10" at the bottom of the card |
| `[added]` or `[added 2026-11-27]` | added after a build, from what people asked for once they used it |
| `[learned]` | a change made because of what real people did with a release (*release-and-learn*). Lives in that release's slice, drawn in the learned color; the lane counts them as "changes from learning" |
| `[S4]` | came from Claude's suggestion S4 (see **Claude's Suggestions**). Never shown on the board |
| `[for: Invited Participant]` | who the card is for (or most relevant to), by the user's name in **## Users**; several: `[for: Coach, Product Leader]`. Drawn as a small name label with the user's figure. No `for` tag means everyone. A tag never changes the card's words |

### The back of the card

What's behind a card goes on its **back**: indented lines under the card, so the back travels with the card when it moves. Each line starts with its section:

```markdown
- See next available slots [R1] [M1]
  - why: parents want a slot before work [F1]
  - looks like: screens/slots.png
  - build: availability comes from the scheduling feed [A6]
  - risk: what if two parents book the same slot? [D2]
  - sketch: sketches/slots-whiteboard.jpg
  - learned: partner families wanted the earliest slot first (Dec 12)
  - note: the front desk calls this "the grid"
  - claude (2026-12-15): Dana's team assumed slots refresh live; nobody has checked
  - ticket: CLIN-42 https://…
```

- Sections: `why`, `looks like`, `build`, `risk` (or `question`), `sketch`, `metrics` (rarely needed: `[M#]` tags already show there), `learned`, `note`, `claude (<date>)` for Claude's notes, `ticket`. Several lines of one kind are fine. The board shows the card's tags on the back too, with their full text.
- **Who wrote it:** Claude writes only `claude (<date>)` lines unasked; the rest are the person's, or Claude's suggestions they kept (logged in **Claude's Suggestions** as usual). The usage snapshot counts the two apart (core principles §11h).
- Edits on the back made on the web board come back like any board change (§8b).
- Older files have no backs; that's fine.

The order of the detail lines under a step is the order on the board, top to bottom. When people drag a card up or down a column on the web page, rewrite the lines in their order.

In **Today's Journey**, detail lines start with `pain:`, `joy:`, `question:`, `context:`, `workaround:`, or `idea:` instead of release tags. An orientation map (`type: orientation`) uses `## Story Map` at `Goal level: summary`.

## Releases

```markdown
### R1: Nail it at Riverside — build to learn
- **Description:** a first booking flow for partner families at one clinic
- **Target users:** busy parents at Riverside booking routine sick visits (not: specialists, newborn checkups)
- **Target outcome:** partner families book routine visits on their phones without calling, and tell us what's missing
- **Metrics:** M1, M3
- **Impact:** fewer booking calls at Riverside — enough to decide whether to roll out
- **Approach:** release to 30 customer development partner families; weekly interviews
- **Target date:** end of Q1
- **Budget:** one team, one quarter
```

- **Output** isn't written here: the view builds it from the description and the cards tagged with this release.
- **Metrics** can be measure IDs from **## Measures** or short phrases.
- **Impact** starts from the canvas's Business Impact, tailored to this release.
- Before a release goes out, *release-and-learn* may add `Readiness:` — a grade for each activity, left to right, with the date (`2027-01-14 — Find a time A · Book it B · Fix a mistake D`).
- Once a release is out, *release-and-learn* adds `Released`, `Results`, `How it felt`, `Surprises`, **`What we learned`** and `Decision`. What we learned is two or three lines; the board shows it under the release's metrics on the map and as a panel after Impact in the release strategy. The count of changes from learning comes from the `[learned]` cards in the slice.

## Development Strategy

One `###` per release that has one. Under it, the plan, then one `####` per card in the release (using the card's text), with its opening/mid/end parts:

```markdown
### R1 — development strategy
- **Walking skeleton:** pick a child → see three fixed slots → confirm → get a text, end to end with fake data
- **Front-load risks:** live availability from the scheduling feed [A6]
- **Dependencies:** scheduling feed test access before any real-availability work
- **Review points:** after the skeleton; after mid game with two partner families

#### See next available slots
- opening: show three hard-coded slots
- mid: real availability from the feed [needs: feed access]
- end: loading and empty states; tidy layout
#### Fix a wrong booking
- mid: front desk can cancel and rebook
- end: clearer error messages
```

A card with no `opening:` line isn't played until mid game. Ideally no card has only an `end:` line — end game is for refining what's already built.

## Discussions We Still Need to Have

Anything skipped, or needing more information, goes here — not as "open questions." See the core principles.

```markdown
| ID | Discussion | Why it matters | Where | Raised in | Status |
|---|---|---|---|---|---|
| D1 | How do parents book visits today? | the solution should beat what they do now | Today's Journey | frame-the-story | skipped — later |
| D2 | What's this worth to us? | sets the budget before estimating | Canvas: Budget | frame-the-story | skipped — later |
| D3 | Will parents trust online advice? | decides whether triage is in R1 | Story Map: Choose the child and reason | expand-the-map | still to have |
| D4 | What happens when two parents book the same slot? | a hole in the booking story | Story Map: Pick a time | envision-the-experience | done → Decisions 2026-11-18 |
```

- **Where** links the discussion to the placeholder it fills: a section name (`Today's Journey`, `Narrative`), `Canvas: <box title>`, `User: <name>`, `Story Map: <step>`, or `Release R1: <field>` (e.g., `Release R1: Impact`).
- **Status:** `still to have`, `skipped — later`, or `done → <where the result went>`.
- Cards that depend on a discussion carry its tag, e.g. `[D3]`.

## Decisions

```markdown
| Date | Decision | Why | Who |
|---|---|---|---|
| 2026-11-17 | R1 is Riverside only | smallest group of real users we can reach quickly | product team |
```

## Assumptions & Evidence

```markdown
| ID | Claim | About | Fact or assumption | Evidence / source | Confidence | Cost if wrong | Status |
|---|---|---|---|---|---|---|---|
| A6 | The availability feed is real-time | technology | assumption | vendor sales deck | low | high | testing |
| F1 | Most bookings happen 7–9am | behavior | fact | call logs Q3 | — | — | — |
```

## Confidence Log

Light confidence checks along the way (see core principles):

```markdown
| Date | Step | Confidence (1–5) | Bet | Why | Who |
|---|---|---|---|---|---|
| 2026-11-17 | after framing | 4 | lunch | parents complain about holds constantly | Jeff |
| 2026-11-18 | after expanding | 2–4 (spread) | — | unsure parents will trust online advice | team |
```

## Risks & Tests

A `### Confidence check — <date> — <level>` block records the five questions (1–5): **Problem**, **Want to try**, **Easy to learn**, **Can build**, **Keep using**, with any spread or reason in brackets. Keep one block per check, so changes show over time. Each test is a `### T#: <question> — tests A#` block.

```markdown
### Confidence check — 2026-11-18 — R1
- **Problem:** 4
- **Want to try:** 3 (spread 2–4)
- **Easy to learn:** 4
- **Can build:** 2 (the availability feed)
- **Keep using:** 3

### T1: Is the availability feed real-time? — tests A6
- **Test:** Feed timing spike
- **Risk:** Can build it
- **Confidence (1–5):** can build it 2
- **What we need to learn:** whether slots shown match the schedule within a minute
- **Fastest way to learn:** two-day technical experiment against the vendor's test environment
- **Decision rule:** if not real-time, R1 shows "request a time" instead of live slots
- **Result:** (pending)
```

- **Test** is the test card's name. **What we'll do** (or **Fastest way to learn**) describes it.
- **Risk** names which of the five questions the test answers. Use Understand users, Want to try it, Easy to learn, Can build it, or Keep using it. It puts the test on the right row of the Risks & next best tests panel.
- In a confidence check, a score of 3 or below with no test yet shows up as a row still to be talked through.

## Measures

```markdown
| ID | Metric | Kind | Direction | Target | One that matters | Proxy for | Capture | Where in map |
|---|---|---|---|---|---|---|---|---|
| M1 | Share of partner families' bookings made online | use | increase a lot | — | ✓ | | instrumented: booking_confirmed(channel) | Book a visit › Pick a time |
| M2 | Parents who say "that was easy" when asked | effectiveness | increase | — | | | spot check: 5 calls a week | Book a visit |
```

- **Direction** (increase, decrease, hold steady, with any modifier) is enough. **Target** is optional; leave "—" when they don't want one.
- **Capture** starts with *instrumented*, *observed*, or *spot check*.
- **Proxy for** names what they really want to know, when this metric stands in for it.
- Old files with `Measure`, `How captured` and only a `Target` column still work.

## Progress

The progress map (core principles §11c): a hub (framing, split into problem and solution; Explore possible solutions above it; users and today's journey below it), then the line from Map the solution to Release and learn. One row per step, plus a `Now:` line. Older files with a single `Frame your idea` row still work: it counts for both halves. Status is `not yet` (not started), `started` (also written `open` or `satisficed`: begun, more to do), or `done` (mostly done). A step they satisficed is `started`, never `done`.

```markdown
## Progress
| Step | Status | Note |
|---|---|---|
| Get some context | done | idea notes shared |
| Frame the problem | done | |
| Frame the solution | done | budget talk skipped |
| Dig deeper on users | satisficed | Triage Assistant: decide later |
| Explore possible solutions | done | kept the original idea |
| Map the solution | done | |
| Expand the map | done | |
| Create your release strategy | open | R2 cost not discussed |
| Development strategy & build | open | R1: 4 of 10 built |
| Release and learn | not yet | |
| Map your users' journey today | done | done before mapping |
| Envision your solution | open | R1 comic + screens; not shown to families yet |
| Identify metrics | open | M1–M3; spot checks not planned |
| Test confidence & find your next best test | open | T1 feed spike not run |

Now: Development strategy & build
```

If the section is missing, the script works out a best guess from what's in the file, and Claude writes the real section at the end of the next skill.

## Where We Stopped

Only when they take a break (core principles §11b). One short note, replaced each time:

```markdown
## Where We Stopped
- **When:** 2026-11-28 18:00
- **Step:** expanding the map — done through "Pick a time"
- **Next:** finish expanding, then tell the narrative
- **Waiting:** D2, D3
```

## Activity Log

One line per event, with a real time from the system clock (core principles §11e). Steps use the progress map's names. Nothing about the idea goes here. `tracker.py` and `usage_note.py` turn it into minutes and satisfice counts (a gap over 30 minutes is a break).

```markdown
## Activity Log
- 2026-12-01 10:31 · Frame the problem · start
- 2026-12-01 10:36 · Frame the problem · exchange
- 2026-12-01 10:52 · Frame the problem · satisficed
- 2026-12-01 10:53 · Dig deeper on users · start
- 2026-12-01 11:40 · Dig deeper on users · end of session
- 2026-12-02 09:05 · Map the solution · board changes
```

## Narrative · Experience · Delivery · Build History · Claude's Suggestions · Change Log

- **Narrative:** the story text, or a link to `<name>.narrative.md`.
- **Experience:** (shown on the board as **Envision the experience**) `- **Board:** <what they chose: web page, Miro…>` (an older `Claude Whiteboard` switches to `web page`, core principles §5) and `- **Evidence board:** <link>` first; `- **Web board:** <link>` when the HTML board is published as an artifact that saves people's changes (core principles §8b). Then links to the comic, screens, storyboard, prototype, and any Miro, FigJam or Mural boards. Add `[needs refresh]` to any of them that a later change has made out of date (the board shows "Needs a refresh"). Two housekeeping lines for usage counting (core principles §11h) also live here and are never shown on the board: `- **Counting note shown:** <version>` and, if they asked not to be counted, `- **Usage counting:** off`. Board preferences live here too, also not shown: `- **Pace:** get-going` or `think-it-through` (core principles §3), `- **Closed slices:** R1, R2` and `- **Map view:** orientation` (`visuals.md`).
- **Delivery:** what was sent where and when (when a team builds it).
- **Build History:** one `###` per slice or release that went live, newest at the top, with what it included. Used when Claude builds it (core principles §12):

```markdown
### 2026-11-26 12:10 — R1 Know what I own
- Scan, photo, type or search; pressing help
- Collection grid with genre/era filters
### 2026-11-27 00:30 — Fix: "None of these match mine"
- Changed after Pete tried it on a 70s pressing
```

- **Claude's Suggestions:** everything Claude suggested that they kept, so they can review it any time (core principles §2d):

```markdown
| ID | Suggestion | Where | Date | Status |
|---|---|---|---|---|
| S1 | Busy parents book early in the morning | User: Busy Parent | 2026-11-17 | kept for now |
| S2 | Fix a wrong booking (recover) | Story Map: Review today's online bookings | 2026-11-17 | reviewed — kept |
```

Status is one of *kept for now*, *reviewed — kept*, *changed*, *thrown away*, or *decide later*.
- **Change Log:** `- 2026-11-17 — Sliced R1 and R2 (slice-release-strategy)`.

## Section ownership

| Section | Written by |
|---|---|
| Progress | every skill, at its end (core principles §11c) |
| Source Material | any skill, when they share something |
| Big Story | frame-the-story |
| Users | understand-users |
| Other Context | any skill, when they state a principle, constraint, or dependency |
| Today's Journey | map-todays-journey |
| Story Map — activities and steps | build-the-backbone (orientation-map for orientation files) |
| Story Map — details | expand-the-map |
| Releases; release tags | slice-release-strategy |
| Development Strategy | plan-development-strategy |
| Discussions We Still Need to Have; Decisions | every skill |
| Assumptions & Evidence | every skill; test-risky-assumptions updates status |
| Confidence Log | every skill (light checks) |
| Risks & Tests | test-risky-assumptions |
| Measures; measure tags | identify-metrics |
| Narrative | envision-the-experience |
| Experience | envision-the-experience, prototype-a-release, share-to-whiteboard |
| Delivery | send-to-delivery |
| Build History; `[built]` and `[added]` tags | whoever builds it with Claude (core principles §12) |
| Claude's Suggestions | every skill, when Claude's suggestions are kept or reviewed |
| Activity Log | every skill, as it goes (core principles §11e) |
| Change Log | every skill |

## The visual view

`shared/scripts/render_map.py` turns the file into a self-contained HTML page in the house style (see `visuals.md`). It draws:
- the epic canvas as a canvas, and the colored hypothesis
- the user cards
- the map as index cards with release lanes, built status and a color key
- the release strategy (output → target outcome → metrics → impact) and development strategies
- what we've built, risks and next best tests, measures
- panels for discussions, decisions, facts & assumptions and Claude's suggestions
- a legend saying what each letter (F, A, D, M, T, R) means and where to find them all
- on the web page: drag cards between release lanes, edit cards, add cards, and a "Send changes to Claude" button (core principles §8b)

```bash
python3 <plugin>/shared/scripts/render_map.py path/to/name.storymap.md          # writes name.storymap.html beside it
python3 <plugin>/shared/scripts/render_map.py path/to/name.storymap.md --json   # parsed structure, for exports
```

Offer to regenerate it whenever the map changes. The Markdown file stays the master copy.
