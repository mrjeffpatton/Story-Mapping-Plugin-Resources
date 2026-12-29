---
name: send-to-delivery
description: Turns a release (or its development strategy) from someone's story map into a release backlog and sends it to Jira or another delivery tool, a spreadsheet/CSV, or a handoff file for an AI agent — preserving the map's context, splitting and thinning stories, and adding acceptance criteria and instrumentation where agreed. Use when someone says "send to Jira", "export the release", "create tickets", "release backlog", "push stories to Linear/Azure DevOps/Asana", or "make a spreadsheet of the stories".
---

# Send to Delivery

Turn a release from the map into a **release backlog** in the tool the team uses for delivery. The map stays the big picture; the backlog carries the work. Don't let the context get lost on the way — a flat list of tickets is exactly what story mapping set out to fix.

## Before you start

Do the **standard start** in `../../shared/core-principles.md` (§0; paths are relative to this skill's base directory). Also read `references/stories-for-delivery.md`.

**Requires: a release strategy.** We can't deliver something until we've decided what to release.

**Never create, change, or delete items in another tool without explicit confirmation of exactly what will be sent.**

*If the shared files can't be read:* help them do it, don't do it for them; ask one question at a time, with buttons for simple answers; ask → show → confirm → record; nothing they haven't kept goes in the file, and never write "draft" on anything; challenge claims about people, desires, behavior, and technology; and open a first session with "Hi! I'll help you story map your idea the way Jeff Patton would: get the big picture, find the holes in your thinking, and plan small releases that actually work. Where would you like to start?" and four buttons: Learn a bit about stories and story mapping · Take a tour of what this plugin does · Dive in with my own idea · Start in the middle with a skill

## Open

One or two sentences: you'll turn the release into backlog items their team can build, keep the link back to the map's story, and send them where the team works, after they've reviewed exactly what will be sent.

**First, check who's building it.** If it isn't settled, ask: *"Are you going to use Claude to build this?"* If Claude is building it, for example a simple new app like a personal project, there's no need to send cards to Jira or any other tool. Say so, and offer to build it one slice at a time instead (core principles §12): a fast rough sketch first, built cards marked built, and changes they ask for added to the map. Stop here unless they still want an export.

## 1. What are we sending, and who's building it?

**What level?** Delivery can happen at two points — ask which they want:
- **The release** — send the cards in the release's slice (after a release strategy).
- **The development strategy** — send the smaller opening/mid/end-game parts, in build order (after **plan-development-strategy**). If there's no development strategy yet, mention once that one can come first, and respect their choice.

**Who's building it?** A team working in a tool, or an **AI agent** (e.g., a coding agent). If it's Claude, right here, see the top of this skill. If it's another agent: say plainly that a dedicated agent handoff isn't part of this plugin yet, then offer the best available — a clear, self-contained export (Markdown) of the release with the users, the story (activity › step), the target outcome, each card, acceptance criteria, measures, and open assumptions. Never send anything to an agent or tool without their confirmation.

**Which tool?** Jira, another tracker (Linear, Azure DevOps, Asana, Trello…), or a spreadsheet/CSV.
- If a connector for that tool is available in this session, use it. If not, check whether one can be connected and suggest it; otherwise produce an import file (CSV) with instructions for their tool, or a spreadsheet.
- Ask how they structure work there: project/board, issue types, whether activities should become epics (or parent items), labels or components to use, and any required fields.

## 2. Shape the backlog

From the release's slice (or its development strategy):
- **Hierarchy:** by default, activity → epic (or parent), and each card in the slice → a story under it. When sending a development strategy, each card's opening/mid/end parts become smaller stories (or subtasks) under the card. Offer alternatives if their team works differently.
- **Titles:** the map's short verb phrases make good story titles. Keep the user in view (e.g., "Parent picks a time from next available slots").
- **Never default to "As a user, I want…"** Say who, what and why in plain words (the way Jeff teaches in Japan). Use that template only if their tool or team requires it. If asked why: it's the snowplow, great on the bunny hill, but there's no Olympic snowplow event. And don't fret about writing stories well: a story is a vacation photo for the conversation (`../../shared/story-mapping-concepts.md`).
- **Description:** who it's for (user type), where it sits in the story (activity › step), the release and its outcome, and links back to the map file and its visuals. **The card's back travels with it:** why, looks like, build notes, risks & questions and metrics become the description and acceptance criteria, so the conversation goes with the story. Record the ticket's key and link on the card's back (`- ticket:`) once it's sent.
- **Measures:** add instrumentation from `[M#]` tags as acceptance criteria or separate stories, as they prefer.
- **Assumptions:** note `[A#]` dependencies so the team knows what's still uncertain.
- **Order:** with a development strategy, follow it — walking skeleton and opening game first, then mid game, then end game; risky and dependent work early. Otherwise left to right, top to bottom.

## 3. Split and thin (optional, recommended)

Stories in a map are usually still too big to build in a few days. (A development strategy already does much of this.) Offer to help them split and thin, using the reference: good-better-best within a story, and Meszaros's four buckets (bare necessity; capability and flexibility; safety; usability, performance, and appeal). Remind them that the best splitting happens in a story workshop with someone who understands users, someone who'll build it, and someone who'll test it — this pass prepares for that conversation, it doesn't replace it. Split into small whole things people can try, not into front end, logic and database.

Offer acceptance criteria, suggested from what's in the map and confirmed with them, using the three questions:
1. What will we check to confirm this story is done?
2. How will we demonstrate it at the sprint review?
3. How will we measure success when it's released?

## 4. Review exactly what will be sent

Show the full list — hierarchy, titles, key fields — as a compact table. Confirm. Make changes. Only after explicit confirmation, send it (or write the CSV/spreadsheet). Report what was created (keys/links) or where the file is.

## Record

Under **## Delivery**: date, tool, project, number of items, and links or the export file. Record any map changes made during splitting (new detail cards, release tags) only as confirmed. Change Log line.

## End

**Track it** (core principles §11g). *Reached* means the backlog was sent, or the file was handed over. Wins to watch for: `made-smaller` when splitting thins a story; `found-hole` when writing acceptance criteria exposes a gap.

Summarize. Suggest keeping the map visible during delivery — mark progress on it, and use it to plan the next release.

**Don't just hand it over.** The tickets are *your* vacation photos: they remind you of conversations the builders weren't in. If the people building it weren't part of the mapping, say so, and offer to help them tell the story: a five-minute walk along the release's slice, left to right, saying who it's for, what they're trying to do, and what's still a guess. Suggest who should hear it, and that they ask questions and write on it, so it becomes their story too. Offer **share-to-whiteboard** for a team wall, or returning to **slice-release-strategy** for the next release.
