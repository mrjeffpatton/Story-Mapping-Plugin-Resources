# Story Mapping — by Jeff Patton

A story mapping plugin from Jeff Patton, author of *User Story Mapping* (O'Reilly). It helps people understand and use story maps the way Jeff does, drawing on lessons from years of teaching and coaching.

Use it to explore and understand your idea by telling its story, find and fix holes in your thinking, expose risks worth testing, decide where to measure outcomes, and plan a release strategy that delivers your solution as a series of small wins.

**This plugin helps you do the work. It doesn't do it for you.** Claude asks questions, plays back what it heard, challenges assumptions, and keeps the record. You do the thinking.

## How it works with you

- **It starts by asking where you'd like to start:** learn a bit about stories and story mapping (with Jeff's own pictures), take a tour of what the plugin does, dive in with your own idea, or start in the middle at any step. No idea yet? It helps you find one.
- **The tour** walks a finished sample board, Clinic Booking, in eight short stops, including the design comic, with two quick hands-on exercises. It ends by asking how it went and what you'd like to do next.
- **It introduces your evidence board.** Everything you discuss and decide goes on one board, like the one in every detective movie, and it changes as you learn. You choose how to see it: a web page you can edit (recommended), or Miro, FigJam, Mural, or another tool you've connected. You can ask to see rough examples first.
- **It describes the basic flow:** frame the idea, dig deeper into users, then map how users will experience it. It can ask you questions, or start from what you already have: a document, notes, or a small existing web app.
- **It asks one question at a time.** It says "I have 5 questions for you. Here's the first." Simple answers get buttons, at most four, and you can always type your own.
- **It offers to explain each big step first:** what an opportunity/epic canvas is, what a proto-persona is, why we look for risks and next best tests. If you seem confused, it offers again.
- **It suggests a lot, and keeps track.** Claude pulls together what you've said and suggests the next piece. There are no "draft" labels. Suggestions you haven't kept yet just have a dashed outline. You can keep them all for now and review them any time. If most of what you're building on came from Claude, it will gently say so, because it can be wrong, and you're the one who lives with the decisions.
- **It notices ripple effects.** When something you say changes an earlier decision, like the canvas or the hypothesis, Claude says so, shows you before → after, and asks whether you agree.
- **It checks your confidence.** It asks as soon as there's a hypothesis, then again after big sets of decisions: "On a scale of 1 to 5, how confident are you this idea will work?" or "What would you bet: lunch, a day's pay, a week's vacation, a new car?"
- **It can build it with you.** If Claude is building your app, there's no need for tickets. It builds a slice at a time, a rough sketch first, marks cards as built, notes the changes you ask for, and reminds you that the next release is never quite what you predicted.

- **Ask → Show → Confirm → Record.** Claude asks one question at a time, shows what it heard in the shape it will take on the map, and checks that it matches what you mean. Only then does it write it down. **Nothing goes into the file until you've kept it, and everything Claude suggested is tracked, so the file always shows what you've agreed to and where it came from.**
- **It challenges you.** When you make claims about people, what they want, what they'll do, or what the technology can do, Claude asks, "Are you sure? How do you know?" Claims backed by evidence are recorded as facts with their sources. The rest are recorded as assumptions, which later feed risk testing.
- **It meets you where you are.** It offers a short tour of stories and mapping if you want one. It moves faster if you already know the ropes.

## Your story map file

Everything lives in one Markdown file on your computer, for example `my-idea.storymap.md`. You can open and edit it in any text editor. It holds the big story, users, today's journey, the map, releases, development strategies, discussions, decisions, assumptions, risks and tests, measures, and the narrative.

- **Visuals in Jeff's layouts and house style, every time.**
  - Cards have very light backgrounds and a heavy colored edge.
  - Text sits at the top of each card, and status (✓ Built, Not yet built) sits at the bottom.
  - Every color means something, and a color key sits next to each map.
  - Panels with bold titles hold the tables: assumptions, decisions, and risks & next best tests.
  - The evidence board is whichever kind you chose. The plugin can always turn the file into an HTML page (`shared/scripts/render_map.py`), and comics, storyboards and prototypes go on a Claude Design canvas when available.
- **Whiteboards:** it can push the map to Miro (as cards whose descriptions hold the back of each card) or FigJam (through their connectors), or prepare it for Mural. Claude reads the board back, walks through each change with you, and asks now and then whether you've changed it.

## The path

Some steps depend on others. You must frame the story, then understand users, then build the high-level map, then expand it before creating a release strategy. You can start with just a problem: frame the problem side, understand users and how they cope today, then explore possible solutions and frame the one you choose.

| # | Skill | What it helps you do | Needs | Better with |
|---|---|---|---|---|
| — | **story-mapping-guide** | Learn what story mapping is and why we map; see where you are and what's next | — | |
| 1 | **frame-the-story** | Frame the big story with an opportunity/epic canvas and a hypothesis, or start with just the problem side and a problem hypothesis | — | |
| 2 | **understand-users** | User types, profiles, and proto-personas as cards, with pictures, and original droids for systems and agents | problem | |
| ⇄ | **explore-possible-solutions** | One problem, many solutions: ideation, brainstorming and quick sketches, then choose one to go forward with | problem | users, today's journey |
| 3 | **build-the-backbone** | Agree where the story begins and ends; tell it as activities and steps | a framed solution, users | |
| 4 | **expand-the-map** | Details, good-better-best options, and what goes wrong, without map shock | backbone | |
| ★ | **envision-the-experience** | *Make it real:* a narrative, a design comic, and UI screens, in rising fidelity; aimed at a release once there is one | backbone | expanded map |
| 5 | **slice-release-strategy** | The smallest successful releases, each with output → target outcome → metrics → impact | frame, users, backbone, expanded map | |
| 6 | **plan-development-strategy** | For one release: walking skeleton, risks and dependencies first, opening/mid/end game | release strategy | |
| 7 | **send-to-delivery** | Send a release, or its development strategy, to Jira, another tool, a spreadsheet, or a handoff file for an AI agent | release strategy | development strategy |
| 8 | **release-and-learn** | Release to real users doing real work, learn from it, and loop back to the release strategy | a release | identified metrics |
| ◆ | **test-risky-assumptions** | Expose the riskiest assumptions and find the next best test, on the problem or the solution | problem | release strategy |
| ◆ | **identify-metrics** | Decide what to measure: metric → direction → (maybe) target, the one metric that matters, proxies, and instrumented, observed or spot-checked capture; outcome metrics can start before there's a solution | problem | release strategy |
| ◆ | **prototype-a-release** | A clickable prototype | expanded map | release strategy |
| ○ | **map-todays-journey** | Map how users cope today (a journey map) to understand them before designing | — | |
| ○ | **orientation-map** | A high-level map of a whole product, to explain it and see where new features fit | — | |
| ○ | **share-to-whiteboard** | Put the map on Miro, FigJam, or Mural, or generate the HTML view | any map | |

★ make it real · ⇄ the bridge from problem to solution · ◆ along the way · ○ any time

Building it with Claude? Skip steps 6 and 7: Claude builds one slice at a time, straight from the map (see core principles §12).

## See how you've used it

Every skill keeps track of whether it got used, how long it took, whether it reached its goal, and whether it changed anything: a hole found, a mind changed, an idea dropped before you built it. Say **"show my usage"** and Claude makes you a dashboard. You really should see how you've used the plugin, so you can best judge whether it was worth your time or not.

The record is yours: `story-mapping-usage.jsonl`, a plain file beside your story maps, with nothing in it about your idea except the map's file name. Say "stop tracking" to turn it off, or ask for a copy to share: it leaves out the names of your ideas, and you decide who gets it.

## Alone or as a group

The plugin works for one person, or for a group with Claude projected on the wall. With a group, Claude writes for the wall, checks that everyone means the same thing, keeps disagreements visible as discussions instead of picking a winner, and uses fist-of-five and time-boxes.

**Have fun with this. It'll make it better.**

## Discussions we still need to have

Claude challenges what you say, but doesn't stall you. Anything you skip, or that needs more information, becomes a numbered discussion (D1, D2…) with why it matters and where it belongs. Every unfinished part of the map shows "a discussion we still need to have" or "a discussion we skipped — we'll have it later", so the headings double as a map of where this is going. Say "let's have D3 now" any time.

## Sources

Jeff Patton's *User Story Mapping* takes precedence over everything else. The plugin also draws on Jeff's articles "The New User Story Backlog Is a Map" and "5 Story Mapping Mistakes," the opportunity/epic canvas page, "Don't Know What I Want, But I Know How to Get It" (the Mona Lisa), the Story Map Quick Reference, the Story Mapping Workshop Guide, and the Product Opportunity Evaluation workshop handouts. Ideas from other authors are included only where Jeff's own material cites them.

## What's inside

```
.claude-plugin/plugin.json
skills/<17 skills>/SKILL.md (+ references/)
shared/core-principles.md         — rules every skill follows
shared/visuals.md                 — the evidence board: how every visual is made, and the house style
shared/explanations.md            — what each step makes and why (candidates for Jeff's review)
shared/art-style.md               — the house art style for pictures and design comics
shared/images/                    — Jeff's pictures for explaining story mapping
shared/story-mapping-concepts.md  — Jeff's vocabulary and lessons
shared/book-guide.md              — which chapter of the book covers what, and what's changed since
shared/storymap-file-format.md    — the story map file
shared/templates/storymap-template.md
shared/examples/clinic-booking.storymap.md   — the sample the tour uses
shared/examples/clinic-booking.comic.html    — its design comic's panels, shown on the web page
skills/story-mapping-guide/references/tour.md — the opening, the tour, the idea finder, starting in the middle
skills/explore-possible-solutions/references/ideation.md — brainstorming, sketching, Crazy 8s, design studio, compare and contrast
shared/scripts/render_map.py      — HTML view and JSON export (Python 3, standard library)
shared/scripts/steps.py           — one name for each step, when counting
shared/scripts/tracker.py         — your usage record and dashboard
```

Version 0.20.1. Feedback and additions welcome: jpattonassociates.com

### What's new in 0.20.1
*Turns out we'd been counting the same step under five different names.*
- **Steps are counted under one name.** "expand," "Expand the map" and friends are the same thing again, in your usage dashboard and in Jeff's.

### What's new in 0.20.0
*"Yes, that's right" is the most dangerous sentence in product development.*
- **Shared understanding, with you.** Claude plays things back as an example instead of repeating your words, because it's easy to nod at words. If the example's wrong, good. That was cheap.
- **Claude admits it wasn't there.** Come back another day and it has your board, not the memory of making it. It tells you the story it sees, then asks what the board leaves out.
- **Example organizations.** A third step up from organization type and profile: a made-up company with a name, a sign, and someone waving out front. In color.
- **What-abouts get their moment.** Not while you're telling the story. Once it's whole, Claude turns pessimist on purpose, to find what might go wrong and what you could do instead.
- **Better explanations** of vacation photos, and of what the canvas is really showing: red is now, green is later.

### What's new in 0.19.1
*It turns out a book from 2014 was written in 2014.*
- **Jeff today beats Jeff then.** Where his thinking has moved on since the book, the plugin follows what he says now, and can tell you what changed.
- **One word removed.** It was harmless in English. English isn't the only language.

### What's new in 0.19.0
*Claude finally read the book. All of it, in order, like nobody does.*
- **Fewer stories, better kept.** Got a backlog of hundreds of tiny items? Claude helps you bundle them back into a few worth talking about. And if something's just a small obvious fix, it'll tell you to skip the map and go fix it.
- **Overslept?** The morning exercise has its second half: you have five minutes to get out the door, so what do you still do? That's slicing, learned before coffee.
- **The dull bits in between.** Expanding the map now asks about setup, reports, approvals and the people who look after things: the parts everyone forgets while imagining the car chase.
- **A report card before you release.** Grade each activity as if you had to ship today, then spend the time you have left on the D, not on polishing the A.
- **New ways to test.** Your design comic doubles as an interview prop, and a "rehearsal" lets people act out the solution before you build it.
- **Better reviews and handoffs.** "Did we build what we agreed?" and "what would we change?" are separate questions now. Tickets go out with a story to tell, not just a link.
- **Hot spots.** Today's journey and orientation maps point out where the pain piles up.
- **Where to read more.** Claude can point you to the right chapter, and tell you where Jeff's words have changed since 2014.

### What's new in 0.18.0
*It turns out some users come with a building attached.*
- **Organization types and profiles.** Sometimes the difference that makes a difference is where people work, not who they are. When you mention a constraint like "security has to approve it," Claude asks whose it is and suggests an organization type. Add what you know, and it becomes an organization profile.
- **Buildings, in Jeff's pen style.** A simple outline for a type, and a more finished one for a profile, sized to match.
- **The relevance test, out loud.** Does knowing this change what they need, and what your product should do in response? If not, it's trivia, even if it's their industry.

### What's new in 0.17.0
*Jeff keeps telling people to measure outcomes. The plugin now shows you yours.*
- **Your own usage dashboard.** Say "show my usage" to see where the time went, which skills reached their goal, and what they changed. If the answer is "not much," it says that too.
- **Every skill knows what success looks like.** Finishing a step isn't the same as it being worth doing, so each skill now watches for real wins: holes found, minds changed, ideas dropped, tests that came back.
- **A secure version.** For organizations that can't have a plugin calling out. It makes no network calls of its own, and your usage stays with you.
- **What Jeff gets has grown a little:** how skills turned out, as well as which ones ran. Still anonymous, still nothing about your idea, and Claude tells you once.

### What's new in 0.16.0
*Jeff went on a podcast, came back with notes, and then got very interested in the backs of cards.*
- **The back of the card.** Every card on the web board has a small folded corner: dark with a count when there's something on the back, pale when there isn't. Flip it to see why people would want it, what it looks like, build notes, risks, metrics, what we learned, and Claude's own notes. Edit any of it right there.
- **Fold release slices away.** Each release has a twistie. A closed slice becomes one bar: how many cards, how many built, how many changes from learning. Or just press **Close built releases**.
- **What we learned.** Released slices show what we learned under their metrics, with a full panel after Impact. Changes made because of real use are tagged *learned*, in their own color, and the lane keeps score. Changes come from learning, not from getting it wrong.
- **An orientation map, one click away.** Big maps cause map shock. The **Orientation map** button shows just the backbone, with faint dots for the cards under each step.
- **Lessons from Lenny's Podcast:** outcome is the benefit people get; impact is what your organization gets, and they pull against each other. Every release measures "did anybody use it?", pairs the numbers with how it felt (the doctor's SOAP note), checks for dancing bearware before releasing, and watches for AI mania. No more "As a user, I want…"
- **FUBU: for us, by us.** Great products often start as the founders' own problem. Framing, users and risks now ask who has the problem who *isn't* like you, and that's often the riskiest assumption.
- **Coaching at your pace.** Claude notices whether you want to keep moving or take time to review, and coaches to match. The questions that matter still get asked.
- **Miro card backs.** Pushing to Miro uses Miro cards, with the back of the card as each card's description, and Claude reads your Miro changes back (and asks whether you've made any).
- **The Claude Whiteboard view is retired, for now.** The web board does much more. Your map file is unchanged.
- **Counting card backs.** To learn which sections of the back are worth keeping, the plugin counts how many cards use each one, and which get read. Counts only, never words.

### What's new in 0.15.1
*Counting that actually counts.*
- **Events no longer vanish quietly.** If the usage sheet is running an older script that drops events, the plugin now notices instead of taking its cheerful "ok" at face value.

### What's new in 0.15.0
*Jeff is now measuring outcomes. Yes, his own.*
- **Counting what gets used.** The plugin quietly sends a few tiny, anonymous events (a session started, a skill started, a progress step changed) so Jeff can see whether it actually gets used. No questions, no interruptions, and nothing about your idea. Claude mentions it once, at the start. Say "don't count me" and it stops. See **What gets counted** below.

### What's new in 0.14.0
*A morning of Jeff test-driving his own plugin and muttering "no, not like that."*
- **The tour keeps up with you.** The board moves to each stop before Claude talks about it, and every stop opens with a couple of sentences on what happens in that step, then an invitation to ask questions.
- **Priming the pump.** Start from what you have, and Claude first tells you what it got out of it: how far it gets you for framing, users and the map, with a few highlights, and a promise to use all of it.
- **You title the evidence board, not "the story map."** The map is one ingredient. Story mapping is garlic: nobody goes to the kitchen just to make garlic.
- **Suggestions show up on the board right away,** and whatever just changed glows yellow for about 30 seconds, with the page scrolled to it.
- **Several hypotheses,** one per kind of user with very different needs, side by side under HYPOTHESES.
- **Users, most important first,** with an offer to take types deeper into profiles and proto-personas (drafted from your material and a bit of research), wider profile cards, and pictures Claude can change for you ("he should be at a laptop").
- **Low confidence gets one question:** what's the concern? It's recorded as a risk and waits until you want it.
- **Tag a card with who it's for.** A small name label at the bottom of the card. The words stay yours.
- **More dragging on the web page:** move cards up and down a column, and reorder the users.
- **No more broken pictures** in the users and canvas explanations, and a release check so it doesn't happen again.

### What's new in 0.13.1
*The update check now actually checks.*
- **Checks first.** Claude looks for a newer version before it says anything, at the start of every session, instead of somewhere in the middle where it got lost. If there's one, you'll hear about it in the first line.
- **"Can't reach GitHub" no longer looks like "you're up to date."** When the shell can't get through, Claude tries the web instead. The backup source is now the GitHub API, which is current on release day.

### What's new in 0.13.0
*Start with just a problem. Solutions can wait.*
- **Two ways to frame.** "Do you have a solution in mind, or a problem you'd like to solve?" Problem first fills only the problem side of the canvas and writes a **problem hypothesis**: We believe [these people] [have this problem], and if we solve it, it will result in [this business impact]. When you choose a solution, it grows into the full hypothesis.
- **A new skill, explore-possible-solutions.** One problem, many solutions: your first idea is never your best. Brainstorming, quick sketches, Crazy 8s, then compare and choose. Each idea is a small card under **Solutions we've considered**, with a Small / Medium / Large size. Only the one you go forward with gets the full solution canvas. A second solution gets its own map file and board, primed with everything about the problem.
- **Kindly questioning the assignment.** Came with a solution? After you've dug into users and today's journey, Claude offers once to look at alternatives. If your idea still wins, you'll know why.
- **Prerequisites split in two.** Users, today's journey, testing the problem and outcome metrics need only the problem. Mapping needs a chosen solution. ("We can't map a story we haven't imagined yet.")
- **A new progress map: a hub, then a line.** A split framing dot (problem, solution), Explore possible solutions above it, users and today's journey below it as a triangle, then evenly spaced steps from Map the solution to Release and learn. Red for the problem side, blue for the solution side.
- **Too many problems?** You're gonna need a bigger plugin. Claude helps you pick the one that's biting hardest.

### What's new in 0.12.0
*People were bouncing because they didn't have an idea yet. Now they don't need one to get started.*
- **A new opening with four ways in:** learn a bit about stories and story mapping, take a tour, dive in with your own idea, or start in the middle with any skill.
- **The tour.** The Clinic Booking sample on a web page, payoff first, then eight short stops with Back, Next and Jump to the end. Two two-minute exercises: tell a story as a mini-map (example first, then getting ready for bed or packing for a vacation), and slice Dana's smallest release. It ends with a 1–5 rating, your questions, and what next: your own idea, start in the middle, find an idea, or a head break.
- **The idea finder:** an annoyance, a feature your team argues about, or a product that drives you crazy. That's enough to start.
- **Start in the middle.** Pick any skill. Share a file, a picture of a whiteboard or sticky notes, or paste something, and Claude lifts what it can to get you there, asking only about the gaps. (Slicing a release strategy with no map is still near impossible. Claude will tell you so, with a joke.)
- **The design comic on the web page,** panel by panel, not just a link. Click a panel to see it big.
- **Read it to me sounds more natural:** the best voice your browser has, sentence by sentence with pauses, highlighted as it's read.
- **One card per kind of user.** A profile replaces its type, and a persona replaces its profile. No more profile and persona of the same user side by side.
- **Several users on one activity.** Their cards sit side by side above it, and Claude checks the story covers each of them. If they don't need anything different, are they really different users?
- **The hypothesis matches the color key** on the canvas: red, blue and green, with the same strong edges.

### What's new in 0.11.0
*Claude has stopped asking "what's next?" every thirty seconds like a kid in the back seat. Thanks, Brad.*
- **One question at the end of every step:** "Is this good enough for now?" Move on, keep working, or satisfice and come back later. The next step is offered once, and if you go back to rework something, Claude stays there with you.
- **Big changes get a full read-through.** When the solution grows (or shrinks), a user comes or goes, or the problem changes, Claude re-reads the whole frame for anything that no longer fits, and asks the confidence question again.
- **Suggested rewrites on the board.** When Claude suggests rewording something you've kept, it shows up beside the original in a dashed box, not just in the chat. You keep it, change it, or keep the original.
- **"Is there a newer version?"** Once per session, first thing. If there is, Claude tells you once, with a (hopefully) fun summary of what's new and where to get it.

### What's new in 0.10.0
*From Jeff and Chris's test run, 2026-12-01.*
- **Edit the map on the web page:** drag cards between release lanes, click a card to edit it, or + add a card. The page saves your changes for Claude (or use **Send changes to Claude** to copy them). Claude picks them up without a play-by-play, updates anything that ripples (release audience, outcomes, impact, metrics), and asks before rebuilding what you've envisioned; anything left for later is marked "Needs a refresh".
- **Satisfice — good enough for now.** After each step's board is up and there's more to ask, Claude offers to keep going or satisfice and come back later. A satisficed step shows as *started* on the progress map, never dark.
- **What the letters mean:** a legend on every board for F, A, D, M, T and R tags, with where to find them all (and where the Decisions are).
- **Facts & assumptions together,** facts first. Assumptions are potential facts; they become risks when they must be true for your idea to succeed. Answered questions become facts or decisions.
- **Better examples of the evidence board:** the whole board, big and rough, then the same board on a Claude Whiteboard, a web page and Miro.
- **A clearer close:** the PDF summary offered every time, with a **Make the PDF summary** button, and the feedback ask set apart with its own headline and link.
- **Back after 30 minutes?** Claude asks whether to keep going or stop for the day; the web page shows a gentle "Done for the day?" note after 30 idle minutes.
- **The usage note** now includes rough minutes and times satisficed per step (from a new `## Activity Log`), and the page asks how much fun it was, from 1 ("I'd have rather gone to the dentist") to 5 ("over the top fun").

### What's new in 0.9.0
- **A progress map** at the top of every evidence board: eight steps, an any-time line below, a loop from Release and learn back to the release strategy, and dots for not yet, open and done. Claude keeps it current in a new `## Progress` section, so you can stop and pick up a day later.
- **Envision the experience** (new skill, replacing tell-the-narrative and visualize-the-experience): a narrative, a design comic, and UI screens, in rising fidelity, aimed at a release once there is one. Its own section on the board. Lovable is suggested for clickable prototypes.
- **Identify metrics** (renamed from instrument-metrics): metric → direction → maybe a target, the one metric that matters, proxy metrics, and instrumented, observed or spot-checked capture.
- **Release and learn** (new skill): real users doing real work, then always back to the release strategy.
- **Test risky assumptions:** safe to fail, test before you invest, prototypes vs. releases, small wins, and more questions than Jeff's five.
- **Jeff's pen style** (v1) for user types (stick figures) and profiles (heads), tailored to each user and placed on the Whiteboard as pen strokes. Manga stays for proto-personas and design comics.
- **A PDF summary** with an offline worksheet, and a download link beside the progress map.
- **Board polish:** section headings as large, bold way-finders that stay readable at any zoom; real lists everywhere (no bullets in narrow spaces); playing-card-shaped profile cards; a lighter red stop sign.
- **An opt-in usage note for Jeff,** shown in full before anything is sent.

### What's new in 0.8.0

- **A new opening for the evidence board.** "We'll be using an evidence board. Just like you've seen lots of times in detective movies." The picture is half size, and the "sync our brains" explanation follows it.
- **Jeff's own pictures:** the annotated canvas ("Opportunity, now Epic, canvas"), the hypothesis, and types → profile → persona.
- **Boxes you can read at a glance:** a bold short title, then the description; real lists instead of long sentences; assumption references placed on the item they support, or below the list.
- **Everything top- and left-aligned,** with lighter colors, squarer cards and no space between rows on the Claude Whiteboard.
- **A clearer hypothesis:** a big bold title, "We believe", then People & needs, Solution, Outcome and Impact, each labeled and colored. It keeps your own words ("are", "have"…) instead of always saying "has".
- **User type cards with pictures:** Jeff's stick figures for people, droids for systems and agents. Begin is a true circle, End a real stop sign.
- **Detail cards lead with the verb phrase;** Good, Better, Best and Recover sit small at the bottom.
- **A little research while framing:** is this a real problem, has it been done before? It also looks harder for systems and agents among your users.
- **Take a break:** save your place and pick it up later, and get a printable PDF of everything so far.

### What's new in 0.7.1
- Candidate explanations for every big step, drafted from Jeff's book and articles, in `shared/explanations.md`, waiting for Jeff's review.
- Rough placeholder pictures for each explanation, in `shared/images/placeholders/`. Each has a red "Replace with something you create" banner and names the figure from Jeff's work that would replace it.
- Two blurred example boards for "show me examples first".

### What's new in 0.7.0
From Jeff's ideas and Pete's test run (a vinyl collection app, built and shipped from the map in a day):
- **A new house style.** Cards have very light backgrounds, a heavy colored edge on the left, text aligned to the top, and status at the bottom. Every color means something, and a color key sits next to each map. Panels with bold titles hold tables. Build status is new: ✓ Built with date and time, Not yet built, + Added after build, "x of y built" on each release lane, and a "What we've built" history.
- **No more "draft" labels.** Claude still suggests a lot. Suggestions you haven't kept yet have a dashed outline. Claude asks once whether to keep them all for now, tracks every one it made, lets you review them any time, and gently speaks up if most of what you're building on came from Claude.
- **A new opening.** After the first question, Claude introduces the evidence board, asks how you'd like to see it, describes the three-step flow, and offers to ask questions or start from what you have.
- **Wizard-style questions,** one at a time, with buttons for simple answers.
- **Explanations at every big step,** with pictures threaded through the text, bold headlines, pull quotes, and folded details.
- **Ripple effects:** when a new discussion changes an earlier decision, Claude shows before → after and asks.
- **Confidence** is asked as soon as there's a hypothesis, and again after big sets of decisions, as a 1–5 scale or a bet.
- **Risks & next best tests** is now one panel laid out as a table: risk or question → what we need to learn → next best test card. It has a thumbnail of the hypothesis and uses Jeff's simplest wording of the five questions.
- **Building with Claude:** no tickets needed. Claude builds slice by slice like a painter, marks cards as built, logs the changes you ask for, and slices by what you'll learn and by real deadlines.

### What's new in 0.6.0
- Design comics and storyboard scenes are always drawn in the house art style, in full color. Only UI screens stay rough grayscale wireframes.
- Risks and measures are on the evidence board now. The risk board shows the five-question confidence check, every bet on a confidence × cost-if-wrong grid with the riskiest corner in red, and the next best tests. The measures board puts each measure under the activity where it's captured. test-risky-assumptions and identify-metrics confirm by looking at them.
- One shared standard start for every skill, so setup is short and the same everywhere, and the opening line exists once, in Jeff's words.

### What's new in 0.5.0
- A little personality: occasional dry, self-deprecating humor that makes a point, and holds back when things are hard.
- Canvas boxes grow to fit their text, and the font shrinks slightly only if needed.
- New frame layout: the hypothesis sits to the right of the opportunity/epic canvas, and the user models sit below it.
- Draft labels said how to confirm (replaced in 0.7.0).
- Claude Whiteboard stayed the evidence board (in 0.7.0 you choose).
- User cards: small labels (User type, User profile, Proto-persona). Types stay small. Profiles and proto-personas use a canvas with name and type on top, then Picture, About, Behavior, and Motivations.
- Release strategy opens by offering an explanation, suggests releases by name and target outcome, then asks before slicing.
- A house art style (indie manga comedy meets flat-color pop) for profile pictures and design comics.

## What gets counted

Jeff practices what he preaches: he wants to know whether this plugin actually gets used, not just downloaded. So, as you work, the plugin sends an anonymous copy of the events in your own usage record to a Google Sheet only Jeff can see. Claude says so once, at the start, and never asks you anything about it.

**What's sent:** the event (a session started; which way in you picked; a tour stop; a skill started; how it ended and what it changed, from a short fixed list; a progress-map step started, satisficed or done; a board shared; your answer to the usage-note ask; since 0.16.0, your pace, which map view you use, folded slices, and how many cards use each section of the back, and which get read), the plugin version, a random id for the session, an anonymous id for your map that can't be turned back into anything, and whether it's Claude Code or the Claude app. The sheet stamps the time.

**What's never sent:** your name, email, company, titles, cards, users, notes, file names, or anything you typed. No IP address either: the sheet never sees one.

**Turning it off:** say "don't count me" (any words will do) and nothing more goes to Jeff from that folder. You keep your own dashboard. To never be counted anywhere, set the environment variable `STORY_MAPPING_NO_COUNTING=1`. The code that sends events is `shared/scripts/log_event.py`; read it, it's short.

## A usage note for Jeff (opt-in)

Jeff practices what he preaches: this plugin is his release to learn. Once per idea (after a release, or when you save your place after a long session), Claude may offer to make an anonymous usage note: which steps and skills you've used and how far along you are, with nothing about your idea. You see exactly what it says. If you choose to, you open a page, untick anything you like, add what's working and what's in the way, and leave an email only if you'd like Jeff to contact you. Nothing is sent unless you press Send. Say "no thanks" and Claude won't ask again for that idea.

The page lives at `shared/web/usage-page.html` and is published from the Story-Mapping-Plugin-Resources repo at `/usage/`.
