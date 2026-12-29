---
name: test-risky-assumptions
description: Helps someone (or a group) expose the riskiest assumptions behind their idea — at the level of the framing, the map, or a specific release — using a five-question confidence check and the assumptions gathered while mapping — and find the next best test for each, from quick paper prototypes to a release to learn with customer development partners. Use when someone says "what are our risks", "riskiest assumptions", "how do we test this", "validate the idea", "next best test", "discovery", "are we sure this will work", or after framing, mapping, or slicing releases.
---

# Test Risky Assumptions

Expose the beliefs an idea depends on — at whatever level it's at: the frame, the map, or a release — find the ones that would hurt most if wrong, and plan the fastest way to learn whether they're true. Most ideas aren't as good as we think — this is where real innovation happens. Design like you're right; test like you're wrong.

## Before you start

Do the **standard start** in `../../shared/core-principles.md` (§0; paths are relative to this skill's base directory). Also read `references/risk-and-testing.md`.

**Requires: the problem side of the Big Story.** Works on the **problem hypothesis** (is this problem real, for these people, and worth solving? Everything on the problem side can be verified: talk to people, look at the data), on the full hypothesis, a backbone, or a release; sharper with a release strategy. If there's no more than the problem, say so once and carry on at the level they have.

*If the shared files can't be read:* help them do it, don't do it for them; ask one question at a time, with buttons for simple answers; ask → show → confirm → record; nothing they haven't kept goes in the file, and never write "draft" on anything; challenge claims about people, desires, behavior, and technology; and open a first session with "Hi! I'll help you story map your idea the way Jeff Patton would: get the big picture, find the holes in your thinking, and plan small releases that actually work. Where would you like to start?" and four buttons: Learn a bit about stories and story mapping · Take a tour of what this plugin does · Dive in with my own idea · Start in the middle with a skill

## Open

One or two sentences: you'll look honestly at what their idea is betting on, decide which bets are riskiest, and find the fastest, cheapest ways to learn. Set the tone with a fact: most ideas don't turn out as well as their creators expect. Pendo found in 2019 that about 80% of features in the average software product are rarely or never used.

**Safe to fail.** A test is meant to be *safe to fail*: if it doesn't turn out as expected, neither you nor your organization suffers. As Jeff's old friend David Hussman put it, the difference between learning and failure is how much you spend to find out. Spend a little time and money, and if it doesn't work, you can call that learning. Spend months and lots of money, and that's just failure. So test before you invest.

**Offer to explain first** (core principles §2): **Explain it first** · **I know it — let's go**. Use "Risks and next best tests" in `../../shared/explanations.md`. Decide the level together, with buttons: **The whole idea** · **The map** · **A release** (default R1 if releases exist).

**Open the Risks & next best tests panel** on the evidence board (`--only risks`, or the Risks & next best tests area on their Miro board). It's one panel, laid out as a table: **Risk or question → What we need to learn → Next best test**. A thumbnail of the hypothesis and the latest confidence check sit across the top. Earlier checks, bets and tests stay; this step adds to them. Everything below gets confirmed by looking at that panel, never as a text table.

## 1. The five questions

**Start from the Confidence Log** in the map file. Read back how confidence has moved along the way: "After framing you were at 4 and would bet lunch; after expanding the map the team split 2–4. What changed?" Drops, low points, and wide spreads point at the riskiest assumptions. Start with the concerns people named when they answered 3 or below (core principles §5b): they were recorded as risks and promised a return visit, so pick them up first, in their words.

Re-read the hypothesis with them, and the release's target outcome if you're working on a release. Then ask Jeff's five questions **wizard-style, one at a time** (core principles §2c): *"I have 5 questions for you. Here's the first."* Each gets a **1–5 confidence rating**, with buttons **5 — completely** · **4** · **3** · **1–2 — not very**:

1. Do you understand the users and their needs, and how they satisfy them today?
2. When they see this solution, will they want to try it?
3. Can they easily learn to use it?
4. Can we build it predictably and at high quality?
5. Will they really keep using it and get value?

**There are more questions than these five.** Jeff primes the check with his five, but tell them there are more, and that the wording can change to fit where they work. For example:
- Is this compliant with legal and regulatory constraints?
- Is this aligned with our current mission, vision, and strategy?

**FUBU ideas get one more.** If the idea started as the person's own problem (core principles §3, *FUBU*), always suggest: *"How confident are you that people who aren't like you have this problem and want this solution?"* It's usually the riskiest bet of all: low confidence, high cost if wrong. Its next best test puts the idea in front of someone who isn't "us."

Suggest one or two extra questions based on what you've learned about their idea (a hospital idea might need "Will clinicians trust it?"; an AI feature might need "Will it be right often enough?"). Ask: **Use these five** · **Add a question** · **Reword one**. Extra questions get the same 1–5 rating and follow-ups, and go in the confidence check block under their own names.

In a team, Jeff uses a fist-of-five: everyone shows fingers at once. Big differences of opinion mean it's time to talk.

**For any rating of 3 or below, ask two follow-up questions** right then, still one at a time:
- *"What would you need to learn to be confident?"* Make it specific and observable. That's the middle column.
- *"What's the fastest, most cost-effective way to learn this?"* That's the **next best test**.

If they're stuck, **suggest tests**. You know a lot about this, so offer two or three that fit the question:
- **Understand users:** a few interviews, watching people do it today, a diary study, a look at existing data or support tickets.
- **Want to try it:** a fake-door or landing page, a concierge version done by hand, **the design comic** (**envision-the-experience**) as an interview prop, showing a paper or clickable prototype, a pre-order or sign-up list.
- **Easy to learn:** a five-person hallway usability test with a clickable prototype (**prototype-a-release**), first-click tests.
- **Can build it:** a technical spike, a walking skeleton, a call to someone who's integrated with that system before, a vendor sandbox.
- **Keep using it:** a release to learn with a handful of early adopters, a Wizard-of-Oz version run for a few weeks, usage measures (**identify-metrics**).

**Testing before investing vs. releasing.** Prototypes, fake doors, concierge and Wizard-of-Oz versions are tests. They're "pretend releases" that let you get feedback or check usability cheaply. They're not releases. A release is used by real users to do real work, and that is what **release-and-learn** is for. Keep the two separate in conversation and on the board.

Push for fast and cheap first, like a conversation or an afternoon prototype. Compare with slower options, and ask whether the extra confidence is worth it. Offer the tests as buttons where they fit, at most 4.

Put the scores on the board as a new `### Confidence check — <date> — <level>` block, with any spread and the reason behind a low score in brackets. Ask: "Does this look like where we are?" Then record it. Earlier checks stay, so changes in confidence stay visible.

## 2. Gather and rank the assumptions

**Facts, assumptions and risks.** Say this plainly, in Jeff's words, the first time it matters: *an assumption is a potential fact — something we're not sure of until we test it or get more evidence. Assumptions become risks when they must be true for your idea to succeed.* So the question for each assumption is: "If this turned out to be false, would the idea still work?" The ones that must be true are the ones to test (core principles §3). When a test confirms one, it becomes a fact (F#) and moves up in the Facts & assumptions panel.

Pull together:
- The assumptions already in **## Assumptions & Evidence** (collected while framing, understanding users, and mapping), especially those tagged on cards in the backbone or in the release's slice.
- New ones surfaced by the five questions.
- The opportunity/epic canvas: everything from the solution onward is an assumption until tested.

Challenge any "facts" with weak evidence. Then **place every bet** in the "Our bets" grid (folded under the panel): confidence across, cost if wrong down. Use the confidence and cost already recorded, and suggest a placement for anything unrated (dashed outline until kept). Ask: "Here's where I'd put our bets. What's in the wrong square? What's missing?" On a Miro board, people can drag cards between squares; read the moves back and confirm. The red corner (low confidence, high cost) holds the riskiest bets. Make sure each of those has a row in the panel, with a next best test.

## 3. Shape each next best test

For each row with a low rating or a risky bet, one at a time:
1. **Name the test and say what we'll do.** This goes on the test card: a short name ("Feed timing spike"), then a sentence on what we'll actually do.
2. **What result would change our plans?** Agree in advance what they'd do if the test says yes, no, or maybe: improve the idea, pivot, or kill it.
3. **Who'll do it, and when?**

Put each test card in its row on the panel as soon as you've suggested it (on Miro, a dashed arrow links each bet to its test), and confirm it there.

Some assumptions can only be tested by real use. That's what a **release to learn** is for: a small release to customer development partners, iterated until successful. Nail it before you scale it. If the release strategy doesn't have one and the riskiest assumptions are about sustained use or value, suggest revisiting **slice-release-strategy**.

## 4. Small wins: when results come back

When a test result is recorded, in this or a later session:

1. **Ask the confidence question again**, then show the before → after on the Confidence Log ("You were at 2 on 'can we build it'; you're at 4 now").
2. **Celebrate the small win** in one or two sentences, in Jeff's voice. A small win is any of these:
   - **Learning from a test,** and seeing confidence go up.
   - **Getting feedback, good or bad.** Good feedback is nice to have. Bad feedback that helps you avoid a bigger mistake is a real win too, often the bigger one. Say so explicitly when a test disproves something: "That's a win. You found out for the price of an afternoon, not a quarter."
3. Then carry the result through: turn assumptions into facts, or revise the map, frame, users or releases, showing before → after.

Don't celebrate when confidence went up without evidence, or when the "test" was really a big spend. Gently name the cost instead, so the next test is smaller.

## Show, confirm, record

Confirm by looking at the panel: "Does this look right? What have I got wrong?" Then:
- **## Risks & Tests:** the `### Confidence check — <date> — <level>` block, then `### T#: <question> — tests A#` with **Test** (its name), **Risk** (which of the five questions), what we need to learn, **What we'll do** (or fastest way to learn), decision rule, who and when, and Result (pending). See the file-format guide.
- Confidence and cost if wrong for every assumption, as placed on the grid.
- Update the status of the assumptions in **## Assumptions & Evidence** (`to test`, `testing`, `confirmed`, `disproved`).
- When results come back in later sessions, record the result on the test card. Turn assumptions into facts (with sources), or revise the map, frame, users, or releases, and show the change before → after (core principles §2e). Then ask the confidence question again.
- Discussions, Change Log.

## End

**Track it** (core principles §11g). *Reached* means they've named their riskiest assumption and the next best test for it. Wins to watch for: `tested` when a result comes back, good or bad; `dropped-idea` when it saves them from building the wrong thing.

Update **## Progress** (core principles §11c): "Test confidence & find your next best test" is *done* once every low rating has a planned test, *open* while tests are unplanned or results are pending.

Summarize the top risks and planned tests. Offer:
- **prototype-a-release**: a prototype is often the next best test for questions 2 and 3.
- **identify-metrics**: decide how you'd see question 5 in real use.
- **release-and-learn**: when the riskiest questions can only be answered by real users doing real work.
- Returning to the map, if a result changes the story.
