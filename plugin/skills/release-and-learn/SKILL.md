---
name: release-and-learn
description: "Helps someone release a slice of their story map to real users doing real work and learn from it: who gets it first, the metric that matters, instrumentation and spot checks, what happened vs. what was expected, then updating confidence, the map and the release strategy. Every release loops back to the release strategy. Use when someone says \"release\", \"we shipped\", \"we launched\", \"early adopters\", \"what did we learn\", or \"how did R1 go\"."
---

# Release and Learn

A release is used by **real users to do real work**. That's what makes it different from a prototype or a test. Prototypes and pretend releases are *testing before investing* (**test-risky-assumptions**). This skill is for the real thing, and for learning from it.

The most important fact to carry through: **once you release and learn, your release strategy will change, and it always should.** Every pass through this skill ends back at the release strategy.

## Before you start

Do the **standard start** in `../../shared/core-principles.md` (§0; paths are relative to this skill's base directory).

**Requires: a release in ## Releases** that's built, or close enough to release. If there's none, say so once and offer **slice-release-strategy**, or **test-risky-assumptions** if what they want is feedback on a prototype.

*If the shared files can't be read:* help them do it, don't do it for them; ask one question at a time, with buttons for simple answers; ask → show → confirm → record; nothing they haven't kept goes in the file, and never write "draft" on anything; challenge claims about people, desires, behavior, and technology; and open a first session with "Hi! I'll help you story map your idea the way Jeff Patton would: get the big picture, find the holes in your thinking, and plan small releases that actually work. Where would you like to start?" and four buttons: Learn a bit about stories and story mapping · Take a tour of what this plugin does · Dive in with my own idea · Start in the middle with a skill

## Open

In one or two sentences: you'll get this release into real people's hands, decide how you'll know what happened, and then let what you learn reshape the plan. Pick the release with buttons (default: the one being built). Show its lane on the map and its row on the progress map.

## 1. Who gets it first

Start from the release's target users and decide who actually gets it first. For example, "30 Riverside partner families" or "two clinics." For a **release to learn**, suggest a small group of customer development partners: people who'll really use it and talk to you. Nail it before you scale it.

Agree on how they'll get it, and how you'll stay in touch.

## 2. What we're watching for

Restate the release's **one metric that matters** and any supporting metrics from **## Measures**. For each, state its **direction** ("bookings made online — increase a lot"), and a target only if one was set.

For a release to learn, a target is a guess. Say kindly that being way off, or finding out you measured the wrong thing, is still learning.

If there's no metric for this release yet, do a short pass of **identify-metrics** first.

## 3. Make sure you can see it

- **Instrumented metrics:** confirm they were actually built in and are recording. Instrumenting is part of building, and it's easy to forget. If something's missing, add it as a card on the map, tagged `[added]`.
- **Spot checks:** plan who you'll talk to, what you'll watch for and ask about, and when (for example, "call 5 families after their first online booking, in week 2"). Spot checks give less data than instrumentation, but they show what happens outside the product.
- **Observation:** anything you can only learn by watching.

## 4. Release, then record what happened

When they come back with results, often in a later session:
- Record results against each metric's direction (and target, if any).
- Record what people actually did and said, especially **surprises**: what they did that you didn't expect, what they asked for, and where they gave up.
- Bad news is valuable. Say so.

## 5. What we learned, and what changes

1. **Confidence:** ask the five questions again (or just the ones this release was about) and show the before → after. Celebrate the small win, as described in **test-risky-assumptions**. Learning is the win, good or bad.
2. **Assumptions:** mark them confirmed or disproved, with evidence.
3. **The map:** add the new cards, changes and recover steps that real use revealed. Show before → after.
4. **Loop back to the release strategy.** Every time, ask: what should the next release be now? Keep going, adjust the next release, or rethink it. Revise **## Releases** with them (**slice-release-strategy**). On the progress map, the loop arrow goes from "Release and learn" back to "Create your release strategy."

## Show and confirm

Confirm on the evidence board: the release lane with its results, the measures board with what was seen, and the Confidence Log trail. Ask: "Is this what happened? What did I miss?"

## Record

- **## Releases:** for this release, add Released (date, to whom), Results (per metric), Surprises, and Decision (keep going / adjust / rethink).
- **## Measures:** add results to each metric.
- **## Risks & Tests:** a new confidence check.
- **## Assumptions & Evidence:** statuses and evidence.
- **## Story Map:** new or changed cards, tagged `[added]`.
- Decisions and the Change Log.

## End

Update **## Progress** (core principles §11c): "Release and learn" is *done* for this release once results are recorded and the release strategy has been revisited. Move "now" back to "Create your release strategy", and mark that step *open* until the next release is re-planned.

Offer the usage note for Jeff, once per idea (core principles §11d).

Always offer **slice-release-strategy** to re-plan the releases. Also offer **identify-metrics** (if they learned they were measuring the wrong thing), **envision-the-experience** (to picture what changes), or **test-risky-assumptions** (for new questions the release raised).
