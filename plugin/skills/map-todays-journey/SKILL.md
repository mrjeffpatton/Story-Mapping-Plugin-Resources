---
name: map-todays-journey
description: Helps someone map how their users do things today — a journey map of steps, pains, joys, questions, workarounds, and context — to understand users and their challenges before designing a solution. Use when someone says "journey map", "current state", "as-is map", "how do users do this today", "map the current process", or wants to understand users' problems before mapping a solution.
---

# Map Today's Journey

A journey map describes the world as it is today: how users currently reach their goal, where it hurts, where it's rewarding, and what they do to cope. Its purpose is to **understand users and their challenges** so the solution can be better than what they do now. A story map is usually about *our solution*; a journey map is about *their world today*. Keep that difference explicit.

This skill can be used any time. It's most valuable after framing and understanding users, and before building the solution backbone.

## Before you start

Do the **standard start** in `../../shared/core-principles.md` (§0; paths are relative to this skill's base directory).

**Requires:** nothing. If there's no frame or users yet, ask who the journey is about and what goal they're pursuing, and note that framing will come later.

*If the shared files can't be read:* help them do it, don't do it for them; ask one question at a time, with buttons for simple answers; ask → show → confirm → record; nothing they haven't kept goes in the file, and never write "draft" on anything; challenge claims about people, desires, behavior, and technology; and open a first session with "Hi! I'll help you story map your idea the way Jeff Patton would: get the big picture, find the holes in your thinking, and plan small releases that actually work. Where would you like to start?" and four buttons: Learn a bit about stories and story mapping · Take a tour of what this plugin does · Dive in with my own idea · Start in the middle with a skill

## Open

One or two sentences: you'll help them tell the story of how a particular kind of user gets something done *today*, and mark the pains and joys along the way. Stress that this is about the current world, not the solution — ideas for solutions are welcome, but they get parked as ideas.

Ask what they're basing this on: watching people, interviews, support tickets, data, their own experience, or a hunch. That tells you how much of the map is fact and how much is assumption — say so gently, and record it.

## Start from Claude's suggestions

By now Claude has usually learned a lot about the problems from the framing, the users, and any shared documents. Use it: suggest today's journey (beginning and end, the steps, activities, pains, joys, workarounds) and put it on the evidence board with a dashed outline (in `<name>.draft.md`). Never use the word "draft". Label where each pain came from (framing, a profile, their document) and mark pure guesses as guesses. Then say:

> "Based on what you've told me so far, I think this is how today's journey goes. We can start with that, or I can throw it away and we'll create something new. Let's work on it together, correct it, and add details — what have I got wrong? What am I missing?"

Make keeping fast with buttons (**Keep it all for now** · **Let's go through it** · **Throw it away**), or in words ("keep the pains, drop the workarounds"). If the journey changes what we believed about the users or the problem, use core principles §2e. If they throw it away, build it from scratch with the recipe below.

## Recipe (from scratch, or to fill gaps in the suggestions)

1. **Users and scope.** Which type of user is this journey about? (One at a time; start with the most important.) What goal are they pursuing? Where does the story **begin** and **end**? Suggest a beginning and end, and confirm.
2. **Tell a typical journey with steps.** Ask them to walk through what the user does, as short verb phrases, start to finish. Remember the narrative is never perfect for every user — start with a typical one. **Get to the end before adding alternatives and variations.** Play back the steps as a row and confirm.
3. **Add activities.** Group steps that work toward a bigger goal under a summarizing activity, noting who does it (named as in **## Users**, if users exist). Confirm.
4. **Add pains and rewards.** Where do users hit big challenges or problems? Where's the fun, the payoff? Ask what questions they have along the way.
5. **Add details and context** where it helps understanding:
   - Frequency — many times a day? Weekly? Rarely?
   - Duration — how long does a step or activity take?
   - Location — where are they?
   - Tools — what technology or tools do they use?
   - Other people — who else is involved?
   - Workarounds — what they do because the current tools fail them.
6. **Variations.** Now go back and add the important alternatives — other users, different situations, when things go wrong today.

Challenge throughout: "Is that what people actually do, or what the process says they should do?" "Have you seen someone do this?" "Is this pain real for most of them or a few?" Record each pain and behavior as fact (with source) or assumption.

When solution ideas come up, capture them as `idea:` details — acknowledged, parked, not designed.

## Show and confirm

Play back the journey compactly — activities, steps underneath, and the pains/joys/context under each step — and confirm. **Point out the hot spots:** the steps where pains and workarounds pile up, especially ones people go through often. Those are where a solution could matter most. Point out the **rewards** too, the moments that make the rest worth it: a solution can take pain away or make a joy bigger, and it had better not ruin one. Then show it as a map (see `../../shared/visuals.md`): the web board with `--only journey` (and their Miro board, if they use one).

## Record

Write to **## Today's Journey**:

```markdown
## Today's Journey
Begins: child wakes up sick · Ends: appointment is booked
User: Busy Parent

### Activity: Decide whether to see a doctor — Busy Parent
#### Step: Notice the child is sick
- pain: unsure if it's serious enough [A4]
- context: early morning, at home, 3–4 times a year
#### Step: Search symptoms online
- workaround: asks other parents in a group chat
- idea: in-app "should we come in?" guide
```

Detail lines start with `pain:`, `joy:`, `question:`, `context:`, `workaround:`, or `idea:`. Add assumptions/facts, discussions, Change Log.

## End

**Track it** (core principles §11g). *Reached* means they've confirmed how people do this today. Wins to watch for: `found-hole` when a pain or workaround turns up that the frame missed; `changed-mind` when it changes the problem.

Summarize the biggest pains and opportunities you heard (in their words), and the riskiest assumptions about today's world. Then suggest how this feeds the solution:
- If not yet framed: **frame-the-story**, using these pains as the problem.
- If framed but users are thin: **understand-users**.
- If they started with a problem and there's no solution yet: **explore-possible-solutions**. The pains and workarounds you just mapped are where the best ideas come from.
- If they came with a solution: offer once, kindly, to consider alternatives now that they've seen today's journey (core principles, *Question the assignment, kindly*).
- If ready: **build-the-backbone** — the solution's map. Explain that the solution story may borrow some of today's steps, drop others, and add new ones, and that the pains here are what the solution should relieve.
