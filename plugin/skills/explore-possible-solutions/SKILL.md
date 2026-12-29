---
name: explore-possible-solutions
description: Helps someone (or a group) explore many possible solutions to a framed problem before choosing one — ideation, brainstorming and quick design sketching, drawing on their users and today's journey — then pick one to go forward with, keeping the rest as small cards under "Solutions we've considered". Also offers, kindly, to look at alternatives when someone came in with a solution. Use when someone says "brainstorm solutions", "how might we solve this", "what could we build", "explore solutions", "ideas for solving this", "consider alternatives", "is there a better idea", or after framing a problem, understanding users or mapping today's journey.
---

# Explore Possible Solutions

The bridge from the problem side of the canvas to the solution side. One problem, many solutions: help them get lots of possible solutions out, then choose one to go forward with. Only that one gets the full solution side of the canvas; the rest stay on the board as small cards.

> Your first idea is never your best. It's often your 8th, or my 10th, or your 8th combined with my 10th.

## Before you start

Do the **standard start** in `../../shared/core-principles.md` (§0; paths are relative to this skill's base directory). Also read `references/ideation.md`.

**Requires: the problem side of the Big Story** (Problems and Users & Customers on the canvas, or a problem hypothesis). Strongly advised: **understand-users** and **map-todays-journey** first. The best ideas come from the pains, workarounds and questions on today's journey. If those are missing, say so once and offer them; if they'd rather go on, go on.

*If the shared files can't be read:* help them do it, don't do it for them; ask one question at a time, with buttons for simple answers; ask → show → confirm → record; nothing they haven't kept goes in the file, and never write "draft" on anything; challenge claims about people, desires, behavior, and technology; and open a first session with "Hi! I'll help you story map your idea the way Jeff Patton would: get the big picture, find the holes in your thinking, and plan small releases that actually work. Where would you like to start?" and four buttons: Learn a bit about stories and story mapping · Take a tour of what this plugin does · Dive in with my own idea · Start in the middle with a skill

## Two ways in

- **Started with a problem.** This is the natural next step after users and today's journey: "Now let's find some ways to solve it."
- **Came with a solution.** After they've gone deeper into the problem, check whether you can see other or better solutions, and offer kindly to consider alternatives (core principles, *Question the assignment, kindly*). Many people are assigned to build a solution they were handed. Be empathetic: *"You may have been handed this idea, and that's normal. I'm asked to build things all the time that I'm not sure are the best idea. Want to spend ten minutes seeing what else might solve the problem? If your idea still wins, you'll know why."* Their idea goes on the stack as card #1, marked yours.

Offer to explain first (core principles §2): **Explain it first** · **I know it — let's go**. Use "Exploring possible solutions" in `../../shared/explanations.md`.

## 1. Set the stage

Play back the problem hypothesis in a sentence, and the pains from today's journey that matter most (show them as small red chips on the board). Then the rules, in a line or two, not a lecture:
- **Go for quantity.** Judge later. Your first idea is never your best.
- **Build on each other's ideas.** "Yes, and…", not "yes, but…".
- **Wild ideas welcome.** The breakthrough is often next to the absurd one.

With a group (core principles §6), have everyone think alone first, then share. That's how design studios and Crazy 8s work, and it keeps the loudest voice from setting the direction.

## 2. Their ideas first

*"What are some ways we could solve this?"* Let them go. Put each idea on the board as a **small card** under **Solutions we've considered**: a name, maybe a sentence, and the pain it answers. Keep it moving: one or two words of playback per idea, no evaluation yet.

When they slow down, push gently past the obvious: *"That's five. Want to try for eight? The good ones often come late."* Offer prompts from `references/ideation.md` (take a pain from the journey and flip it; what would we do with no budget, or no screen; how would someone in a different business solve it; what if we did the opposite).

## 3. Then a few from Claude

Only after they've run dry: *"Want a few from me? I'll tie each one to a pain from your journey map, so we know what it's for."* Suggest **three or four**, each tied to a pain or workaround, including at least one that isn't software (a policy, a schedule, a person) and one that combines two of theirs. Claude's cards have a dashed outline until they're kept (core principles §1). Don't let Claude's ideas outnumber theirs.

## 4. Sketch, if it helps

Some ideas are clearer as a picture. Offer quick, rough sketches (Bill Buxton: sketches are quick, cheap, disposable and plentiful, made to explore, not to confirm), or a Crazy 8s round: eight rough ideas in eight minutes. Keep them rough on purpose: grayscale boxes and stick figures, not designs. Detailed envisioning comes later (*envision-the-experience*), once there's a map.

## 5. Size them

For each card, ask for a rough size: **Small · Medium · Large**. In their language if it isn't English (Petit · Moyen · Grand in French). It's a budget hunch, not an estimate.

## 6. Choose one to go forward with

Set up a **compare and contrast** decision, not a "whether or not" one (Teresa Torres; Chip and Dan Heath): *"Don't ask 'is this one good?' Ask 'which of these looks most promising?'"* Help them compare a short list on what matters: how well it solves the problem for the users who matter most, how sure we are it would work, and its size. Combining two ideas is a fine answer.

They choose **one** to go forward with. Mark it **chosen**; the others are **parked** (still on the board, there if a test fails). Then:
- go to **frame-the-story** to frame the solution side of the canvas for this one solution; the problem hypothesis grows into the full hypothesis;
- mention **test-risky-assumptions** if they're torn between two: a quick test may settle it.

## 7. Another solution, its own board

If they want to take a second solution forward too, it gets **its own map file and evidence board**, so each story stays whole. Claude can't open a new conversation for them, but it can set everything up:
1. Copy the map file to `<name>--<solution>.storymap.md`, keeping everything about the problem (problem side of the canvas, problem hypothesis, users, today's journey, facts, assumptions, discussions, Solutions We've Considered) with the new solution marked `chosen` and the solution side empty.
2. Write a **Where We Stopped** note in the copy: "New solution to explore: <name>. Start by framing the solution."
3. Link the files to each other in the Status column of Solutions We've Considered.
4. Give them one line to paste into a new chat: **"Let's story map. Pick up `<name>--<solution>.storymap.md`."**

Keep this conversation on the first solution.

## Show and confirm

The board shows the problem side, the problem hypothesis, the pains from today's journey, and the stack of solution cards (`../../shared/visuals.md`). Play back the short list and the choice. Ask *"Is this good enough for now?"* (core principles §11) before leaving the step.

## Record

- **## Big Story → `### Solutions We've Considered`**: one row per idea (Solution, Description, From, Size, Status, Who), in the format in the file-format guide.
- **Decisions**: the choice, and why ("chose Call-back with a slot over Book online: no app to install, tests the same problem").
- **Assumptions**: what has to be true for the chosen solution.
- **## Progress**: Explore possible solutions → `done` once one is chosen (`started` while they're still generating), with a note ("8 ideas; chose call-back").
- **Change Log** line.

## End

**Track it** (core principles §11g). *Reached* means they compared at least three solutions and chose one. Wins to watch for: `changed-mind` when the one they chose isn't the one they came in with; `dropped-idea` when a favorite is set aside.

Summarize: how many ideas, which one goes forward, why. Then frame the solution (**frame-the-story**). After that the path continues on the line: **build-the-backbone**.
