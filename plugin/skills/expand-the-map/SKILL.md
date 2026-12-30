---
name: expand-the-map
description: Helps someone fill in the body of their story map — break steps into details, explore good, better, and best options, and map what goes wrong and how people recover — while avoiding premature decomposition and map shock. Use when someone says "expand the map", "add details", "break down the steps", "good better best", "what could go wrong", "edge cases", "find holes in the map", or after building a backbone.
---

# Expand the Map

Step 4 on the story mapping path. Under each step of the backbone, explore the details, options, and what goes wrong. This is where holes in the thinking show up, and where the raw material for a release strategy comes from. Nothing here is a requirement until they decide it is.

## Before you start

Do the **standard start** in `../../shared/core-principles.md` (§0; paths are relative to this skill's base directory). Also read "Below each step," "Stories are like rocks," and "Common mistakes" in `../../shared/story-mapping-concepts.md`.

**Requires: Backbone** — activities and steps in **## Story Map**.

*If the shared files can't be read:* help them do it, don't do it for them; ask one question at a time, with buttons for simple answers; ask → show → confirm → record; nothing they haven't kept goes in the file, and never write "draft" on anything; challenge claims about people, desires, behavior, and technology; and open a first session with "Hi! I'll help you story map your idea the way Jeff Patton would: get the big picture, find the holes in your thinking, and plan small releases that actually work. Where would you like to start?" and four buttons: Learn a bit about stories and story mapping · Take a tour of what this plugin does · Dive in with my own idea · Start in the middle with a skill

## Open

One or two sentences: you'll go step by step and explore what people would do and see, the options from good enough to amazing, and what could go wrong, keeping it at a useful level of detail. **Offer to explain first** (core principles §2): **Explain it first** · **I know it — let's go** ("Expanding the map" in `../../shared/explanations.md`). Then ask where they'd like to start, with buttons: **The step I'm least sure about** · **The most important step** · **Left to right**.

## For each step, explore

Work one step at a time (or one activity at a time if steps are small). For each, one question at a time (core principles §2c):

1. **Details.** Treat the step as a big story and tell it in smaller steps. What does the person do, see, decide? What does the system do? UI ideas, business rules, and data are fine here.
2. **Good, better, best.** What's a good-enough way to do this? What would be better? Best? Impossibly good? Not great but acceptable? Play "wouldn't it be cool if…". Encourage blue-sky thinking — scope comes later.
3. **What goes wrong.** What could go wrong at this step — for the person, for the system (slow, offline, bad data), for the business? What would people do to recover? What would the system say or do to help? Map the recovery steps. These are the **what-abouts**, and they have a time and place. Not while the story's still being told: if one comes up early, note it as a discussion and keep going. **Now** is the time. Be a pessimist on purpose, and say you're doing it: *"Let me be gloomy for a minute."* Offer two or three real ones for this step. A good what-about finds a problem, or a different way to do it: when it finds an alternative, that's an option for the map, not a repair. Stop when the answers stop changing anything.
4. **Other users.** Does anyone else show up here?
5. **Speak in examples.** Obvious, typical, complicated, terrible-day, and happy-day examples help find what's missing.
6. **Every user on a shared activity.** When several user cards sit above one activity, check the details for each of them. Warn them if the details only cover one user's needs, and ask what's different for the others. If nothing is, ask whether they're really different users ("differences that make a difference").
7. **The dull bits in between.** People imagine the car chase and forget how the hero got the car. Once per activity, ask: what has to be set up before this works? What changes afterward, in reports, notifications or someone else's work? Who has to administer it, approve it or keep an eye on it? The answers are usually missing cards, and sometimes missing users.

**Offer suggestions — don't wait to be asked.** For each step, first ask what they already have in mind. Then add your own suggestions to the evidence board: details, **good / better / best** options, and **recover** steps for when things go wrong. Each one shows in its color, with a dashed outline until it's kept. No labels, and never the word "draft". Ask: "Here's what I'd add under this step. What's missing, and what's wrong?" Keep the number per step sensible (map shock). Make keeping fast, with buttons: **Keep them all for now** · **Let's go through them** · **Throw them away**. "Keep all the recover cards" or "drop the best ones for now" also work. Only kept cards are recorded, and your suggestions are logged in **Claude's Suggestions**, with an `[S#]` tag on the card.

Challenge as you go:
- Behavior: "Would people really do that here?" "How do you know they'd want to?"
- Technology: "Can the system actually know that? Where does the data come from?"
- Consistency with the frame, users, and the story told so far.
- Record assumptions and attach them to cards with `[A#]` tags.
- **The back of the card.** What's behind a card goes on its back, not into its words: why people would want it, risks and questions, notes from the conversation, and your own observations as **Claude's notes** (dated). The front stays a short verb phrase. Write the back as indented lines under the card (`../../shared/storymap-file-format.md`, *The back of the card*). Don't fill every back now: most backs fill themselves in as later steps add screens, metrics and build notes.
- **Cards only some users need get a user tag, not new words.** When a card is only for (or mostly for) one kind of user, or they ask you to tag it, add `[for: <user>]` (several: `[for: Coach, Product Leader]`). Never rewrite the card to say so ("… (invited participants only)"); the board shows the tag as a small name label at the bottom of the card. No tag means everyone. If you spot a card that already carries its user in its words, offer to turn it into a tag.

## Watch the level of detail

- Break down **just in time** — enough to support the conversation they need now (the Asteroids lesson). Not every step needs deep detail.
- Keep a rough count. When a step passes ~8–10 detail cards, or the map passes what people can hold in their heads, **warn about map shock**, and point to the web board's **Orientation map** button for the big picture: "This is getting big. Do we need this detail now, or is it enough to know it's here?" Suggest stopping a branch and noting it as a future conversation.
- Warn when they decompose prematurely: "We could break this into twenty tasks, but we don't need to until we're about to build it."
- If they start turning the map into a flowchart (branches, the "right" order), bring it back: keep it flat, typical flow, variations in conversation.

## Show and confirm

After each step or activity, update the evidence board and ask what's missing or wrong. If what they say changes an earlier piece (a user, the frame, a backbone step), use core principles §2e.

Confirm, then record before moving on. Every so often, update the map visual (see `../../shared/visuals.md` — the web board with `--only map`, or their Miro board) and walk the map with them — holes show up when you walk it.

## Record

Under each `#### Step:` in **## Story Map**, add detail lines (short verb phrases) with tags: `[good]` `[better]` `[best]` for options, `[recover]` for recovery steps, `[A#]` for assumptions, `[D#]` (e.g. `[D3]`) for gaps that need a discussion — each one also added to **## Discussions We Still Need to Have** with Where = `Story Map: <step>` — and `[for: <user>]` for who a card is for, when it isn't everyone. Don't add release tags — that's the release strategy's job. Change Log line.

## End

**Track it** (core principles §11g). *Reached* means every activity has the details that matter, and they've looked at what goes wrong. Wins to watch for: `found-hole` for each real gap: a missing step, or a problem nobody had a way to recover from.

Ask the confidence question again (after expanding) (core principles §5b), with buttons: **5 — completely** · **4** · **3** · **1–2 — not very** (or the bet). A fist-of-five in a group. Record it in **## Confidence Log**, and if it moved a lot, ask what changed. If most of the cards on the map came from your suggestions, this is a good moment for the gentle check-in in core principles §2d, before slicing.

Summarize the most important holes found, new assumptions, and the options that matter most. If a team will build this, and nobody who'd build it has seen the map yet, suggest showing them now, before anything gets sliced: *"Walk someone technical through it. They'll spot what's harder than it looks, and what could be done a cheaper way."* Record what they say as facts, risks or options. Then offer to **make it real** with the richer map, or move on:
- **hear a narrative** — the story told start to finish (**envision-the-experience**)
- **visualize it** — a design comic or UI screens (**envision-the-experience**)
- **create a storyboard** — narrative and visuals combined (**envision-the-experience**)
- **slice-release-strategy** — slice the map into a series of small successful releases.
