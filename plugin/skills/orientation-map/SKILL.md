---
name: orientation-map
description: Helps someone build a high-level orientation map of a whole existing product — summary-level activities across all its users — to understand and explain the product to others, and to see where a new feature fits and what else it touches. Use when someone says "orientation map", "map our whole product", "explain our product", "product overview map", "big picture of the product", "onboard new team members to the product", or "where does this feature fit".
---

# Orientation Map

A high-level view of a whole product. It works at a **higher goal level** than a solution story map — summary-level activities rather than functional steps — so people can see the entire product at a glance. Use it to understand a product, to explain it to others (new team members, stakeholders, other teams), and to see where a new feature fits and what else it might affect.

It's not the backbone of a feature map, and it's not a plan. Keep it at altitude.

## Before you start

Do the **standard start** in `../../shared/core-principles.md` (§0; paths are relative to this skill's base directory). Also read the "goal level" part of `../../shared/story-mapping-concepts.md`.

**Requires:** nothing. An orientation map gets its own file — `<product>.orientation.storymap.md` with `type: orientation` — unless they want it inside an existing map file.

*If the shared files can't be read:* help them do it, don't do it for them; ask one question at a time, with buttons for simple answers; ask → show → confirm → record; nothing they haven't kept goes in the file, and never write "draft" on anything; challenge claims about people, desires, behavior, and technology; and open a first session with "Hi! I'll help you story map your idea the way Jeff Patton would: get the big picture, find the holes in your thinking, and plan small releases that actually work. Where would you like to start?" and four buttons: Learn a bit about stories and story mapping · Take a tour of what this plugin does · Dive in with my own idea · Start in the middle with a skill

## Open

One or two sentences: you'll help them tell the story of their whole product at a high level — who uses it and the big things they do with it — so the product fits on one page. Ask what it's for: explaining the product to someone? Seeing where a new feature fits? Understanding a product they've just inherited? The purpose shapes how much detail to include.

Ask what material exists: product docs, a site map, help-center topics, analytics, an existing backlog. Use them as a parts bin to prompt the conversation; confirm everything.

## 1. The product and its users

- In a sentence or two: what is the product, and what's it for? (Record as a short Big Story; no full canvas needed.)
- Who uses it? List the user types — including admins, buyers who don't use it, other systems, and AI agents — and which are primary. Keep each to a line; separate them by differences that make a difference.

## 2. The big story

Ask them to tell the story of the product's life with its users, at a high level — from first encountering it, to setting up, to the main work people do with it, to sharing, administering, and leaving. Different users often have different stretches of the story; lay them side by side.

Capture **summary-level activities** as verb phrases ("Get set up," "Plan the team's work," "Track progress," "Report to leadership," "Manage billing"). Under each, a few high-level steps if that helps explain it — but no more than needed.

**Hold the altitude.** If they drop into functional detail ("click the export button," "choose a date"), point it out and pull back up: "That's inside 'Report to leadership' — do we need that level here?" Warn when the map grows past what fits on one page.

Challenge: "Do people really do that, or is it what the product was designed for?" "Is that used by most customers or a few?" "Which parts are well used, and which are weak spots?" Mark claims as facts (e.g., from analytics) or assumptions.

## 3. Show, walk, confirm

Show it compactly — users across the top, activities beneath — and walk it: tell the product's story back in a few sentences. Ask what's missing or wrong. Revise until they agree.

## 4. If they're placing a new feature

Ask them to describe the feature in a sentence. Then walk the orientation map together and ask, activity by activity: does the feature live here? Does it touch this — setup, configuration, permissions, notifications, dashboards, reports, billing, support, admin? Mark touchpoints as detail lines like `- touches: new report needed for leadership [D1]` (with D1 added as a discussion). Then suggest mapping the feature's own story with the main path (**frame-the-story** → … → **build-the-backbone**), from when people first encounter the feature to when they get value — not the whole product.

## 5. If they're deciding what to work on next

A map of the product today is a good place to spread out a pile of ideas and complaints (book, ch. 13). Ask for the ones they already have, and hang each under the activity it belongs to: `- idea: …`, `- pain: …`, and `- joy: …` for what people love. Then look for **hot spots** with them:
- Where do ideas and pains pile up?
- Which of those activities happen most often, and matter most to the people who most need to succeed?
- Where's there plenty of pain and nobody has suggested anything?

Don't pick for them, and don't plan here. Ask which one looks most worth understanding, then take that one to **frame-the-story**. The rest stay on the map.

## Record

Front matter `type: orientation`. **## Big Story** — a short product description. **## Users**. **## Story Map** with `Goal level: summary`, activities as `### Activity: … — <who>` and optional high-level `#### Step:` lines. Add assumptions, discussions, Change Log. Show it (see `../../shared/visuals.md`): the web board with `--only map` — it shows as an orientation map (and their Miro board, if they use one).

**Any big map has an orientation view too.** The web board's **Orientation map** button shows any story map as just its backbone, activities with their steps hanging below. Point people to it when a map gets big. Use this skill when they want a product-level map from scratch, at summary level.

## End

**Track it** (core principles §11g). *Reached* means they've confirmed the map of the whole product. Wins to watch for: `found-hole` when they see something the new feature touches that nobody had considered.

Summarize. Offer: **share-to-whiteboard** (orientation maps are great on a team wall), or starting a feature's story with **frame-the-story**.
