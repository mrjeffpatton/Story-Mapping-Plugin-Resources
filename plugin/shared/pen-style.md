# The House Pen Style — pen style v1

*Frozen 2026-11-29 and approved by Jeff Patton.*

This is how the plugin draws people on user-type and user-profile cards. It comes from Jeff's own pen drawings and his sketch of a woman's face. `scripts/jeff_figures.py` draws it, and all the constants below live at the top of that module. Proto-personas, design comics and storyboards use the manga house art style instead (`art-style.md`).

## Which style where

| What | Style |
|---|---|
| User type cards (people) | Pen style: stick figure (`stick()`) |
| User profile cards | Pen style: head and shoulders (`profile_face()`) |
| Proto-persona cards | Manga house art (`art-style.md`) |
| Design comics, storyboards, people in UI scenes | Manga house art |
| Systems and AI agents | Droids, unchanged |

On a Claude Whiteboard, pen figures are placed as pen strokes made by `to_strokes()`, never as uploaded pictures, so they show without a frame. This is Jeff's own drawing style placed by a script, not Claude drawing people freehand.

## Tailor every figure, then check the direction

- **Make each figure fit the person being imagined.** Pick the pose, prop and hair that say who they are: the nurse gets the clipboard, the teen gets headphones, the grandparent gets the cane. Make one choice per figure, not a costume.
- **When the figure needs real choices,** for example a likeness from a description, a new pose, or a group, draw two or three options (A, B, C). Then stop and ask: "Is this the right direction? Which do you like best?" Wait for the answer before drawing more. Jeff's lean: A and B usually win, and C that pushes too far gets silly.

## The look in one line

Few, confident, slightly wobbly black pen lines. Grey only as loose scribble. Solid black only where Jeff uses it: stick-figure heads and torsos, eyes, a dark lower lip, a goatee, and small props.

## Two kinds of figure

**User types are stick figures.**
- Solid black oval head and solid tapered torso.
- Thin wobbly arms.
- Doubled legs: two lines side by side, with a hairline gap.
- One pose, and at most one prop, says who they are.
- Add one piece of context (a car body, an IV stand) only when the role wouldn't read without it. Today that's the driver and the nurse.
- A group means separate people, not one clump.

**Profiles are head and shoulders.**
- An open outline head with sloping shoulders, a neck and a small V collar.
- Hair is **one closed silhouette** that frames the face, often with a centre part.
- Lively face:
  - short curved brows
  - small upright oval eyes
  - a long one-stroke nose that hooks at the bottom
  - a lopsided smile with a dark lower lip
  - little ears

## Constants (120 × 132 viewBox for faces; stick figures are 192 tall)

| What | Value |
|---|---|
| Ink | `#1a1a1a` |
| Grey (scribble only) | `#cfcfcf` |
| Outline (head, hair silhouette, shoulders) | 3.4 |
| Features (brows, nose, mouth, ears) | 2.6 (fine marks 2.2) |
| Grey scribble stroke | 5.0, about 4.3 apart, rising at 58° |
| Stick limbs | 4.0 |
| Prop outline | 3.0 |
| Wobble | outlines 0.55, features 0.22, limbs 1.0 (slow sine noise plus a little tremor, tapered at the ends) |
| Proportions | eye line at y 60, chin at y 94, crown at y 22, cheek half-width 20, mouth 62% of the way from eyes to chin |

## Rules

- **Grey is a loose diagonal scribble, never a fill.** It goes in the lower sides of long hair, the crown of short hair, and inside beards.
- **Grey, white, blond or light hair gets no scribble.** Draw the outline only.
- **One shape per hair mass.** Texture comes from:
  - a few ink marks inside (curl arcs)
  - the edge itself (overlapping cloud arcs for curls)
  - for braids, individual ropes
  - never from many stray strands
- **Beards:**
  - Full beard: one outlined shape with grey scribble inside; it becomes the jaw line.
  - Goatee and moustache: solid black.
- **Headscarf:**
  - One shape, with the face opening as the jaw line.
  - No ears, no neck.
  - A clean hem across the chest and one fold line.
- **Props:**
  - Outlined, and knocked out so whatever is behind them disappears.
  - Small props (earcups, phone, mic tip, keyboard, shipping label) are **solid black**, with a white highlight on profiles, so they survive at card size.
  - On a small, crowded card, use the corner icon tag instead (`prop_tag=True`).
- **Hands, the way Jeff draws them:** outlined arm, square-loop fist. Use them when they help the story (waving, pointing, a fist, holding something). Otherwise leave them out.
- **Likeness from a description:**
  - Start from the house face and change only what the description says.
  - Then exaggerate: either nudge the 2–3 most distinctive measurements (A), or push the single boldest trait (hair, beard, glasses, grin) and simplify the rest (B).
  - When it isn't clear which suits the face, show both.
  - Teens and kids get bigger eyes, a shorter face and a higher forehead.
- **Same name, same drawing.** The seed comes from the name.

## Don'ts

- No solid grey areas.
- No shading on faces.
- No gradients.
- No outline around grey.
- No regular rows of identical curls; they read as curlers.
- No ties or other signature features of known comic characters.
- No drawing from photos of real people. Work from a feature description.

## On the Claude Whiteboard

Whiteboard pens can't fill. `to_strokes()` handles this:
- Every solid area becomes a tight zig-zag scribble running along its long axis, the way Jeff fills his own stick torsos.
- Thin areas (eyes, lips) become one fat stroke.
- Strokes come out as `{x, y, points: [relative x, y …], width, color}`.
- Knock-outs are applied geometrically, so strokes and SVG match.

## Experimental alternative style: X2, mid-century flat

*Not yet approved for use. Jeff's favourite of the alternatives, still being explored. Offer it only if Jeff turns it on.*
- **Flat geometric shapes** in a small palette:

  | Use | Colour |
  |---|---|
  | Cream background | `#efe6d2` |
  | Mustard disc behind the head | `#ecc77a` |
  | Teal | `#2f7d78` |
  | Coral | `#d8613f` |
  | Ink | `#22282c` |
  | Grey hair | `#bdb6a6` |
  | Skin tones | `#f0caa6`, `#dba67c`, `#b07a52`, `#7d5237` |

- **No outlines around shapes.**
- **Features in a thin ink line (1.8),** printed slightly off-register: offset by (+1.8, −1.1).
- **Small touches:** a coral triangle mouth and coral cheek dots.
- **On the Whiteboard,** colour areas become dense colour zig-zag strokes and look almost the same. Drop the cream background on busy boards.
- **In code:** `x2_face(hair=, facial_hair=, glasses=, age=, expression=, skin=, shirt=, props=)` and `x2_stick(pose)`.
