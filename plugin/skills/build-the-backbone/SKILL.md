---
name: build-the-backbone
description: Helps someone build the high-level story map of their solution — agree where the story begins and ends, then tell it as short verb-phrase steps grouped into activities, with the user or system doing each activity — and record it with the frame and user models above it. Use when someone says "build a story map", "high-level map", "backbone", "map the user's story", "walking through the story", or after understanding users.
---

# Build the Backbone

Step 3 on the story mapping path. Help the person tell the story of how people will use their solution to get value, from beginning to end, at a high level. The result is the backbone: activities and steps across the top of the map.

## Before you start

Do the **standard start** in `../../shared/core-principles.md` (§0; paths are relative to this skill's base directory). Also read the "shape of a map," "goal level," and "common mistakes" parts of `../../shared/story-mapping-concepts.md`.

**Requires: a framed solution and Users.** We need to know the solution and whose story we're telling before we can tell it. If there's only a problem so far, say so lightly: *"We can't map a story we haven't imagined yet. Let's find the solution first."* Then offer **explore-possible-solutions**, or framing the solution side if they already have one in mind.

*If the shared files can't be read:* help them do it, don't do it for them; ask one question at a time, with buttons for simple answers; ask → show → confirm → record; nothing they haven't kept goes in the file, and never write "draft" on anything; challenge claims about people, desires, behavior, and technology; and open a first session with "Hi! I'll help you story map your idea the way Jeff Patton would: get the big picture, find the holes in your thinking, and plan small releases that actually work. Where would you like to start?" and four buttons: Learn a bit about stories and story mapping · Take a tour of what this plugin does · Dive in with my own idea · Start in the middle with a skill

## Open

One sentence: you'll help them tell their users' story, step by step, and turn it into the backbone of a map, mile wide and inch deep. Remind them that the frame and user models will sit above the map. **Offer to explain first** (core principles §2): **Explain it first** · **I know it — let's go** ("The backbone" in `../../shared/explanations.md`).

If they have an existing backlog, feature list, or spec, read it as a "parts bin" — useful for prompting the story, not a source of truth. Don't convert features into cards; ask what people would *do*. A backlog of hundreds of small items needs clustering first: group what seems to belong together, give each group one honest title, and bring the groups to the story, not the items ("Rocks can go back together" in the concepts file).

## 0. Start from Claude's suggestions

Using the frame, the users, today's journey, and any shared documents, suggest the backbone: beginning and end, activities, steps, and who does each. Put it on the evidence board with a dashed outline. No labels, and never the word "draft". Then:

> "Based on what we've talked about so far, here's what I see. We can start with that, or I can throw it away and we'll create something new. If we start with that, let's talk about what I've missed and what I've got wrong."

Make keeping fast (core principles §1). Then ask them to **tell the story back** along it, left to right. That's where holes show up, and where they make it theirs. Use the steps below to fix what's wrong or to build from scratch.

## 1. Agree the scope — beginning and end

- Which user type's story are we telling first? (Usually the primary user from **## Users**.)
- **Suggest** where the story begins and ends, based on the frame, and ask them to confirm or change it. Explain the choice briefly — e.g., "starting when the parent realizes the child is sick, ending when they've seen the doctor and know what to do." Mention the trade-off: starting earlier or ending later tells a bigger story.
- If this is a **new feature in an existing product**, map only the feature's story: from when people first encounter it to when they successfully use it and get value. Start a step or two before the feature and end a step or two after, so it has somewhere to live. Don't map the whole product (common mistake #4). If they want to see where else it touches the product, suggest **orientation-map**.
- If they mapped today's journey, show how it can inform this — but this map is about the solution.
- On the map, the beginning shows as a **green circle** at the left of the steps and the end as a **red stop sign** at the right, with the words inside. On the web board, Miro, or a Design canvas, they can edit the words right there; read the change back and update the `Begins: … · Ends: …` line.

## 2. Tell the story as steps

Ask them to tell it: "The parent opens the app, then…?" Capture each step as a **short verb phrase**. Help them keep going to the end before going deep.

As they talk:
- Turn nouns into verbs. If they say "calendar," ask what the person does with it ("choose a time"). If every card is a noun, explain they're making a feature list, not a story.
- **Too early for what-abouts.** "But what about when…" is a good question at the wrong time. Write it down as a discussion, promise to come back to it in **expand-the-map**, and get to the end of the story.
- **Listen for the joining words.** "And then they…" is the next step, to the right. "Or they might…" is an option or a detail, and goes underneath (**expand-the-map** picks it up). Read the row back with "and then" between the cards: if it sounds odd, something's missing or misplaced.
- **Use the words their users use.** If the people doing it say "delivery" and the team says "class," the card says "delivery." When two people in the room use different words for one thing, stop and settle it. That's a hole you just found.
- Reject vague verbs — "manage," "process," "handle," "use." Ask what the person is really trying to do.
- Keep steps at **roughly the same goal level** (functional: things you start and finish before doing something else). If one step is "book an appointment" and the next is "tap the blue button," point it out and ask which altitude they want.
- Don't argue flow. Use the order they'd naturally tell the story. Note variations ("some people skip this") for conversation, not branches.
- Include other users and systems when they enter the story; put simultaneous flows side by side, starting with the one they'd tell first.
- Push gently for completeness: "What happens right before that?" "And then?" "How do they know it worked?" — the story should end with the person getting value.

Play back the steps as a row and confirm.

## 3. Add activities and who

Ask them to look for groups of steps that work toward a bigger goal. Name each group with an **activity** (also a verb phrase) placed at the left of its steps. Note which user type, persona, or system does each activity — use the name as it appears in **## Users** so the map shows their card (a small playing card above the activity, with their picture or droid). Offer an example grouping only if they're stuck, labeled as a suggestion.

**Several users, one activity.** When more than one kind of user does the same activity, put all their cards above it, side by side (`### Activity: Book a visit — Dana, Grandparent Helper`). There could be more than two. Then check the story for each of them: does it have what each one needs? If it only tells one user's version, say so: "Dana and the Grandparent Helper both book visits, but the steps only cover Dana. What's different about how a grandparent books?" Record it as a discussion if they want to come back to it. If they can't name a difference, if they don't need different things, ask whether they're really different users. That's what "differences that make a difference" means.

## 4. Show the map and confirm

Show it on the evidence board, with the color key above the map. The epic canvas and user cards stay above it. Then ask: "Does this look right?"

Then **walk the map**: tell the story back in a few sentences, left to right, and ask whether it makes sense and what's missing. Walking the map is how holes show up.

Challenge anything inconsistent with the frame or users ("The frame says parents are on their phones in a hurry; this step has them comparing 15 doctors' bios — is that right?"). If telling the story changes who the users are, or what the problem or outcome is, that's a ripple effect (core principles §2e). Show the earlier piece before → after, and ask whether they agree. Record assumptions — especially behavior ("they'll do X here") and technology ("the system can know Y") — and discussions.

## Record

Write to **## Story Map**: a `Begins: … · Ends: …` line, `Goal level: functional` (or as agreed), then `### Activity: <verb phrase> — <who>` and `#### Step: <verb phrase>` for each step. Leave details for **expand-the-map**. Add assumptions, discussions, Change Log. Then show the map (see `../../shared/visuals.md`): build or update the web board with `--only map` (and their Miro board, if they use one) — the frame and users sit above it in the full view.

## End

**Track it** (core principles §11g). *Reached* means they've confirmed the whole story, from beginning to end. Wins to watch for: `found-hole` when telling the story exposes a missing step or user.

Ask the confidence question again (after the backbone) (core principles §5b), with buttons: **5 — completely** · **4** · **3** · **1–2 — not very** (or the bet). A fist-of-five in a group. Record it in **## Confidence Log**, and if it moved a lot, ask what changed.

Summarize, list holes and assumptions. Now that there's a map, offer to **make it real**:
- **hear a narrative** — the story told start to finish (**envision-the-experience**)
- **visualize it** — a design comic or UI screens (**envision-the-experience**)
- **create a storyboard** — narrative and visuals combined (**envision-the-experience**)

Or go on to **expand-the-map** — fill in details, options, and what goes wrong. Ask which they'd like.
