---
name: plan-development-strategy
description: Helps someone (or a team) plan a development strategy for one release of their story map — decompose the release's cards into smaller buildable parts, find the walking skeleton, front-load risky and dependent work, and lay out opening, mid, and end game so they finish more predictably. Use when someone says "development strategy", "walking skeleton", "what should we build first", "opening game", "plan the build", "break the release down", "sequence the work", or after slicing a release strategy.
---

# Plan a Development Strategy

A **release strategy** decides what goes to people and what we expect to happen. A **development strategy** decides, for one release, what we build and review first, so the team finishes more predictably and releases the best thing it can in the time it has.

Take one release from the map and break its cards into smaller buildable parts — the rocks breaking into smaller rocks, but only for the release you're about to build (the Asteroids lesson). Then sequence them like a painter: sketch the whole thing first, then build it up in layers (Jeff's Mona Lisa).

## Before you start

Do the **standard start** in `../../shared/core-principles.md` (§0; paths are relative to this skill's base directory). Also read `references/development-strategy.md`.

**Requires: a release strategy.** We plan development for one specific release, so we need to know what's in it and the outcome it targets.

*If the shared files can't be read:* help them do it, don't do it for them; ask one question at a time, with buttons for simple answers; ask → show → confirm → record; nothing they haven't kept goes in the file, and never write "draft" on anything; challenge claims about people, desires, behavior, and technology; and open a first session with "Hi! I'll help you story map your idea the way Jeff Patton would: get the big picture, find the holes in your thinking, and plan small releases that actually work. Where would you like to start?" and four buttons: Learn a bit about stories and story mapping · Take a tour of what this plugin does · Dive in with my own idea · Start in the middle with a skill

## Open

One or two sentences: you'll take one release and decide together what to build and look at first, so they can see it working early, deal with the scary parts early, and finish predictably. It's for organizations building software a piece at a time. It's especially useful with the people who'll build it; if it's a group, make sure engineering is in the room.

**Offer to explain first** (core principles §2): **Explain it first** · **I know it — let's go**. Use "The development strategy" in `../../shared/explanations.md`. Jeff explains it with the Mona Lisa: sketch the whole picture, then add color and form, then refine. In chess terms, that's the opening game, the mid game, and the end game. Show Jeff's Mona Lisa illustration if it's in `../../shared/images/`.

**If Claude is building it** (core principles §12), say there's not much need for a formal development strategy, but still work like a painter. Offer: *"Let me build this release as fast as I can as a rough sketch. Then tell me what you think, and I'll fill in the details and refine it."* Stop here unless they want the full plan anyway.

Otherwise ask which release (default R1), and read back its target users, target outcome, and the cards in its slice.

## 1. Find the risks and the dependencies

Ask one question at a time (core principles §2c):
- **What's risky?** What are we least sure we can build, integrate, or make perform? What are we least sure users will understand or accept? Look at assumptions tagged on the release's cards (especially technology).
- **What depends on what?** What has to exist before other work can start — access to outside systems, data, accounts, infrastructure, a decision from someone? (Like connecting Claude to outside resources before starting a big job.)
- **What don't we know yet?** Finding something out is work too, and it takes time. Offer to put the big ones on the plan beside the features, so the plan shows its real size and learning counts as progress.

Challenge optimism: "Has anyone connected to that system before? How do you know it'll take a day?" Record risks and dependencies; unconfirmed claims become assumptions.

## 2. Find the walking skeleton

The **walking skeleton** is the thinnest end-to-end version of the release: it lets the builders see it working and know all the parts connect. It's the painter's rough sketch of the whole canvas, or an author's rough first draft. It's a development slice, **not a release** — nobody outside the team uses it.

Walk the release's slice left to right and ask, for each step: what's the least we could build here to get from the beginning of the story to the end? Hard-coded data, fake screens, and manual steps behind the scenes are fine. Include the risky and dependent parts if at all possible — that's where the skeleton earns its keep. Show the skeleton as one line, left to right, and confirm.

## 3. Break each card into opening, mid, and end game

For each card in the release, ask what it looks like at three levels:
- **Opening game** — the least we can build to see it work. (Usually what's in the walking skeleton.)
- **Mid game** — fuller, more complete features; real data; the variations and recovery paths that matter.
- **End game** — refine and polish: performance, edge cases, visual polish, messages, help.

Some cards won't be played until mid game — that's fine. **Ideally no new cards are played in end game** — only refinements to things already built. If a plan puts a card's first appearance in end game, flag it and ask whether it should move earlier or out of the release. That's how they can be confident they're releasing the best thing they can, in time.

Keep it at a useful size: small, buildable parts, but not a task list. Remind them that the details will change as they build and learn — that's the point of iterating.

## 4. Review points

Agree where they'll stop and look at the whole thing working — at least after the skeleton and after mid game — and with whom (the team, stakeholders, a few customer development partners). Each review is a chance to adjust the plan; "it's not iterating if you do it only once." Two things make reviews go better (see *Looking at what you built* in the reference): the people who built it look first, on their own; and "did we build what we agreed?" gets answered before "now that we see it, what would we change?"

**Leave room for what you'll learn.** Ask what's set aside for changes. If the answer is nothing, the plan assumes they'll be right the first time, and they won't be. If there's a deadline, treat the estimate as a **budget**: at each review, compare how much is spent with how much is built, while there's still time to do something about it.

## Show and confirm

Show the plan compactly — the walking skeleton line, risks and dependencies up front, then a small table of cards × opening/mid/end — and confirm. Then show it (see `../../shared/visuals.md`): the HTML view with `--only dev`, and the development strategy area on their Miro board, if they use one.

## Record

Write to **## Development Strategy** a `### R1 — development strategy` block: Walking skeleton, Front-load risks, Dependencies, Review points; then one `#### <card>` per card with `opening:`, `mid:`, `end:` lines (see the file-format guide). Add new assumptions, decisions (e.g., "feed integration first"), discussions, and a Change Log line. Don't change the release strategy here — if decomposing reveals the release is too big, say so and offer to revisit **slice-release-strategy**.

## End

**Track it** (core principles §11g). *Reached* means they've confirmed the walking skeleton and what comes first. Wins to watch for: `found-hole` when a risk or dependency turns up; `made-smaller` when the opening gets thinner.

Summarize the skeleton and the order of attack. Offer: **send-to-delivery** (send the parts in build order), **test-risky-assumptions** (for risks a quick experiment could settle before building), or **prototype-a-release**. Once it's built and in real users' hands: **release-and-learn**.

*Jeff will add more to this skill. Keep to this intent: decompose one release just in time, skeleton first, risks and dependencies first, then build up in layers — no new cards in end game.*
