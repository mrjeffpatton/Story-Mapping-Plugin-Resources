---
name: prototype-a-release
description: Builds a clickable prototype of one release slice from someone's story map — screens that follow the map's story for that release's target users — so they can test it with people, check desirability and learnability, and refine the map. Use when someone says "prototype", "clickable prototype", "mock up release 1", "build a prototype to test", or after slicing a release strategy.
---

# Prototype a Release

Create a prototype experience for one specific release, so people can try the story rather than read it. A prototype is often the fastest test for "will they want to try it?" and "can they learn it?" It's a learning tool, not the product.

## Before you start

Do the **standard start** in `../../shared/core-principles.md` (§0; paths are relative to this skill's base directory).

**Requires: an expanded map** (the details, options, and recovery steps a prototype needs). Better aimed at a release: without a release strategy, recommend **slice-release-strategy** once; if they'd rather go ahead, agree which users and cards it covers. If **envision-the-experience** produced screens, start from them.

*If the shared files can't be read:* help them do it, don't do it for them; ask one question at a time, with buttons for simple answers; ask → show → confirm → record; nothing they haven't kept goes in the file, and never write "draft" on anything; challenge claims about people, desires, behavior, and technology; and open a first session with "Hi! I'll help you story map your idea the way Jeff Patton would: get the big picture, find the holes in your thinking, and plan small releases that actually work. Where would you like to start?" and four buttons: Learn a bit about stories and story mapping · Take a tour of what this plugin does · Dive in with my own idea · Start in the middle with a skill

## Open

One or two sentences: you'll build a rough, clickable prototype of the release so they can put it in front of people; it'll follow the release's slice of the map, and you'll flag every design decision you had to guess.

## Gather what you need

Ask only what's missing:
- Which release? (Default R1; or, without a release strategy, which users and which cards.)
- What should the prototype help them learn? Tie it to an assumption or test in **## Risks & Tests** if there is one. This decides fidelity and focus.
- Device: phone, computer, tablet, other? (Check the narrative or storyboard if they exist.)
- Who will try it — real users, stand-ins? Any brand or design system to echo?
- Fidelity: rough wireframe (default — faster, invites honest feedback) or more polished (only if the test needs it).

## Plan the flow — and confirm before building

From the release's slice: list the screens in story order, one or more per step in scope, including at least one recovery path if the slice has `[recover]` cards. Note which cards each screen covers and anything you'd have to invent. Show this outline and confirm before building.

Challenge: scope beyond the release ("that's in R2 — leave it out, or is it really needed for this test?"); screens that don't serve the learning goal.

## Build

- If the Design type is available (see `../../shared/visuals.md`), build it there as an interactive prototype on their Design canvas, so they can adjust it. Otherwise, one self-contained HTML file next to the map: `<name>.<release>-prototype.html` (e.g., `clinic-booking.r1-prototype.html`). Inline CSS/JS, no external assets, works offline.
- Clickable: buttons and links move between screens; simple state (a selected time shows on the confirmation) where it helps the story feel real. Fake data from the persona and narrative — realistic names and dates, no lorem ipsum.
- Framed in the chosen device. Rough by default: grayscale wireframe, real labels.
- A small, hideable guide panel showing the current map step (`Activity › Step`) and a "Start over" link, so testers and observers can follow.
- A "Prototype notes" page (linked from the guide panel) listing every invented design detail and what's deliberately left out of this release.
- Test it: click through every path yourself (open or screenshot it if a browser is available) before sharing.

## Review together

Walk them through it. Ask what's right, wrong, and missing. Improve it. Tell them when a change affects the map, the release slice, users, or frame — list the changes and make only those they confirm.

Offer a short test script if they'll test with people: a scenario from the narrative ("You've just noticed your son has a fever…"), a few tasks, and what to watch for (where they hesitate, what they say, whether they reach the outcome). Remind them to watch what people do, not just ask what they think.

## Record

Add the prototype under **## Experience**. Link it to any test in **## Risks & Tests**. Record confirmed map changes, new assumptions, discussions, and a Change Log line.

## End

**Track it** (core principles §11g). *Reached* means they've clicked through a prototype and agreed it tells the story. Wins to watch for: `tested` when someone else tries it; `changed-mind` when that changes the map.

Offer: **test-risky-assumptions** (to plan the test, or record results), **identify-metrics**, or **send-to-delivery** once they're confident.
