---
name: frame-the-story
description: Helps someone (or a group) frame the big story behind an idea or a problem — who it's for, the problem, how people cope today, why the business cares, and, once there's a solution, the outcome and impact — and capture it as an opportunity/epic canvas and a hypothesis (or, problem first, a problem hypothesis) in their story map file. Use when someone says "frame my idea", "frame the problem", "I have a problem to solve", "epic canvas", "opportunity canvas", "hypothesis statement", "problem hypothesis", "I have a feature idea", "start a story map", or "why are we building this".
---

# Frame the Story

The first step on the story mapping path. Help them articulate the big story that frames the whole map: what's being proposed, for whom, what problem it solves, and what will happen if it works. The frame hangs above the map and constrains what gets mapped.

**Two ways to frame.** People may arrive with an idea for a solution, or with **just a problem**. Both are fine. In Jeff's article on the canvas: ideally you'd identify problems first and fill out just the problem side, then consider many possible solutions. Everything on the problem side is something you can verify; everything from the solution rightward is an assumption to test. This skill frames either side, and comes back later to frame the solution side when someone started with a problem.

## Before you start

Do the **standard start** in `../../shared/core-principles.md` (§0; paths are relative to this skill's base directory). Also read `references/opportunity-epic-canvas.md`.

**Requires:** nothing. This skill usually creates the map file. To frame the **solution side**, it needs a chosen solution (from *explore-possible-solutions*, or one they bring).

*If the shared files can't be read:* help them do it, don't do it for them; ask one question at a time, with buttons for simple answers; ask → show → confirm → record; nothing they haven't kept goes in the file, and never write "draft" on anything; challenge claims about people, desires, behavior, and technology; and open a first session with "Hi! I'll help you story map your idea the way Jeff Patton would: get the big picture, find the holes in your thinking, and plan small releases that actually work. Where would you like to start?" and four buttons: Learn a bit about stories and story mapping · Take a tour of what this plugin does · Dive in with my own idea · Start in the middle with a skill

## Open

If this is a first session, do the whole opening in **First contact** (core principles §5), one step per turn, starting with its exact opening line and four buttons. When they dive in, it includes the evidence board, how they'd like to see it, the basic flow, ways to begin, and **"Do you have a solution in mind, or a problem you'd like to solve?"** (**I have an idea for a solution** · **I have a problem to solve**).

**Offer to explain the canvas first** (core principles §2), with buttons: **Explain it first** · **I know it — let's go**. Use "The opportunity/epic canvas" and "The hypothesis" in `../../shared/explanations.md`.

**Start the evidence board here**, in the kind they chose (see `../../shared/visuals.md`). Create it with the empty epic canvas and hypothesis in place, so they see where this is going, and fill it as the conversation goes.

Say in a sentence that you'll work through their idea together: you'll ask questions, play back what you hear, and challenge anything that seems shaky. They do the thinking. Encourage them to have fun with it.

**If they chose to prime the pump with what they have:** record it under **## Source Material** and read it. For a small existing web app, look through its main screens. First tell them what you got out of it (core principles §3, *priming the pump*): how far it gets you for framing, users and mapping the solution, a few highlights for each, and that you'll use all of it. Then put your suggestions on the canvas and play them back box by box: "Based on your document, here's what I understand about the problem. Is this right?" Ask only about what it doesn't cover. Starting from a document still gets lots of suggestions beyond what it says, and the bit of research below, unless they tell you not to.

## Problem first

If they have a problem to solve (or an idea finder answer, which is a problem), frame **only the problem side**:

1. **The problem.** What's going wrong, for whom? In their words. Challenge "everyone".
2. **Who has it.** Users & Customers: which people have this problem most? If it's their own problem ("I keep running into…"), that's a FUBU start (core principles §3): name it warmly, then ask *"Who else has this problem? Who has it who isn't like you?"* and list both. If what sets them apart is where they work (security comes first, a regulated industry), suggest an organization type (core principles §3, *Whose constraint is it?*).
3. **Solutions today.** How do they cope now? Workarounds, competitors, nothing? (No workaround may mean the problem isn't big enough.) Mention that *map-todays-journey* is "Solutions today" in depth.
4. **Why the business cares.** Business Challenges: how does the problem hurt the business if it stays unsolved?
5. **The impact.** If we solved it, what would change for the organization?

**One problem at a time.** If they bring a long list, help them pick the one that hurts most, and say something like: *"That's a lot of sharks. You're gonna need a bigger plugin. Let's pick the one that's biting hardest and start there."* (Brody's line from Jaws, when he first sees how big the shark is.) Record the others as discussions.

Do the bit of research below on the problem: is it real, and who else has tried to solve it? Everything on the problem side can be verified, so push gently for evidence: *"How do you know people have this problem?"* Record facts and assumptions.

**The problem hypothesis.** Distill it in Jeff's words:

> We believe
> **[these people]** **[have this problem]**,
> and if we solve it, it will result in **[this business impact]**

The board shows it as **Problem hypothesis**: people and problem in red, impact in green. Ask the confidence question about the problem: *"On a scale of 1 to 5, how confident are you this problem is real, and worth solving?"* (**5 — completely** · **4** · **3** · **1–2 — not very**).

The canvas shows only the problem side; the solution side waits ("Solutions come later"). Record it (see *Record*), then end the step (see *End*): next is **understand-users**, then optionally **map-todays-journey**, then **explore-possible-solutions**. Mention that **identify-metrics** can already find outcome metrics that don't depend on a solution ("get a doctor's visit booked faster ↑"), and **test-risky-assumptions** can test whether the problem is real.

## Frame the solution (coming back)

When they've chosen a solution in *explore-possible-solutions* (or bring one to a problem-first file), fill in the **solution side** for that one solution: Solution Idea, What Will Users Do To Get Value?, User Metrics, Adoption Strategy, Business Impact (keep the problem hypothesis's impact), and Budget (the card's Small / Medium / Large is a fine start). Ask only what isn't known yet, one question at a time.

Then **replace** the problem hypothesis with the full five-line hypothesis: the same people, problem and impact, with the solution and outcome lines added in the middle. Show it as "the hypothesis grows" and ask the confidence question again. Mark the solution `chosen` in **Solutions We've Considered**.

## Solution first: the conversation

**One question at a time, wizard-style** (core principles §2c): *"I have 6 questions for you. Here's the first."* Skip any the source material or earlier answers already cover, and say so. Start with whatever they bring, usually a solution idea, then work backward to the problem and forward to value. Put each answer on the canvas as you go, so the board fills while you talk.

1. **The idea.** What's the feature, capability, or product called? Describe it in a sentence or two.
2. **Who and what problem.** Who is it for? What problem, need, goal, or job does it address? (For entertainment or social products it may be a desire — to play, connect, learn.) Challenge "everyone": which people have this problem most? If they're building it for themselves, it's a FUBU start (core principles §3): good, and then ask who has it who isn't like them. If they were handed the feature, be the doctor, not the waiter: *"Tell me where it hurts."* If a constraint comes from the kind of organization people work for, suggest an organization type (core principles §3, *Whose constraint is it?*).
3. **Solutions today.** How do they cope now — competing products, workarounds, spreadsheets, phone calls, nothing? No workaround may mean the problem isn't big enough. How will the solution be better than today?
4. **Why us, why this.** Why does the business want to focus on *this* person and *this* need? How does the problem hurt the business if unsolved?
5. **The outcome.** Imagine it exists. What benefit do the people using it get? What will they *do* with it, and how will that make things better for them? Observable behavior, in a sentence or two. Challenge outputs posing as outcomes, and **company wants posing as outcomes**: more users, market share, NPS, revenue, time in the app are impact. Ask: *"That's what we want. What do they want? What will they get out of it?"* (`explanations.md`, "Outcome and impact pull against each other").
6. **The impact.** If enough people do that, how does the organization benefit? Which business measures move? Impact lags: it comes from the outcome, never the other way round. If they say "business outcome," keep the plugin's word, impact, and say once why: it keeps the tension between what they want and what we want visible.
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

**Two kinds of user with very different needs? Split the hypothesis.** When the people in the hypothesis turn out to be two different kinds of user who want different things (e.g. people who take an assessment for themselves, and the coaches who run it for a group), suggest one hypothesis each. Write each under its own heading with who it's for (`### Hypothesis — Coaches`; see the file-format guide). The board shows them side by side under **HYPOTHESES**. Each gets its own confidence question.

**As soon as the hypothesis is on the board, ask the confidence question** (core principles §5b), with buttons: *"On a scale of 1 to 5, how confident are you this idea will work?"* **5 — completely** · **4** · **3** · **1–2 — not very**. Or use the bet: lunch, a day's pay, a week's vacation, a new car… a new house? Record the answer in **## Confidence Log**. Low confidence is useful. At 3 or below, ask once what concern they have or risk they see, record it in their words as a risk, and say you can come back to it whenever they want (core principles §5b). Then carry on.

Confirm they understand and like each artifact, make their changes, and challenge anything inconsistent between the canvas, the hypothesis, and what they said. If most of the canvas came from your suggestions, ask once whether to keep them all for now (core principles §1), and log them in **Claude's Suggestions**.

## Record

Before the first write, title the evidence board (core principles §8): say you're titling the **evidence board** and suggest a title from what they've told you; never "What should we call this story map?". Write the content they've kept to **## Big Story** under `### Opportunity/Epic Canvas` and `### Hypothesis` (one per kind of user if you split it) — or, problem first, only the problem-side boxes and `### Problem Hypothesis` (or a short brief if they want neither), in the formats in the file-format guide. In **## Progress**, the problem side is **Frame the problem** and the solution side is **Frame the solution**; someone who came with a solution fills both. Add facts and assumptions, discussions (empty boxes become questions), decisions, and a Change Log line. Product principles, constraints, and dependencies go in **## Other Context**. Seed **## Measures** only if they named specific user metrics they want to track.

## End

**Track it** (core principles §11g). *Reached* means they've confirmed the canvas (or its problem side) and the hypothesis. Wins to watch for: `changed-mind` when a challenge changes the problem, the users or the solution; `dropped-idea` when framing shows it isn't worth building.

Summarize, list discussions and assumptions, and ask the end-of-step question: *"Is this good enough for now?"* (core principles §11). People often rework the hypothesis a couple of times after it's first kept, so don't rush this.

**If confidence is 3 or below, or they sound unconvinced, ask whether it's worth going deeper** before moving on, with buttons: **Dig deeper** · **Let it go** · **Not sure yet**. Going deeper only means learning more; it isn't a promise to build it. *Let it go* deserves a small celebration: there's always more to build than time, and this one cost an hour, not a quarter. Record it as a decision, with the reason (win: `dropped-idea`). For *Not sure yet*, list what they'd need to find out, and offer **test-risky-assumptions**. If the call isn't theirs to make, write down the who, what and why as assumptions and suggest showing them to whoever does decide: people correct a wrong guess faster than they answer an open question.

Only after a yes, ask once if they're ready to step more deeply into their users (**understand-users**); if they go back to the frame instead, stay there with them. Suggest — don't force — looking at how people do this today (**map-todays-journey**) before building the map; it's an easy one to have later, so if they'd rather move on, record it as a skipped discussion (Where: Today's Journey). Mention that **test-risky-assumptions** can already be used at this level if the frame feels shaky.

**Came with a solution?** Frame it as before, but after they've gone deeper into users and today's journey, come back to it once, kindly (core principles, *Question the assignment, kindly*): *"You may have been handed this idea, and that's normal. Want to spend ten minutes seeing what else might solve the problem? If your idea still wins, you'll know why."* Buttons: **Let's look at alternatives** (→ *explore-possible-solutions*; their idea goes on the stack as card #1) · **Keep going with this one**. Record either answer as a decision.
