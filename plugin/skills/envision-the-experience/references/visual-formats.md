# Visual Formats

All three formats are a single self-contained HTML file with inline SVG and CSS. People and scenes are drawn in the house art style, in full color; UI screens are rough grayscale wireframes. Rough and friendly screens beat polished ones. These visuals exist to build shared understanding, and to let people notice what's missing.

## Shared style

**People and scenes use the plugin's house art style.** Read `../../../shared/art-style.md` before drawing: thick black outlines, bright flat color, big expressive reactions, heads on the shoulders, hand-lettered comic capitals in speech balloons and captions, and bold sound effects. Each user looks the same as on their profile card.

- Paper background (`#faf8f3`) around the panels; inside them, the house palette.
- No gradients and no shadows beyond a hint. Screen and UI text stays in a plain sans font.
- Every panel or screen has a small label: `Activity › Step` from the map.
- A header with the title, user, device, and scope (all / R1 / one activity), and a footer: "Rough visualization of `<name>.storymap.md` — not a design spec."
- Put an "Invented details" box at the end listing everything not in the map.
- Responsive grid: 3 panels per row on wide screens, 1 on phones.

## 1. Design comic

A comic book of the experience: the person in their world.

- 6–12 panels, following the map left to right. One panel per activity, plus extra panels for key moments (the problem, the recovery, the payoff).
- Each panel: a scene in SVG in the house art style — the user and others drawn as house-style characters (never stick figures), simple props (phone, desk, door, car, clock), a speech balloon in hand-lettered capitals with a short line, a caption box in the same lettering, and the occasional sound effect when something goes wrong.
- Show emotion big: wide eyes, sweat drops, speed lines, sparkles when it works.
- Include the device where it's being used, drawn simply — a rounded rectangle phone with a tiny screen sketch.
- First panel sets the scene (who, where, what's going on). Last panel shows the outcome — the value they got.
- Humor welcome when true to the user: a caption, a sign, or a screen message with a small joke in the plugin's voice. One per panel at most.

## 2. UI storyboard (screens)

Rough screens for every activity and some of the big steps inside.

- Frame each screen in the device chosen: phone (≈ 280×560), tablet, or browser window (≈ 640×400) drawn as an SVG or CSS outline.
- Wireframe style: gray boxes for images, lines for text, real labels only for headings, buttons, and key content. Use realistic sample content from the persona/story (names, dates), not lorem ipsum.
- Below each screen: the step label and 1–2 sentences on what the person does there.
- Use arrows or numbered sequence between screens to show the flow.
- Show at least one "what goes wrong" screen (error, empty state, recovery) if the map has `[recover]` cards.
- For voice or non-screen products, show a script panel (what the person says / what the system says) instead of a screen.

## 3. Storyboard (narrative + visuals)

The fullest way to make it real.

- Split the narrative into beats, one per panel (about 8–16).
- Each panel: a visual on top (a comic scene in the house style, a grayscale wireframe screen, or both side by side) and the narrative text for that beat below, in a readable size.
- Keep the map label on each panel so people can trace story ↔ map.
- If there's no saved narrative, write short captions from the map as you go and say so.

## Checks before sharing

- Every activity in scope appears at least once.
- Panels follow the map's left-to-right order.
- The person faces a problem and recovers; the story ends with value.
- The "Invented details" list is complete.
- It renders: open or screenshot it if possible. If a browser isn't available, at least validate the HTML structure.
