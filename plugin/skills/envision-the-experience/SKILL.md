---
name: envision-the-experience
description: "Helps someone envision using their solution, in rising fidelity: a narrative told from the map, a design comic, then realistic UI screens. Finds what the map, users or frame are missing. Any time; after the release strategy, aim it at a release. Use when someone says \"envision\", \"tell the story\", \"narrative\", \"design comic\", \"storyboard\", \"UI screens\", \"wireframes\", \"show me what it looks like\", or \"make it real\"."
---

# Envision the Experience

Part of **making it real**. Help them see and hear what it will be like for a real person to use what they're imagining. There are three ways, in rising fidelity:

1. **Text narrative or scenario.** The map's story told in words, start to finish, like a chapter of a novel. It's the fastest way to hear whether the map holds together.
2. **Design comic.** Adds people: panels of a person in their world using the solution, sometimes with rough screens. It shows the human side: where they are, how they feel, what they're doing.
3. **UI screen designs.** Tightened, realistic screens for each activity and key step. They show the product side.

Envisioning can happen **any time** in the process, and it gets better as it goes: later there are more details to draw on. **After the release strategy, aim it at one release** ("what R1 will be like for Dana") rather than the whole map. Drawing screens and scenes often changes the map. That's the point.

## Before you start

Do the **standard start** in `../../shared/core-principles.md` (§0; paths are relative to this skill's base directory). Also read `references/visual-formats.md` and `../../shared/art-style.md` (people in comics use the manga house art style).

**Requires: Backbone.** A narrative works from a backbone. Comics and screens are richer with an expanded map. If details are thin, say so, offer to go ahead anyway, and offer to come back and enrich it later.

*If the shared files can't be read:* help them do it, don't do it for them; ask one question at a time, with buttons for simple answers; ask → show → confirm → record; nothing they haven't kept goes in the file, and never write "draft" on anything; challenge claims about people, desires, behavior, and technology; and open a first session with "Hi! I'll help you story map your idea the way Jeff Patton would: get the big picture, find the holes in your thinking, and plan small releases that actually work. Where would you like to start?" and four buttons: Learn a bit about stories and story mapping · Take a tour of what this plugin does · Dive in with my own idea · Start in the middle with a skill

## Open

One or two sentences: you'll help them picture what it's really like to use this, so they can judge whether it holds together. Offer the three, with buttons: **Tell it as a story** · **Design comic** · **UI screens** · **All three, in order**. If they're unsure, start with the narrative: it's cheapest, and it feeds the other two.

**Mention Lovable once,** when screens come up: "Some people use Lovable to turn screens like these into a working, clickable prototype. If you connect it, I can help you write the prompt from this map." Check for a Lovable connector first. If there is one, offer to use it; if not, say it can be connected.

## Gather what you need

Ask only what's missing, one at a time:
- Which user's story? Default to the primary user or their persona.
- What device or setting: phone, computer, tablet, kiosk, voice, in a vehicle, something else? Don't assume.
- Which version: everything in the map, **a specific release** (the default once releases exist), or the "best" options?
- For the narrative, tone: straight, or with a little humor? Default to warm and lightly funny.
- For screens: any existing product, brand, or design system to echo?

## 1. The narrative

- Follow the map **left to right**, activity by activity. Every activity should appear; most steps should.
- Make it **realistic and specific**: a named person (the persona if there is one), a real situation, concrete details such as times, places, what they see on screen and what they're thinking.
- Show the person **hitting a problem and overcoming it**, using a `[recover]` path from the map if there is one.
- Show the person **reaching their goal and really getting value**. End on the outcome from the frame (or the release's target outcome).
- Make it **fun to read**. For extra credit, some humor that's true to the user.
- Length: roughly 400–900 words, unless they ask otherwise.
- You may invent a small detail to keep the story flowing, but **mark it**, in a short list after the narrative: "Things I made up that aren't in the map: …". Never quietly add features.

**Offer to read it aloud:** "Would you like to hear it read aloud?" If yes:
1. **Default:** save the narrative, then generate `render_map.py <file> --only narrative`. It's a page with a **Read it to me** button (play, pause, speed, voice) using the computer's built-in voice. In a group, someone presses play and the room listens.
2. **On a Mac** linked to this chat with a shell: offer an audio file too: `say -f narrative.txt -o narrative.aiff`.
3. **Voice mode:** in the Claude app, they can switch to voice mode and ask Claude to read it.

## 2. The design comic

- **Mirror the map.** Panels follow the map left to right, each labeled with the activity or step it shows. Pair each panel with a line from the narrative when there is one; that makes it a storyboard.
- **Manga house style, in color** (`../../shared/art-style.md`): bright flat color, thick outlines, big reactions. The person in the comic looks like their persona card. Never stick figures or grayscale people in a comic.
- **Make it on a Design canvas** when the Design type is available: one artboard per panel, in story order, so they can keep it, adjust it and share it. Otherwise make `<name>.comic.html` next to the map file.
- **On Miro, FigJam or Mural,** put a link card to the comic in the **Envision the experience** section, with a line saying what it shows.
- **On the web page, show the comic itself, not just a link.** It's flashy and fun, and it should impress people. Save the panels beside the map file as `<name>.comic.html`: one `<section class="panel" data-title="3 · Choose the child and reason">` per panel, 520×420, inline SVG and CSS only, no scripts. `render_map.py` puts every panel on the HTML board (click one to see it full size). Update this file whenever the comic changes. `shared/examples/clinic-booking.comic.html` is an example.
- Before you draw a whole comic, draw **one panel two or three ways** (A, B, C) when the look is new to them, and ask: "Is this the right direction? Which do you like best?" Wait for the answer.

## 3. UI screen designs

- One screen for each activity and a few of the big steps inside, in story order, labeled with the activity or step.
- **Tighter and more realistic than a sketch:** real labels, real-looking content from the map (names, times, choices), sensible layout for the device. Keep brand polish light unless they have a design system to echo; polish invites debates about colors and fonts instead of the experience.
- Put each screen beside its step in the **Envision the experience** section of the board, with a pill saying which release it's scoped to.
- Make them as artboards on a Design canvas when available; otherwise `<name>.screens.html`. For something clickable, use **prototype-a-release**, or Lovable if they've connected it.

## Rules for all three

- **Call out inventions.** Every screen element or scene detail that isn't in the map is a design guess. List them after presenting ("Things I had to invent: …") and never slip them into the map without confirmation.
- Inline SVG/CSS only, no external assets except the house lettering fonts. No photos of real people, no copyrighted characters, art styles, or brands they don't own. If they ask for the look of a specific comic or artist, say kindly that the plugin draws in its own house style and offer that.
- Check it renders before sharing (open it or screenshot it if you can).

## Review it together

1. Ask: Does this make sense? Does it sound and look like your users? What's wrong or missing?
2. Point out, briefly, anything that felt thin, inconsistent, or unbelievable while you made it ("I had to invent how she knew the appointment was confirmed — the map doesn't say").
3. Challenge anything inconsistent with the users or frame ("This screen has 14 fields; earlier we said she does this one-handed on a bus").
4. **Tell them when changes ripple** (core principles §2e). If feedback adds, removes or reorders steps, or changes the user models or the frame, list those changes and ask whether to make them. Make only what they confirm.
5. Capture new assumptions, especially about behavior ("they'll notice this banner") and technology ("we can auto-detect this").

## Record

- The narrative under **## Narrative** (or, if long, in `<name>.narrative.md` next to it, with a link).
- Comics and screens under **## Experience**, each with its link, what it shows, and the release it's scoped to.
- **On the cards' backs:** a `looks like:` line on each card a screen or panel shows, pointing to it (e.g. `- looks like: screens/slots.png`), so flipping the card shows what it looks like.
- Confirmed map, user and frame changes in their sections; assumptions; discussions; a Change Log line.
- Update **## Progress** (core principles §11c): "Envision your solution" is *done* once they've reviewed at least a narrative or comic for the release being built, *open* while it's unreviewed or aimed at an older version of the map.
- Offer to regenerate the evidence board.

## End

**Track it** (core principles §11g). *Reached* means they've reviewed a narrative, a comic or screens. Wins to watch for: `found-hole` or `changed-mind` when seeing it changes the map.

Offer what's next:
- The next level of fidelity (narrative → comic → screens), or aiming it at a release.
- **expand-the-map**, if it exposed holes.
- **identify-metrics**: seeing the screens sharpens what to measure.
- **prototype-a-release** (or Lovable): make the screens clickable and test them with people.
- **slice-release-strategy**, if the map is expanded and ready.
