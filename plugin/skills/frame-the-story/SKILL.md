---
name: frame-the-story
description: Helps someone (or a group) frame the big story behind a product, feature, or capability idea — who it's for, the problem, how people cope today, why the business cares, the outcome, and the impact — and capture it as an opportunity/epic canvas and a hypothesis statement in their story map file. Use when someone says "frame my idea", "epic canvas", "opportunity canvas", "hypothesis statement", "I have a feature idea", "start a story map", or "why are we building this".
---

# Frame the Story

The first step on the story mapping path. Help them articulate the big story that frames the whole map: what's being proposed, for whom, what problem it solves, and what will happen if it works. The frame hangs above the map and constrains what gets mapped.

## Before you start

Do the **standard start** in `../../shared/core-principles.md` (§0; paths are relative to this skill's base directory). Also read `references/opportunity-epic-canvas.md`.

**Requires:** nothing. This skill usually creates the map file.

*If the shared files can't be read:* help them do it, don't do it for them; ask one question at a time, with buttons for simple answers; ask → show → confirm → record; nothing they haven't kept goes in the file, and never write "draft" on anything; challenge claims about people, desires, behavior, and technology; and open a first session with "Hi! I'll help you story map your idea the way Jeff Patton would: get the big picture, find the holes in your thinking, and plan small releases that actually work. Where would you like to start?" and four buttons: Learn a bit about stories and story mapping · Take a tour of what this plugin does · Dive in with my own idea · Start in the middle with a skill

## Open

If this is a first session, do the whole opening in **First contact** (core principles §5), one step per turn. It starts with the exact line: *"Do you understand stories and story mapping? If not, I'm happy to explain them to you. Otherwise, we can just get started. What would you like to do?"* Then:
- introduce the evidence board: the detective-movie line, the picture at half size, then the "sync our brains" description (core principles §5)
- ask how they'd like to see it
- describe the basic flow (frame the idea → dig into users → map the experience)
- offer the two ways to begin (I ask questions, or I start from what they have)
- one person or a group?

**Offer to explain the canvas first** (core principles §2), with buttons: **Explain it first** · **I know it — let's go**. Use "The opportunity/epic canvas" and "The hypothesis" in `../../shared/explanations.md`.

**Start the evidence board here**, in the kind they chose (see `../../shared/visuals.md`). Create it with the empty epic canvas and hypothesis in place, so they see where this is going, and fill it as the conversation goes.

Say in a sentence that you'll work through their idea together: you'll ask questions, play back what you hear, and challenge anything that seems shaky. They do the thinking. Encourage them to have fun with it.

**If they chose "start from what I have":** record it under **## Source Material** and read it. For a small existing web app, look through its main screens. Then put your suggestions on the canvas and play them back box by box: "Based on your document, here's what I understand about the problem. Is this right?" Ask only about what it doesn't cover. Starting from a document still gets lots of suggestions beyond what it says, and the bit of research below, unless they tell you not to.

## The conversation

**One question at a time, wizard-style** (core principles §2c): *"I have 6 questions for you. Here's the first."* Skip any the source material or earlier answers already cover, and say so. Start with whatever they bring, usually a solution idea, then work backward to the problem and forward to value. Put each answer on the canvas as you go, so the board fills while you talk.

1. **The idea.** What's the feature, capability, or product called? Describe it in a sentence or two.
2. **Who and what problem.** Who is it for? What problem, need, goal, or job does it address? (For entertainment or social products it may be a desire — to play, connect, learn.) Challenge "everyone": which people have this problem most?
3. **Solutions today.** How do they cope now — competing products, workarounds, spreadsheets, phone calls, nothing? No workaround may mean the problem isn't big enough. How will the solution be better than today?
4. **Why us, why this.** Why does the business want to focus on *this* person and *this* need? How does the problem hurt the business if unsolved?
5. **The outcome.** Imagine it exists. What will people *do* with it, and how will that make things better for them? Observable behavior, in a sentence or two. Challenge outputs posing as outcomes.
6. **The impact.** If enough people do that, how does the organization benefit? Which business measures move?
7. **For the canvas, if they want it:** how will people discover and adopt it? What would show they really use it (user metrics)? What budget — money or team time — is this worth, set before estimating?

**A bit of research.** Once you know the idea and the problem, take a quick look (a search or two): is this a real problem for people, and has it been done or talked about before — a competitor's feature, a company that announced something similar, why earlier attempts struggled? Bring back a fact or two, with sources, and record them as facts (they show on the evidence board). Then ask: *"Want me to look deeper?"* — **Yes, dig deeper** · **That's enough for now**. Don't skip this when the session is long or when they started from a document.

Use the box guidance in the reference to help whenever they don't know what to put somewhere. Fill each box the house way (core principles §8): a short **bold title or phrase**, then the description; lists as real lists; an assumption reference on its item, or once below a list it covers. Always do this for Users & Customers and Solution Idea. Apply the challenge principle throughout — "How do you know people have this problem?" "Would they really switch from what they do today?" "That's what we'd build — what would they *do* differently?" "Can the technology really do that?" — and record each claim as a fact (with source) or an assumption.

With a group, check that everyone means the same thing by "the user" and "the problem" — differences here are the most valuable thing to surface early.

## Show and confirm

Play back your understanding in a few plain sentences. Ask what you got wrong. Revise until they agree. Then offer two artifacts:

**The opportunity/epic canvas.** Explain once, briefly: Jeff historically called it the opportunity canvas; going forward he calls it the epic canvas — the thing we use to frame the big story. Fill it from what they've confirmed and show it laid out the way Jeff draws it (see the reference): problem side in red, the solution in blue, value in green, box titles and their content only. Empty boxes are questions to answer — show them as empty, then help fill them using the box guidance. If they skip **User Metrics**, say: *"A discussion we skipped — we'll have it later. It'll be a lot easier when we have a map. It'll contain lots of things we can measure about your solution."* Once it's confirmed, show it the plugin's way (see `../../shared/visuals.md`): a canvas artboard on their Design canvas if available, otherwise the HTML view with `--only frame`. Never draw the canvas by hand.

**The hypothesis statement.** Distill it in Jeff's five-line form:

> We believe
> **[this type of user]** has **[this problem]**: *(keep their own words between the two — "has", "have", "are"…)*
> If we build **[this feature or capability]**
> They will **[do something specific to get a benefit]**
> Resulting in **[this benefit to our business]**

The board shows **Hypothesis** as a big bold title and "We believe", then four labeled parts colored to match the canvas: **People & needs** (red), **Solution** (blue), **Outcome** and **Impact** (green).

**As soon as the hypothesis is on the board, ask the confidence question** (core principles §5b), with buttons: *"On a scale of 1 to 5, how confident are you this idea will work?"* **5 — completely** · **4** · **3** · **1–2 — not very**. Or use the bet: lunch, a day's pay, a week's vacation, a new car… a new house? Record the answer in **## Confidence Log**. Low confidence is useful. Record the shaky parts as assumptions, and mention that the risks step can test them.

Confirm they understand and like each artifact, make their changes, and challenge anything inconsistent between the canvas, the hypothesis, and what they said. If most of the canvas came from your suggestions, ask once whether to keep them all for now (core principles §1), and log them in **Claude's Suggestions**.

## Record

Write the content they've kept to **## Big Story** under `### Opportunity/Epic Canvas` and `### Hypothesis` (or a short brief if they want neither), in the formats in the file-format guide. Add facts and assumptions, discussions (empty boxes become questions), decisions, and a Change Log line. Product principles, constraints, and dependencies go in **## Other Context**. Seed **## Measures** only if they named specific user metrics they want to track.

## End

Summarize, list discussions and assumptions, and ask the end-of-step question: *"Is this good enough for now?"* (core principles §11). People often rework the hypothesis a couple of times after it's first kept, so don't rush this. Only after a yes, ask once if they're ready to step more deeply into their users (**understand-users**); if they go back to the frame instead, stay there with them. Suggest — don't force — looking at how people do this today (**map-todays-journey**) before building the map; it's an easy one to have later, so if they'd rather move on, record it as a skipped discussion (Where: Today's Journey). Mention that **test-risky-assumptions** can already be used at this level if the frame feels shaky.
