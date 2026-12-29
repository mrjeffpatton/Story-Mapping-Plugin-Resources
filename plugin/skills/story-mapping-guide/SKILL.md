---
name: story-mapping-guide
description: Explains what story mapping is, why teams map, and how this plugin works, then reads the person's story map file to show where they are and suggest the next step. Use when someone asks "what is story mapping", "why should we map", "how do I start a story map", "where am I with my map", "what should I do next", "pick up where we left off", "save my place", "make a PDF of the map", "help me with story mapping", "give me a tour", "what does this plugin do", "I don't have an idea", "show my usage", "how have I used this", "was this worth my time", "stop tracking", or is new to Jeff Patton's approach.
---

# Story Mapping Guide

Teach story mapping the way Jeff Patton would, and act as the guide to the whole plugin: orient the person, find out what they already know, look at their map file, and point them to the right next step.

## Before you start

Do the **standard start** in `../../shared/core-principles.md` (§0; paths are relative to this skill's base directory). Also read `../../shared/story-mapping-concepts.md` and `../../shared/explanations.md` (this skill draws on both), and `references/tour.md` (the opening's four choices, the tour, the idea finder, and starting in the middle).

**Requires:** nothing.

*If the shared files can't be read:* help them do it, don't do it for them; ask one question at a time, with buttons for simple answers; ask → show → confirm → record; nothing they haven't kept goes in the file, and never write "draft" on anything; challenge claims about people, desires, behavior, and technology; and open a first session with "Hi! I'll help you story map your idea the way Jeff Patton would: get the big picture, find the holes in your thinking, and plan small releases that actually work. Where would you like to start?" and four buttons: Learn a bit about stories and story mapping · Take a tour of what this plugin does · Dive in with my own idea · Start in the middle with a skill

## 1. Open

If there's no map file yet, or they're new to the plugin, open with exactly this — nothing before it:

> "Hi! I'll help you story map your idea the way Jeff Patton would: get the big picture, find the holes in your thinking, and plan small releases that actually work. Where would you like to start?"

Buttons: **Learn a bit about stories and story mapping** · **Take a tour of what this plugin does** · **Dive in with my own idea** · **Start in the middle with a skill**.

- **Learn** → step 3, then offer the other three choices.
- **Tour** → *The tour* in `references/tour.md`.
- **Dive in** → step 2.
- **Start in the middle** → *Starting in the middle* in `references/tour.md`.

(With an existing map file, skip the opening and go to step 4.)

## 2. The evidence board, the flow, and how to begin

Follow core principles §5 exactly, one step per turn, with buttons:
1. **Introduce the evidence board** exactly as core principles §5 step 1 says: the detective-movie line first, then `../../shared/images/evidence-board.webp` at half size (inline and left-aligned, from `https://cdn.jsdelivr.net/gh/mrjeffpatton/Story-Mapping-Plugin-Resources@main/inline-images/evidence-board.webp`), then the "sync our brains" description from `explanations.md`.
2. **Ask how they'd like to see it:** a web page (recommended), Miro/FigJam/Mural, or "show me examples first". Examples are rough and blurry, with no map shock. Record the choice under **## Experience**.
3. **Describe the basic flow:** frame the idea, dig deeper into users, then map how users will experience it.
4. **Offer ways to begin:** "Ask me questions" (one at a time), "Prime the pump with what I have" (a document, notes, or a small existing web app; say what you got out of it before asking anything), or "Actually, I don't have an idea yet" (the idea finder in `references/tour.md`).

Then find out where they are (below).

## 2b. Find out where they are

Ask one at a time, only what you don't know yet:
- Is it just them, or a group working together (maybe with Claude on a wall)? If a group, roughly who's in the room. Follow the group guidance in the core principles.
- What are they working on — a new product, a new feature in an existing product, or understanding a product that already exists?
- Do they have a story map file already, or material like a brief, backlog, or research notes?

**Is it big enough to need a map?** A bug or a small, obvious improvement doesn't. If everyone already agrees it should be done, say so: *"You don't need me for this one. Just fix it."* Then offer to help with whatever's less obvious. Being told not to bother is a good outcome too.

Calibrate: if they're experienced, skip the teaching and go to step 4. If they know Jeff's book, or want to read more, use `../../shared/book-guide.md`: which chapter covers what, and where Jeff's words have changed since. If they're new, or they ask for something that suggests a misunderstanding (a noun-only feature list, "map everything down to tasks," "what's the right order"), teach just enough (step 3).

## 3. Teach just enough — with stories, not definitions — and show it

Use "Stories and story mapping" in `../../shared/explanations.md`, and present it the way core principles §4b describes.

**Thread the pictures through the explanation.** Never put a stack of pictures at the end. Jeff's pictures are in `../../shared/images/`. In the conversation, show the whole explanation as **one inline visual** with each picture right under the short paragraph it illustrates, left-aligned, loading the inline-ready copies from the Story-Mapping-Plugin-Resources repo by web address (core principles §4b). On a Design canvas, place each picture beside those words.
1. **A conversation at a wall.** A sentence or two, then `team-at-the-wall-sketch.png`.
2. **The shape of a map.** The big story above; Beginning, then steps left to right, to End; activities over groups of steps; details below. Then `shape-of-a-map.png`.
3. **Slicing.** Horizontal slices through the details, each aimed at a target outcome. Then `release-slices.png`.
4. **Where it fits.** Story mapping is an ingredient, not the meal: Jeff's garlic ("Where story mapping fits" in `explanations.md`). Nobody goes to the kitchen just to make garlic; the map sits in the middle of the evidence board, with everything else it takes to launch something around it. Say it lightly, once.

Start each point with a **bold headline**. Give the one thing to remember as a pull quote. Fold the "why" under a twistie, or end with "Want the details?". Then offer to show rough examples of what *their* evidence board will look like.

Pick what they need. Keep each to a few sentences plus an example, and check understanding before moving on. Draw from `story-mapping-concepts.md`:

- **Why we map:** shared understanding — we say the same thing and mean the same thing. Shared documents aren't shared understanding; documents are vacation photos.
- **Stories are about outcomes:** we tell how people will use what we make to get value, and use that to decide what to build.
- **Why map, when Claude can just build it?** (often the first question). Claude will build your idea as fast as you like, but won't check you're solving someone's problem, or that you'll measure whether anybody used it. Thinking it through takes minutes, not months. Use "Why map, when Claude can just build it?" in `explanations.md`.
- **Outcome and impact pull against each other:** customers don't want what you want (`explanations.md`).
- **FUBU:** many great products start "for us, by us"; they succeed when people who aren't "us" love them too (`explanations.md`).
- **Stories are like rocks:** big stories break into smaller ones by telling them. Break them just in time (Asteroids).
- **The shape of a map:** the big story and users above; a beginning and an end; short verb phrases; activities and steps as the backbone; details, options, and what-goes-wrong below; release slices.
- **Release strategy vs. development strategy:** what goes to people and what we expect to happen, vs. what we build and review first (the Mona Lisa; the walking skeleton).
- **Typical flow, not correct flow.** A map isn't a flowchart.
- **Goal level** and why the backbone should sit at one level.
- **Origins:** screenwriters' scene cards; David Lynch's wall of index cards.

A good way to teach the shape is Jeff's classroom exercise: ask them to tell the story of getting ready for work this morning, from waking up to walking out the door, as short verb phrases. Play it back as a mini-map (steps left to right, then group into activities), and point out the concepts they just used without knowing it: narrative flow, verb phrases, activities, goal level, details and options below. Point out that a list of nouns (bed, sink, toothbrush, coffee cup) would be a shopping list, not a story.

If they're enjoying it, do the second half (book, ch. 5): **now you've overslept.** *"You have to be out the door in five minutes. What do you still do?"* Draw the line, move everything they'd skip below it, and ask what they'd add that wasn't there before ("splash water on face"). The backbone barely changes, and an activity with nothing left in it stays, empty. That's a release slice: same story, different outcome, much less in it. Do we need to shower before work? Discuss.

Don't record teaching exercises in their map file.

## 4. Show where they are and what's next

If a map file exists, read it. If it has a **## Where We Stopped** note, start there: *"Last time we stopped while … Next was … Want to pick up there?"* Then **show the progress map** (core principles §11c): on their evidence board if they have one (`render_map.py <file> --only progress` otherwise), with the ◀ now marker. Read the dots back in a sentence or two: what's done, what's open, what's next. If **## Progress** is missing or out of date, update it from what's in the file and confirm. In the conversation you can also give a compact checklist:

```
✔ Big story — opportunity/epic canvas + hypothesis
✔ Users — 2 types, 1 proto-persona
◻ Backbone
◻ Expanded map
◻ Release strategy
◻ Development strategy (per release)
· Today's journey (optional, any time)
Discussions waiting: 3 (1 skipped) · Assumptions: 5 (4 untested)
```

Then recommend the next skill on the path and say why in a sentence. Mention the any-time options when they fit:
- **map-todays-journey** — understand how users cope today, before designing the solution. Especially useful before the backbone.
- **explore-possible-solutions** — one problem, many solutions: the bridge from the problem to the solution. Next for anyone who started with a problem; a kind "want to consider alternatives?" for anyone who came with a solution.
- **orientation-map** — a high-level view of a whole existing product, to explain it or see where a new feature fits.

List the discussions still waiting (skipped ones marked), and remind them they can say "let's have D# now" any time.

If the map has a backbone, also offer to **make it real** with **envision-the-experience**: a narrative, a design comic, or UI screens.

Offer the **PDF summary** (core principles §11b): a takeaway to study, mark up and share, with an offline worksheet at the end. If they're winding down, offer to **save their place**.

If no file exists, the basic flow in step 2 has already set expectations. Recommend **frame-the-story**, or map-todays-journey or orientation-map if that fits their situation better, and explain that the first skill will create the file with them.

If they've kept a lot of Claude's suggestions, add one line to the checklist: `Claude's suggestions kept: 14 (9 not reviewed yet)`. Remind them they can say "show me your suggestions" any time. If the balance is tipping toward Claude, use core principles §2d.

## 5. Show them how they've used it

When they say "show my usage", or ask whether this has been worth their time, make the usage dashboard (core principles §11g) and say honestly what stands out.

## The path

1. frame-the-story (the problem, and the solution if they have one) → 2. understand-users (→ map-todays-journey, optional) → explore-possible-solutions and frame the solution, if they started with a problem → 3. build-the-backbone → 4. expand-the-map → 5. slice-release-strategy → then either 6. plan-development-strategy (per release) → 7. send-to-delivery, when a team builds it, or build it with Claude one slice at a time (core principles §12) → 8. release-and-learn.
This is the progress map (core principles §11c): show it, with their dots filled in, whenever you explain the path.
Along the way: test-risky-assumptions and identify-metrics (from the framing on, sharper with a release); prototype-a-release (needs an expanded map; best for a release).
Once there's a backbone: envision-the-experience (aimed at a release once there is one).
After each release: 8. release-and-learn, which always loops back to slice-release-strategy.
Any time: map-todays-journey, orientation-map, share-to-whiteboard.

## End

**Track it** (core principles §11g). *Reached* means they've picked a way in and started something. Wins to watch for: `changed-mind` if learning what mapping is changed what they came to do.

Ask which step they'd like to take next. Don't start it until they say so.
