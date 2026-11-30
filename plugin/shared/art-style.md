# The House Art Style

Proto-persona pictures, design comics, storyboards, and the people in UI-screen scenes use this original house style. It was agreed with Jeff Patton on 2026-11-26. Since 2026-11-29, user types and user profiles use Jeff's own pen style instead (`pen-style.md`).

**The style:** indie manga comedy meets flat-color pop. It's playful and expressive, and it stays readable at small sizes.

It's an original style. Never imitate a specific comic series, artist, studio, or character, even when asked; offer the house style instead.

## Rules

- **Thick black outlines.** About 4–4.5 px on figures at a 200 px panel scale, around 3.5 px on 120 px portraits. Outline color `#111`.
- **Bright, flat color.** No gradients, shading, or textures. A darker flat tint is fine for a neck shadow.
- **Big, expressive reactions.** Large eyes with a white highlight dot, plus sweat drops, speed lines, sparkles, and sound effects. Characters react big when things go wrong and beam when they work.
- **Heads sit on the shoulders.** A short, visible neck joins the head to the body. Heads never float.
- **The same character looks the same everywhere.** Keep hair, skin, and shirt color consistent between the profile card and every comic panel, so the person in the comic is clearly the person on the card.
- **Lettering:**
  - **Dialogue** goes in white speech balloons with a thick outline and a tail, in hand-lettered comic capitals: Comic Neue Bold, falling back to Comic Sans MS / Chalkboard SE.
  - **Captions** use the same lettering in white boxes with a thick outline, for example `STEP 3: FIND FORM`.
  - **Sound effects** use a bold display lettering, Bangers (fallback Impact), in red `#E2463B` with a thin black outline, for example `ARGH!`.
  - **Text on screens and devices** stays in a plain sans font, since it's the product's UI and not comic lettering.
- **Jokes in the panels.** Captions, signs, labels on things, and screen messages are good places for a small, kind joke in the plugin's voice (see the core principles). Don't pile them on: one per panel at most.

## Palette

| Use | Color |
|---|---|
| Outline / ink | `#111` |
| Blue (shirts, caption pills) | `#2E5BFF` |
| Coral (backgrounds) | `#FF7A59` |
| Yellow (panel backgrounds, sparkles) | `#FFD23F` / `#FFE27A` |
| Peach (card backgrounds) | `#FFE3D3` |
| Red (sound effects) | `#E2463B` |
| Sweat drop | `#9AD0F5` |
| Skin tones | `#F6D3B3`, `#F2C29B`, `#E0A878`, `#C68856`, `#8D5B3A` |
| Hair | `#3B2A20`, `#1E1E1E`, `#8A4B22`, `#D9A441`, `#6B6B6B` |

Vary skin, hair, and clothing across a cast so the users look like the real range of people the team serves.

## Where it's drawn

- **Proto-persona pictures** are drawn by `scripts/render_map.py` (`house_face`), consistent for each user's name. A person's own chosen picture always replaces the drawing.
- **User types and profiles** use the pen style (`pen-style.md`), not this style.
- **Design comics, storyboards, and UI scenes** are drawn by Claude in this style. Use Claude Design when it's available, as a Design canvas the person can keep, otherwise the HTML view. Reuse each user's colors from their persona picture.
- **Claude Whiteboard doesn't let Claude draw people freehand.**
  - Put the design comic on a Design canvas, and add a link card to it inside the Envision the experience section of the board.
  - A persona's Picture square gets Jeff's pen head (as strokes), with a link to the manga picture in the HTML view.
- The lettering fonts come from Google Fonts. Where a tool can't load them, the fallbacks apply.

## Reference art

A profile picture and a comic panel of the same character. Use it as the target look; don't copy the scene.

```svg
<svg width="100%" viewBox="0 0 680 330" xmlns="http://www.w3.org/2000/svg">
<style>@import url('https://fonts.googleapis.com/css2?family=Bangers&amp;family=Comic+Neue:wght@700&amp;display=swap'); .letter{font-family:'Comic Neue','Comic Sans MS',cursive;font-weight:700;letter-spacing:0.5px} .sfx{font-family:'Bangers','Impact',sans-serif;letter-spacing:1px}</style>
<rect x="40" y="20" width="220" height="250" rx="12" fill="#FFE3D3" stroke="#111" stroke-width="4"/>
<circle cx="150" cy="155" r="75" fill="#FF7A59"/>
<path d="M95 266 Q95 200 150 190 Q205 200 205 266 Z" fill="#2E5BFF" stroke="#111" stroke-width="4.5" stroke-linejoin="round"/>
<path d="M139 178 L139 196 Q150 204 161 196 L161 178 Z" fill="#E3AE84" stroke="#111" stroke-width="3.5" stroke-linejoin="round"/>
<circle cx="150" cy="152" r="40" fill="#F2C29B" stroke="#111" stroke-width="4.5"/>
<path d="M110 148 Q112 104 150 106 Q188 104 190 148 L178 128 L168 142 L156 120 L144 140 L132 122 L122 142 Z" fill="#3B2A20" stroke="#111" stroke-width="3.5" stroke-linejoin="round"/>
<ellipse cx="136" cy="160" rx="6.5" ry="9.5" fill="#111"/><ellipse cx="164" cy="160" rx="6.5" ry="9.5" fill="#111"/>
<circle cx="134" cy="156" r="2.4" fill="#fff"/><circle cx="162" cy="156" r="2.4" fill="#fff"/>
<path d="M138 178 Q150 190 162 178" fill="none" stroke="#111" stroke-width="4" stroke-linecap="round"/>
<path d="M210 96 L214 106 L224 110 L214 114 L210 124 L206 114 L196 110 L206 106 Z" fill="#FFD23F" stroke="#111" stroke-width="3" stroke-linejoin="round"/>
<rect x="56" y="32" width="120" height="26" rx="13" fill="#2E5BFF" stroke="#111" stroke-width="3"/>
<text class="letter" x="68" y="50" style="fill:#ffffff;font-size:13px">DANA, THE FIXER</text>
<rect x="290" y="20" width="350" height="250" fill="#FFE27A" stroke="#111" stroke-width="4.5"/>
<g stroke="#111" stroke-width="2.5" stroke-linecap="round"><line x1="298" y1="130" x2="336" y2="140"/><line x1="298" y1="175" x2="336" y2="172"/><line x1="298" y1="222" x2="338" y2="207"/></g>
<text class="sfx" x="300" y="108" style="fill:#E2463B;font-size:24px;stroke:#111;stroke-width:1">ARGH!</text>
<path d="M345 266 Q345 190 400 180 Q455 190 455 266 Z" fill="#2E5BFF" stroke="#111" stroke-width="4.5" stroke-linejoin="round"/>
<path d="M389 168 L389 186 Q400 194 411 186 L411 168 Z" fill="#E3AE84" stroke="#111" stroke-width="3.5" stroke-linejoin="round"/>
<circle cx="400" cy="142" r="40" fill="#F2C29B" stroke="#111" stroke-width="4.5"/>
<path d="M360 138 Q362 94 400 96 Q438 94 440 138 L428 118 L418 132 L406 110 L394 130 L382 112 L372 132 Z" fill="#3B2A20" stroke="#111" stroke-width="3.5" stroke-linejoin="round"/>
<ellipse cx="386" cy="150" rx="9" ry="11" fill="#fff" stroke="#111" stroke-width="3.5"/><ellipse cx="414" cy="150" rx="9" ry="11" fill="#fff" stroke="#111" stroke-width="3.5"/>
<circle cx="386" cy="151" r="2.6" fill="#111"/><circle cx="414" cy="151" r="2.6" fill="#111"/>
<path d="M386 172 Q393 166 400 172 Q407 178 414 172" fill="none" stroke="#111" stroke-width="4" stroke-linecap="round"/>
<path d="M352 112 Q360 125 352 132 Q344 125 352 112 Z" fill="#9AD0F5" stroke="#111" stroke-width="3"/>
<path d="M498 104 L452 132 L516 110" fill="#fff" stroke="#111" stroke-width="3.5" stroke-linejoin="round"/>
<ellipse cx="545" cy="80" rx="86" ry="36" fill="#fff" stroke="#111" stroke-width="3.5"/>
<path d="M500 106 L518 108" stroke="#fff" stroke-width="5"/>
<text class="letter" x="545" y="76" text-anchor="middle" style="fill:#111;font-size:14px">WHERE DID THEY</text>
<text class="letter" x="545" y="94" text-anchor="middle" style="fill:#111;font-size:14px">HIDE IT NOW?!</text>
<rect x="490" y="150" width="120" height="80" rx="6" fill="#ffffff" stroke="#111" stroke-width="4"/>
<rect x="500" y="160" width="100" height="10" rx="2" fill="#FF7A59"/>
<text x="503" y="194" style="fill:#111;font-family:sans-serif;font-size:12px">Form not found</text>
<rect x="500" y="204" width="60" height="8" rx="2" fill="#2E5BFF"/>
<rect x="538" y="232" width="24" height="12" fill="#111"/>
<rect x="300" y="30" width="134" height="24" fill="#fff" stroke="#111" stroke-width="3"/>
<text class="letter" x="308" y="47" style="fill:#111;font-size:13px">STEP 3: FIND FORM</text>
</svg>
```
