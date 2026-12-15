# The opening, the tour, and starting in the middle

People were bouncing from the plugin: they could ask what story mapping is, but they didn't have an idea to start on. So the opening offers four ways in, and the tour shows what the plugin does without needing an idea, then helps them find one.

Paths like `shared/…` are from the plugin's root folder (`../../shared/…` from the guide skill). Everything here follows the core principles: one question per turn, buttons for simple answers (at most four; people can always type), short paragraphs with a **bold headline** and one pull quote, and a little humor (§4).

## The opening

If there's no map file yet, or they're new to the plugin, open with exactly this, before anything else:

> "Hi! I'll help you story map your idea the way Jeff Patton would: get the big picture, find the holes in your thinking, and plan small releases that actually work. Where would you like to start?"

Buttons:
1. **Learn a bit about stories and story mapping**
2. **Take a tour of what this plugin does**
3. **Dive in with my own idea**
4. **Start in the middle with a skill**

Someone coming back with a map file skips this and picks up where they stopped (core principles §0).

- **Learn** → "Teach just enough" in the guide skill (§3), with Jeff's pictures threaded through it. End with the other three choices as buttons, so learning never becomes a dead end.
- **Tour** → *The tour*, below.
- **Dive in** → the evidence board and the basic flow (core principles §5, steps 1 to 4). The "how to begin" question gets a third button: **Actually, I don't have an idea yet**, which goes to *The idea finder*.
- **Start in the middle** → *Starting in the middle*, below.

## The tour

### Show the board as a web page

The tour uses the plugin's sample, **Clinic Booking**: a group of family clinics wants parents to book a sick visit from their phone instead of waiting 15 to 25 minutes on hold. Its files are in `shared/examples/`: `clinic-booking.storymap.md` and `clinic-booking.comic.html` (the design comic's panels).

Render the whole board as a web page, and show it for the whole tour:

```
python3 shared/scripts/render_map.py shared/examples/clinic-booking.storymap.md -o <working folder>/clinic-booking-tour.html --focus progress --no-glow
```

Publish it as an artifact where the session can (it's a page they'll look around), otherwise send or open the HTML file. Never on Miro or another board, and never ask which board they want: that question belongs to their own idea. The tour **never creates a map file** and never writes to the sample.

**Keep the board in step with what you're saying, at every stop, starting with the first.** Before you describe a stop, move the board to it: render the page with `--focus <part>` (below) and update the published page, or open the new file, so it opens right at that section. Then talk. This still applies after they've scrolled around on their own, and Back, Next and Jump to the end move the board too. **Never ask them to check the display** ("Does the Users section show up now?"). If the board truly can't be moved on this surface, say so once, and at each stop name the section to look at ("scroll down to **Users**").

| Stop | `--focus` |
|---|---|
| Payoff (the whole board) | `progress` |
| 1 Frame | `frame` |
| 2 Users | `users` |
| 3 Map | `map` |
| 4 Details | `details` |
| 5 Releases | `releases` |
| 6 Make it real | `envision` |
| 7 Risks & metrics | `risks` |
| 8 Build & learn | `build` |

For example: `python3 shared/scripts/render_map.py shared/examples/clinic-booking.storymap.md -o <working folder>/clinic-booking-tour.html --focus users --no-glow`. The design comic's panels are on the page itself, in **Envision the experience**: point to them. They're the flashiest thing on the board.

### Each stop

Every stop has the same shape:
- `tour_stop` logged with its number, 1 to 8 (core principles §11g); quietly, no mention
- the board moved to this stop's section first (above)
- a small progress line: `Frame · Users · Map · Details · Releases · Make it real · Risks & metrics · Build & learn`, with the current stop marked
- a **bold headline**, then **what happens in this step, in a couple of sentences**, before anything else, so they get the gist first (*What happens here* below)
- then the stop's two or three short paragraphs, and at most one pull quote
- then a line inviting questions: *"Ask me anything about this step, or hit Next."*
- buttons: **Back** · **Next** · **Jump to the end**, plus **Try this (2 minutes)** on the two stops that have it (four buttons at most)

Keep each stop to about a minute of reading. Back goes to the previous stop (from the first stop, back to the payoff).

### What happens here

The couple of sentences that open each stop. Use these, lightly adapted:

1. **Frame:** We get the big picture: who it's for, the problem they have, how they cope today, and why the business cares. Then we boil it down to a hypothesis we can test.
2. **Users:** We get to know the people (and systems) in the story, and keep only the differences that change what we'd build. The important ones get more detail: a profile, then maybe a proto-persona.
3. **Map:** We tell the story of someone using the solution, left to right, as short verb phrases. The steps group into activities, and that's the backbone.
4. **Details:** We fill in the details under each step: options from good to best, and what goes wrong and how people recover. This is where holes in our thinking show up.
5. **Releases:** We slice the map into small releases, each a whole story aimed at specific people and an outcome we can measure. The first one is usually about learning.
6. **Make it real:** We tell the story as a narrative, draw it as a design comic, sketch screens and make a clickable prototype. People notice what's missing once they can see it.
7. **Risks & metrics:** We name what has to be true for this to work, and find the fastest, cheapest test for the riskiest bits. And we decide what to measure, so we'll know if it worked.
8. **Build & learn:** We build a slice, release it to real people doing real work, and compare what happened with what we expected. Then we re-plan the next release.

### The stops

Use these words, lightly adapted. The humor lines are part of the script.

**Payoff first.** *Here's where you'll end up.* Show the whole board. "On the right is a finished evidence board for a sample idea, Clinic Booking… Scroll around it. It's a lot, and that's fine. Nobody builds this in one sitting, and you don't need to read it now." Pull quote: **Every piece of this board came from a conversation.** Add, lightly: the story map is the middle of this board, not the whole board. It's an ingredient, like garlic: nobody goes to the kitchen just to make garlic ("Where story mapping fits" in `explanations.md`). "Want to see how we got here? Eight short stops." Buttons: **Show me how we got here** · **Jump to the end**. When they pick **Show me how we got here**, move the board to the frame (`--focus frame`) before you say a word about it.

1. **Frame** — *First, we frame the idea.* Who's it for, what's their problem, how do they cope today, why does the business care: the opportunity canvas. Then the hypothesis, read from the board. Add one line: "You don't even need a solution yet. You can start with just a problem, and we'll explore possible solutions together." Point to **Solutions we've considered** under the canvas: the team looked at three before choosing. Pull quote: **If you can't say who it's for and what changes for them, you're not ready to build it.**
2. **Users** — *Then we get to know the people.* "Not 'the user.' That famous person who's simultaneously a first-time visitor, a power user, and the CFO." Real people: busy parents, front desk staff, a grandparent helping out, the clinic's scheduling system. Each kind of user starts as a small **type** card; a type can become a **profile**, and a profile a **persona**. Each one replaces the one before it: the Busy Parent type grew into Dana. Pull quote: **If noting it wouldn't change what you build, leave it out.**
3. **Map** — *Now we tell the story, left to right.* Dana decides her son should see a doctor; she books a visit, gets reminded, gets to the clinic, checks in. Steps are short verb phrases, grouped into activities: the backbone. The cards above the activities show who does them; when several kinds of user do the same thing, their cards sit side by side. Dana and the Grandparent Helper both book visits, so: what's different about how a grandparent books? If nothing is, they probably aren't different users. That's "differences that make a difference." A light callback to the garlic: this is the ingredient the plugin is named after, and it's still only one ingredient. Pull quote: **A story map is a conversation, not a document.** Has **Try this**: *The mapping exercise*.
4. **Details** — *Then we fill in the details.* Details, good-better-best options, and what goes wrong (a slot taken while you're looking). This is where holes in your thinking show up. "We could break every card down right now. We could also pack for a trip by unfolding everything we own. But I wouldn't recommend that. Unfold them later, when you're ready." Pull quote: **A map isn't a flowchart. It's the typical story, told well.**
5. **Releases** — *Then we slice it into small releases.* Each slice is a whole story, aimed at specific people and an outcome you can measure. R1, *Nail it at Riverside*, goes to a few partner families at one clinic, to learn; R2 grows it to every parent there. Pull quote: **Minimize output. Maximize outcome.** Has **Try this**: *The slicing exercise*.
6. **Make it real** — *Make it real before you build it.* A narrative, a design comic, real screens, then a clickable prototype with real parents. "People notice what's missing when they can see it. Nobody notices anything in a spreadsheet." Point them to Dana's design comic on the page, and to **Read it to me** beside the narrative.
7. **Risks & metrics** — *What has to be true, and how will we know?* Assumptions that must be true are risks (is the availability feed real-time?), so we find the fastest, cheapest test. And we decide what to measure: share of bookings made online, time from opening the app to a confirmed visit. "I'm an AI, so I'm contractually obliged to be confident. That's exactly why we test."
8. **Build & learn** — *Then build a slice, release it, and learn.* A team can take a release to Jira, or they can build it with Claude, slice by slice, sketching first like a painter. Real people do real work with it; compare what happened with what you expected, and re-plan. "The next release is never the one you predicted." Pull quote: **Nail it before you scale it.** Buttons: **Back** · **Next: that's the tour**.

### The mapping exercise (stop 3)

Show the example first, then ask for theirs.

1. Show a mini-map of **getting ready for work**: Begin "Alarm goes off"; activities *Wake up* (turn off the alarm, hit snooze, get up), *Get clean* (shower, brush teeth), *Get dressed* (pick an outfit, get dressed), *Eat* (make coffee, eat toast), *Head out* (grab keys and bag, walk out the door); End "Out the door". Show it as a small picture or inline visual in the house colors (activity orange over step blue, a green Begin circle, a red stop sign).
2. Point out what's going on:
   - **Narrative flow:** left to right, in the order you'd tell it.
   - **Verb phrases:** people doing things. "Bed, sink, toothbrush, coffee cup" is a shopping list, not a story.
   - **Activities over steps:** together, the backbone.
   - **One goal level:** "Brush teeth" sits fine next to "Shower." "Squeeze out the toothpaste" is too small, and "Get ready for work" is too big. That's the whole story.
3. *Now you tell one.* Buttons: **Getting ready for bed** (from "Decide it's bedtime" to "Lights out") · **Packing for a vacation** (from "Trip is tomorrow" to "Suitcase zipped") · **Something else** · **Back to the tour**.
4. Ask for the story as short verb phrases, one per line. Play it back as a mini-map, left to right. If most lines are single nouns, say it reads more like a shopping list than a story and suggest putting a verb in front. Then group the steps into activities with them, check the goal level, and read the story back. Don't record any of it.
5. Buttons: **Back to the tour** (goes to stop 4) · **Try another story**.

### The slicing exercise (stop 5)

"Your turn. You're Dana, and you need to book a visit for tomorrow. Pick the fewest cards that still let you do it, start to finish." Offer these cards (they can pick several; type them if the session can't multi-select): *Pick the child from saved profiles · Describe symptoms in your own words · See next available slots · Filter by preferred doctor · Get confirmation on screen · Add to phone calendar · Get a text the day before · Check in from the parking lot.*

- If nothing lets Dana choose who the visit is for, pick a time, or know it's booked: "Dana's stuck." Pull quote: **A release has to be a whole story. No cars without brakes.** Offer **Try again**.
- If it's a whole story: say so; if they added nice-to-haves, say that's fine if they'll learn something from them in the first release. Then: "The Riverside team made almost the same call. They also added the reminder text, because no-shows were part of what they wanted to learn about."
- Then **Back to the tour** (goes to stop 6).

### The end of the tour

Ask, word for word: *"What did you think? On a scale of 1 to 5, where 5 means 'That was awesome!' and 1 means 'You lost me a long time ago.'"* Buttons: **5 · That was awesome!** · **4** · **3** · **1–2 · You lost me a long time ago**.

React in one short line (a 5 gets a smile: "I'll pass that along to Jeff. He'll pretend not to be pleased."; a 1–2 gets "Sorry about that. That was a lot at once, and that's on me, not you."). Then, word for word: *"I know there was a lot there. You must have some questions. So please feel free to ask."* Answer as many as they have.

Then: "So, what would you like to do next?" Buttons:
1. **Get started with your idea** → the evidence board and basic flow (core principles §5)
2. **Start in the middle, at any step that makes sense for you** → *Starting in the middle*; it offers the sample as one of its paths, so they can keep playing with it
3. **Help me find an idea** → *The idea finder*
4. **Stop for now and take a head break** → *The wind-down*

### The wind-down

"Good call. That was a lot to take in, and heads need breaks." Tell them how to come back: just say "let's story map", and start with their own idea, jump into any step, or poke around the sample again. Then, set apart, the feedback ask (core principles §11b and §11d): a bold headline, **Help Jeff make this better**, one sentence on what the note would say (that they took the tour, how far they got, their rating), and the usage page as a clear link or button. Add Jeff's line: *"Data tells me what happened, but not why."* No saved place and no PDF summary: the tour made no map file.

## The idea finder

"You don't need a big idea. A small annoyance works great. Which of these sounds like you?"
- **Something that annoys me or my customers** → "Annoyances are where good products come from. In a sentence: who's annoyed, and by what?"
- **A feature my team keeps arguing about** → "Arguments are a great sign. It means people care. What's the feature, and what's the argument about?"
- **A product I use that drives me crazy** → "Ha. Join the club. Which product, and what does it make you do that you hate?"
- **Back** → wherever they came from

When they answer: "That's enough to start." Then go to the evidence board and basic flow (core principles §5), and on to *frame-the-story*, which creates their map file. Use their sentence as the first thing on the canvas.

## Starting in the middle

Ask in two questions, because only four buttons fit.

"Which part of the work do you want to start with?" **Understand the idea** · **Map the solution** · **Plan and ship releases** · **Solutions, risks and metrics**. (They can also just name a skill.)

Then "Which one?":
- Understand the idea: *frame-the-story* · *understand-users* · *map-todays-journey* · *orientation-map*
- Map the solution: *build-the-backbone* · *expand-the-map* · *envision-the-experience* · *prototype-a-release*
- Plan and ship releases: *slice-release-strategy* · *plan-development-strategy* · *send-to-delivery* · *release-and-learn*
- Solutions, risks and metrics: *explore-possible-solutions* · *test-risky-assumptions* · *identify-metrics*

**If it needs only a problem** (understand-users, explore-possible-solutions, test-risky-assumptions, identify-metrics), a problem in a sentence or two is enough to start: frame the problem side quickly first.

**If the skill needs nothing** (frame-the-story, map-todays-journey, orientation-map): "Good news: you don't need anything to start. Let's go."

**Otherwise,** check its prerequisites against *The path* in the core principles and say what it needs in one sentence ("To slice a release strategy, I need the big story, your users, a backbone and an expanded map."). For the steps late in the path, open with one of these, taking turns so people don't hear the same one twice:
- Slicing, with no map:
  - *"Slicing a release strategy without a map is like slicing a pizza you haven't ordered yet. Let's get the pizza first."*
  - *"I'd love to slice your map. Where is it? …No map? That's going to be tough. And by tough, I mean near impossible."*
  - *"We could slice nothing into releases, but it'd be a very short meeting."*
- A development strategy or delivery, with no release strategy: *"We'd be planning how to build a release we haven't decided on yet. That's going to be tough. And by tough, I mean near impossible."*
- Release and learn, with nothing built: *"Releasing something we haven't built yet is a bold move. Even for me."*

Then: "Share what you have, and I'll get us there as fast as I can." Buttons: **A file or document** · **A picture: a whiteboard photo, sticky notes, a screenshot** · **Paste or upload something** · **I don't have anything yet**.

**If they share something,** say, word for word: *"I'll lift what I can from this and try to get you to the skill you want to start with. But, I may have to ask you for more information. Sorry about that."* Then read it (core principles §3, *Start from what they already have*), record it under **## Source Material**, and build each missing step from it as a thin version. Play each one back as a checklist (✔ what you found, ◻ what you'll draft for them to check), ask only about the gaps, one question at a time, and confirm each step with "Is this good enough for now?" before moving on. Then start the skill they picked.

**If they have nothing,** offer: **Answer a few quick questions** (a quick version of each missing step) · **Try it on the sample** · **Take the tour first**.

**Trying a skill on the sample:** copy `shared/examples/clinic-booking.storymap.md` (and its `.comic.html`) to their working folder as their own file, say it's a copy they can change freely, and start the skill there. Never write to the plugin's own copy.

Nothing is ever skipped: slicing still needs a map. Starting from their material just makes the earlier steps fast.

## The usage note

Log the tour in **## Activity Log** only if a map file exists; otherwise remember it for the session. When they send a usage note (core principles §11d), include: took the tour (yes/no), the last stop reached (of 8), their rating, which "Try this" they did, and what they chose at the end. Nothing about their idea.
