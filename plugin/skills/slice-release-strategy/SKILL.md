---
name: slice-release-strategy
description: Helps someone slice their expanded story map into a release strategy — a series of smallest successful releases, each anchored to target users, outcomes, and metrics, often starting with a release to learn with early adopters ("nail it before you scale it") and growing from good enough to better to best. Use when someone says "release strategy", "slice the map", "MVP", "smallest successful release", "release plan", "what goes in release 1", "roadmap from the map", or "build to learn".
---

# Slice a Release Strategy

Step 5 on the story mapping path. Help the person slice their map into a series of small, successful releases. Each release focuses on a subset of users and problems; later releases grow the users and problems solved. The aim is releases that are smaller and more successful than they thought possible.

## Before you start

Do the **standard start** in `../../shared/core-principles.md` (§0; paths are relative to this skill's base directory). Also read `references/release-strategy.md`.

**Requires: Big Story, Users, Backbone, and an expanded map**, in that order. We slice *for* specific users and outcomes, across a *whole* story, choosing among *options*; without these, slicing becomes arguing about features. Don't skip.

*If the shared files can't be read:* help them do it, don't do it for them; ask one question at a time, with buttons for simple answers; ask → show → confirm → record; nothing they haven't kept goes in the file, and never write "draft" on anything; challenge claims about people, desires, behavior, and technology; and open a first session with "Hi! I'll help you story map your idea the way Jeff Patton would: get the big picture, find the holes in your thinking, and plan small releases that actually work. Where would you like to start?" and four buttons: Learn a bit about stories and story mapping · Take a tour of what this plugin does · Dive in with my own idea · Start in the middle with a skill

## Open

Open the release strategy in this order:

1. **Offer an explanation first**, with buttons: **Explain it first** · **I know it — let's go**. If they want it, use "The release strategy" in `../../shared/explanations.md` and `references/release-strategy.md`, presented as core principles §4b describes, with Jeff's release-slices picture right after the paragraph about slicing. The gist: a release strategy is a series of small releases, each to specific users and expected to change something specific for them. The first is often a release to learn with a few early adopters: nail it before you scale it. Later releases grow the users and problems solved, and move from good enough to better to best. Warn gently that the most common mistake is arguing over which features fit in release 1; we'll start from users and outcomes instead.
2. **Suggest the strategy, as a short list.** From the frame, users, map, assumptions, and confidence log, suggest two to four releases and show only each release's **name and target outcome**: *"Based on what we've talked about so far, here's the strategy I'd suggest:"* — e.g. "R1: Learn with five early-adopter parents — they book a same-week visit without calling." Put the list on the evidence board too, with a dashed outline until it's kept.
3. **Ask before slicing.** *"Want to adjust these first, or shall I go ahead and do a first pass at slicing the map into these releases? You'll review every card before anything is recorded."* Revise the list until they're happy with it, then slice only when they say go. If they'd rather slice together from scratch, throw the suggestions away and start at §1 below.

When Claude does the first pass, put each card into its release on the evidence board (moved cards get a dashed outline until they're kept). Then walk the releases one at a time with them using §2. The questions still apply; they just start from Claude's suggestions instead of a blank map.

If they use the term MVP, ask what they mean by it. Explain briefly that it has three common meanings (smallest successful release, next best test, and "crap, but it works"), and suggest saying **smallest successful release** or **release to learn** instead.

## 1. Learn or earn?

Ask how confident they are that the idea will work. Look at the assumptions list. If important assumptions about users, behavior, or value are untested, suggest the first release be a **release to learn**: a small release to a group of early-adopting **customer development partners**, iterated until it's successful — **nail it before you scale it** — and only then a **release to earn**. (If they haven't tested the riskiest assumptions at all, mention that cheaper tests may come before any software — **test-risky-assumptions** helps with that after the strategy is set.)

## 1b. How fast will this be built?

Ask, with buttons: **Claude will build it** · **A team will build it** · **Not sure yet**. Record the answer under **Decisions** (core principles §12 depends on it).

**When building is fast** (Claude builds it, or a small app that takes hours rather than months), traditional slices sized to what a team can build in a sprint matter much less. Slice by:
- **What you'll learn.** Each release answers a question: "Will he really catalog every record?", "Will family actually use the gift list?"
- **Real deadlines.** A holiday, a demo, a season, an event. R2 might exist because "the family shops in early December."

Say it in a line: *"Since building this will be quick, let's slice by what each release teaches you and by any real deadlines, not by how much fits in a sprint."* The outcome-anchored questions below still apply.

## 2. Slice the first release — anchored to an outcome

Work through these one question at a time (core principles §2c):

1. **Where will you play?** Which users (and which situations or jobs) does this release focus on? Who's deliberately *not* included? The sharper the focus, the smaller the release. To make a release smaller, pick fewer users or fewer problems. If they can't choose: *"If we could thrill just one of these, who would it be?"* If they still can't, put them in an order you doubt and ask what's wrong with it; people are better at correcting a list than making one.
2. **How will you win?** What will be better for those users than what they do today?
3. **Target outcome.** In a sentence or two, what benefit will these users get, and how will they do things differently? (If the answer is something only the company wants, like more sign-ups or time in the app, that's impact: ask what *they* get out of it.) Faster? Better? Something they couldn't do before? For a release to learn, the outcome is mostly about *learning* (what we'll find out), not adoption or growth.
4. **Metrics.** A few measures that would show they really are doing that — reuse measures already in **## Measures** where they fit. (Refine later in **identify-metrics**.)
5. **Impact.** Start from the epic canvas's Business Impact and tailor it to this release: "For this release, with these users, what part of that impact do you expect to see?" A release to learn usually has a small or learning-focused impact — say so rather than copying the canvas.
6. **Walk the map left to right.** For each step, ask: what do *these* users need here to reach *that* outcome? Choose from the details and good/better/best options. **Ruthlessly remove** everything they won't need for this release. Keep the question plain: is it **in or out**? Would we refuse to release without it? Must, should and could let everything creep back in.
7. **Split and thin.** For each card left in the slice: what's the minimum that lets the user succeed? What can wait? Good enough now; better and best later.
8. **Check the slice is whole.** It should let the target users get from the beginning of the story to the end and get value — no "car without brakes." Every activity in scope needs something. Gaps are holes to resolve.

**Everyone at once?** If release 1 goes to everyone, tell Jeff's big-bang story (`explanations.md`, "Why not release it to everyone at once?"): 2.65 million daily users, a big change built fast with AI, released to everyone, and people hated it. Then suggest a small first group. **If the idea is FUBU** (core principles §3), a first release to "us" is fine, but the next one must reach people who aren't like us.

Challenge throughout:
- **"Which feature is more important?"** Nobody can answer that yet. Go back up: which outcome, for which people, doing what? Once those are chosen, the features mostly choose themselves. Prioritize features last.
- "Will these users really be successful with just this?" "How do you know?"
- Scope creep: "Do *these* users need that, for *this* outcome?"
- Releases sized to capacity rather than to an outcome.
- Technology: "Can this really be built and run at this size? What's the riskiest technical part?"

Show the release compactly as its chain — **output** (the cards in the slice, under their steps) → **target outcome** → **metrics** → **impact** — with the target users above it, and confirm.

## 3. The releases after

Repeat for the next releases: grow the **users** served and the **problems** solved, and/or move from **good enough → better → best**. Two or three releases ahead is usually enough; the further out, the rougher. Each release gets its own target users, target outcome, metrics, and tailored impact.

## 4. Not here: how to build it

The release strategy decides what goes to people and what we expect to happen. *How* a team builds a release is a separate decision: the **development strategy** (**plan-development-strategy**), covering the walking skeleton, what to build and review first, and opening/mid/end game. If they start planning build order, note it and offer that skill after the release strategy is set. When Claude builds it, there's no formal development strategy; see core principles §12.

## 5. Articulate each release

For each release, confirm:
1. Description — a line on what's in it (the output)
2. Target users — who's in, who's out
3. Target outcome — how the target users will use it and benefit
4. Metrics — how we'll see the outcome
5. Impact — the business benefit expected from *this* release
6. Approach to release and to measuring outcomes after delivery (e.g., release to learn with 20 partner customers; interviews plus metrics)
7. Target date
8. Size or budget, where appropriate

Once a release is out, it also gets **What we learned** (written by *release-and-learn*): it shows under the release's metrics on the map and as a panel after Impact. When you come back to re-slice after a release, **start by reading it back**: *"Here's what R1 taught us."*

Ask whether they'd bet on each release being successful. Record what they're unsure about as assumptions.

## Record

- **## Releases:** a `### R1: <name> — build to learn|build to earn` block per release with Description, Target users, Target outcome, Metrics, Impact, Approach, Target date, Budget (see the file-format guide). Output isn't written separately — the view builds it from the description and the tagged cards.
- Release tags `[R1]`, `[R2]`… on the detail cards in **## Story Map** (a card's first release tag is the release it first appears in). Cards in no release stay untagged — that's fine; they're options for later.
- Seed metrics in **## Measures** if they named specific ones.
- Decisions (who's in and out, what was cut and why), assumptions, holes, Change Log.

Then show it (see `../../shared/visuals.md`): the web board (and their Miro board, if they use one), plus the HTML view with `--only releases` for each release's output → target outcome → metrics → impact. The slices show as lanes with their metrics beside them. Each slice has a twistie: once a release is out, offer to fold it away (**Close built releases** above the map), so the board stays readable. Offer **share-to-whiteboard** if they want to work on the slices with their team.

## End

**Track it** (core principles §11g). *Reached* means they've confirmed at least a first release with target users, an outcome and a metric. Wins to watch for: `made-smaller` when the first release shrinks; `dropped-idea` when something is cut for good.

**Ask the confidence question again.** A lot of decisions were just made, so this one matters (core principles §5b). Use buttons: **5 — completely** · **4** · **3** · **1–2 — not very**, or the bet. A fist-of-five in a group. Record it in **## Confidence Log**, and if it moved a lot, ask what changed. If it's 3 or below, offer **test-risky-assumptions** before anything gets built.

If most of what the releases rest on came from your suggestions, do the gentle check-in in core principles §2d now, before anything gets built.

Summarize the strategy in a few lines (one per release). Then, if it isn't settled yet, ask: *"Are you going to use Claude to build this?"* (core principles §12).

**If Claude will build it:** offer to build R1 one slice at a time, starting with a fast rough sketch they can react to. There are no tickets, no delivery tool, and no formal development strategy. Built cards get marked built, changes they ask for become cards added after build, and before each next slice, look again at what you learned.

**If a team will build it**, offer what's next for the first release:
- **plan-development-strategy** — decide what to build and review first: walking skeleton, risks and dependencies up front, opening/mid/end game.
- **test-risky-assumptions** — expose the riskiest assumptions behind the release and find the fastest way to test them.
- **prototype-a-release** — a clickable prototype of the release.
- **identify-metrics** — decide exactly what to measure and where.
- **send-to-delivery** — get the release's stories into Jira or another tool (or wait for the development strategy to send smaller parts in build order).
Mention that **envision-the-experience** can tell the story of just this release.

*Note: Jeff will add more to this skill over time. Stick to what's in this skill and its reference; don't import other authors' release-planning frameworks.*
