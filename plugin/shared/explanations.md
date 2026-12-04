# Explanations — what we're about to make, and why

Use these whenever someone wants an explanation:
- at the start of every big step (core principles §2)
- when someone seems confused
- in the opening (§5)

Show them the way core principles §4b describes:
- Put each picture right after the paragraph it illustrates, never in a stack at the end.
- Use a **bold headline** whenever the point changes.
- Set the key point as a pull quote.
- Fold the supporting detail under a twistie, or offer it with "Want the details?"

Keep it short. Tell it in your own words, in Jeff's warm, plain, slightly self-deprecating voice; don't recite it. Check it landed before moving on.

> **Status: candidates for Jeff's review** (drafted 2026-11-28).
> - The text comes from Jeff's book and the articles listed under each entry.
> - Pictures in `images/placeholders/` are rough stand-ins. Each has a red "Replace with something you create" banner and names the figure from Jeff's own work that would replace it.
> - Until Jeff approves or replaces an entry, use it as written.
> - Don't add ideas from other authors.

---

## Stories and story mapping

*Sources: User Story Mapping (ch. 1–2); "The New User Story Backlog Is a Map"; "5 Story Mapping Mistakes".*

**It's simple.** A story map tells the story of someone using what we're making. Steps go left to right in the order you'd tell them. Details hang underneath.
*Picture: `images/team-at-the-wall-sketch.png`*

**Why not just a list?** A flat backlog is a bag of context-free mulch. You can't tell what the thing does, whether anything's missing, or what to build first. Spread the same work out as a story and all of that becomes visible.
*Picture: `images/placeholders/flat-backlog-vs-map.png` (consider replacing with the flat-earth and pile-of-leaves pictures from "The New Backlog")*

> **Don't waste time talking about specifications and requirements. Start telling the story about the people using it. If you can't tell that story, should you really be building it?**

**It has a shape.** The big story and the people in it hang above the map. The story runs from a beginning to an end. Activities sit over the steps that make them up, and the details, options, and things that go wrong sit below.
*Picture: `images/shape-of-a-map.png`*

**Then you slice it.** Horizontal slices through the details are releases. Each one is aimed at what specific people will do and get. Each one is a whole story, so we never release a car without brakes.
*Picture: `images/release-slices.png`*

**It's an ingredient, not the meal.** See *Where story mapping fits*, below: the map sits in the middle of a bigger board.

<details><summary>Why we bother</summary>

Shared documents aren't shared understanding. Two people can read the same words and picture different things, and nobody finds out until something's built. Telling the story together, out loud, at a wall, is how we find out where we disagree. A map is like a vacation photo: it means everything to the people who were there, and not much to anyone else. So retell the story whenever you share it.
</details>

## The evidence board

*Sources: Jeff's workshop handout on the work wall; this plugin; Jeff's wording, 2026-11-28.*

Lead with this line, word for word, then show the picture, **at half its usual size** (see core principles §5):

> "We'll be using an evidence board. Just like you've seen lots of times in detective movies."

*Picture: `images/evidence-board.webp`, half size (swap in a photo Jeff owns)*

Then the fuller description:

**We'll sync our brains.** Include this, word for word: *"We'll use the evidence board to sync our brains. I'll show you there what I've heard and understand. You'll make sure it reconciles with what you understand. What we're going for is shared understanding. Or, what our friends at Atlassian call a 'shared brain.' Which is sort of cool because my brain is digital... and yours is mostly meat I guess."*

**It changes as we learn.** Detectives don't make a new board every time they find a clue. They rush in and update it. We do the same: new evidence goes up, corrections are written over, stale things come down. Everything we discuss and decide goes on it: the frame, the people, the map, the risks, what we've built.

> **The board always shows what we know right now.**

**You pick how to see it.** A Claude Whiteboard you can rearrange and edit yourself, a web page, or Miro, FigJam or Mural.
*Pictures (only when they ask for examples): `images/example-board-whole.png` (the whole board, rough, every section labeled), then the same board as `images/example-board-whiteboard.png`, `images/example-board-webpage.png` and `images/example-board-miro.png`. Rough on purpose; core principles §5.*

**Colors mean something.** The color key next to the map says what each one means.

## The opportunity/epic canvas

*Sources: "Opportunity Canvas" (jpattonassociates.com/opportunity-canvas); User Story Mapping (ch. 7, "Frame Your Idea").*

**Why are you adding that feature?** Teams get asked to build things all the time, and often nobody can say who it's for or what problem it solves. The canvas is one page that answers that before we spend a dime.
*Picture: `images/opportunity-epic-canvas.png`, titled **Opportunity, now Epic, canvas** (Jeff's annotated canvas)*

**Red, then blue, then green.** The red problem side holds who has the problem, what it is, how they cope today, and why the business cares. The blue middle holds the solution idea and the budget. The green value side holds what people will do with it, how we'll know, how they'll find it, and what it means for the business.

> **The red side can be checked. Everything from the blue side on is a bet.**

<details><summary>How to use it</summary>

Do a fast first pass of 15 to 30 minutes. Fill in what you know, skip what you don't, and guess where you need to, but don't make big decisions on guesses. Guess is just another word for assumption, and we'll test those later. Fill out the problem side first. Designers cringe when we start from the solution, and they're right to. Work through it with a few people who have the answers and a few who need them. Nothing's precious here: change it to fit.
</details>

## The hypothesis

*Sources: User Story Mapping; Jeff's workshop handouts.*

**The whole canvas in five lines.** We believe [these people] have [this problem]. If we build [this], they will [do this], resulting in [this impact].
*Picture: `images/hypothesis.png`*

> **It's a bet, not a promise. Saying it out loud makes it testable.**

Once it's written down, we'll ask how confident you are. A little honesty here saves a lot of building later.

**Starting with just a problem? Then it's a problem hypothesis.** We believe [these people] [have this problem], and if we solve it, it will result in [this business impact]. That's a real problem hypothesis. When you choose a solution, it grows: the solution and outcome lines go in the middle.

## Starting with a problem

*Sources: Jeff's "Opportunity Canvas" article (One problem, many solutions), crediting Teresa Torres's opportunity solution tree.*

**You don't need a solution to start.** Often you're handed a solution packed with assumptions and told to build it. Ideally you'd start with the problem and fill in just the problem side of the canvas: Problems, Users & Customers, Solutions Today, Business Challenges.

> **Everything on the problem side is something you can verify. Everything from the solution rightward is an assumption.**

Then dig deeper into the people who have the problem, and how they cope today. That's where the best ideas for solving it come from.

## Exploring possible solutions

*Sources: Jeff; IDEO's rules of brainstorming; Bill Buxton, Sketching User Experiences; Google Ventures' Crazy 8s; design studio (Jim Ungar and Jeff White); Teresa Torres on compare and contrast decisions. Details in the skill's `references/ideation.md`.*

**One problem, many solutions.** Before you commit to building something, get lots of possible solutions out, then choose.

> **Your first idea is never your best. It's often your 8th, or my 10th, or your 8th combined with my 10th.**

**Quantity first, judgment later.** Build on each other's ideas ("yes, and"). Wild ideas welcome. Quick, rough sketches help: they're cheap and disposable, so nobody falls in love with one.

**Then compare.** Don't ask "is this idea good?" Ask "which of these looks most promising?" Each idea is a small card with a name, a sentence and a size (small, medium or large). Only the one you go forward with gets the full solution side of the canvas. The others stay on the board, in case a test says you guessed wrong.

## Where story mapping fits

*Source: Jeff, 2026-12-04.*

**Story mapping is like garlic.** You go to the kitchen to cook something, and you put garlic in it. But nobody goes to the kitchen just to make garlic. Nobody builds a story map as their only thing, either. It's one ingredient in a bigger recipe for launching a new product, or a new capability in the product you have.

**The rest of the recipe is on the evidence board.** Framing the idea, understanding the people, how they cope today, envisioning the experience, testing what has to be true, deciding what to measure, slicing small releases, building and learning. The story map sits in the middle of it and ties it together.

> **It may be more important than garlic. But it doesn't stand alone.**

Say it once or twice, lightly: when someone asks what story mapping is or what this plugin does, at the start of the tour, and at the tour's Map stop. That's also why Claude says "evidence board" for the whole thing and "story map" only for the map.

## Users: types, profiles, and proto-personas

*Sources: "Pragmatic Personas" (StickyMinds); User Story Mapping (ch. 7).*

**You are not your user.** It's easy to design for yourself, or for whoever spoke loudest last week. Writing down who the users really are keeps us honest.

**Start by naming types.** Brainstorm the kinds of people who'll use it, group the similar ones, and give each group a name. Expect somewhere between three and ten. Then pick the ones that most need to succeed.
*Picture: `images/type-profile-persona.png` (Jeff's drawing: types → profile → persona)*

**Profile the ones that matter.** For each important type, write what we know: what they're like, what they do, what makes them happy and what makes them angry. Mark the gaps.

**Give the most important one a name and a face.** Put on your novelist or screenwriter hat. A profile describes a pool of people; a proto-persona is one good example picked from that pool, a made-up but believable person who helps us tell the story. It's built from what we know and believe, not from research yet. The questions Claude asks here are there to make that person more real, and to find the best example in the pool.

**Each step replaces the one before.** A profile is a type with more detail. A persona is a profile with more detail. So the profile takes the type's place, and the persona takes the profile's place. One card per kind of user, never a profile and a persona of the same type. (You can step back down from a persona to a profile.)

> **Pass the relevancy test. If noting it wouldn't change what you build, leave it out.**

<details><summary>Find the differences that make a difference</summary>

Split users only when the difference changes what they do or need: how often, how expert, what they're trying to get done, what worries them. Systems and AI agents can be users too. They get a droid.

The map is a good test. When two kinds of user do the same activity, their cards sit side by side above it. Then ask: what's different about how each of them does it? If nothing is, if they don't need different things, they probably aren't different users.
</details>

## Today's journey

*Sources: User Story Mapping (journey maps and "today" stories); Jeff's workshop handouts.*

**First, how do people do it now?** Map the steps people take today. Under each step, put the pains, the joys, the questions, and the workarounds.
*Picture: `images/placeholders/journey.png` (consider replacing with a journey map photo from a workshop wall)*

> **Your solution has to beat what they already do.**

If they have no workaround at all, ask whether the problem is really that big.

## The backbone

*Sources: "The New User Story Backlog Is a Map"; "5 Story Mapping Mistakes" (#1 and #2).*

**Tell the story, beginning to end.** First agree where the story starts and where it ends. Then tell it as short verb phrases, in the order you'd tell it. Group the steps under activities, and note who does each one. When several kinds of user do the same activity, put all their cards above it, side by side.
*Picture: `images/shape-of-a-map.png` (point at the top rows)*

> **If every card is a noun, it's a feature list, not a story.**

**Mile wide, inch deep.** Get all the way to the end before going deep anywhere. You can't prioritize the backbone against itself, because you can't ship email without both writing and reading it.

## Expanding the map

*Sources: User Story Mapping (ch. 2, "Explore Details and Options"; ch. 17, the Asteroids lesson); "5 Story Mapping Mistakes" (#2 and #3).*

**Under each step: details, options, and what goes wrong.**
- What people do, see, and decide.
- What's a good-enough way to do it? Better? Best?
- What could go wrong, and how would they recover?
*Picture: `images/placeholders/expanded-step.png`*

> **Options aren't requirements. Nothing's a requirement until you decide it is.**

**Watch for map shock.** Break everything down at once and the map gets too big to hold in your head.

<details><summary>The Asteroids lesson, and flowcharts</summary>

In the old Asteroids game, shoot a big rock and it breaks into smaller, faster rocks. Shoot them all at once and the screen fills up and you die. Break stories down just in time, for the conversation you need now.

And don't turn the map into a flowchart. Keep one typical storyline left to right, and talk through the variations as you tell it. No one understood those flowcharts anyway.
</details>

## The release strategy

*Sources: "5 Story Mapping Mistakes" (#5); User Story Mapping (ch. 2–3); this plugin's notes from Pete's build.*

**Don't fill releases to capacity. Aim them at an outcome.** For each release:
- pick the people it's for
- describe what they'll do and how they'll benefit
- choose how you'll know it worked
- ruthlessly remove everything they won't need
- split and thin what's left
*Picture: `images/release-slices.png`*

> **The smallest successful release, not the smallest release.**

<details><summary>Build to learn, then build to earn — and when building is fast</summary>

A first release often goes to a small group of early adopters who have the problem and will put up with rough edges. Nail it before you scale it.

When Claude can build a working release in an afternoon, slices sized to a sprint matter much less. Slice by what each release will teach you, and by real deadlines like a holiday, a demo, or a season. And expect the plan to change: no release survives real use unchanged.
</details>

## The development strategy

*Sources: "Don't Know What I Want, But I Know How to Get It"; User Story Mapping (ch. 3, the Mona Lisa and the walking skeleton); "The New Backlog" (build order).*

**Within one release: what to build first, next, and last.** Building piece by piece, like bricks in a wall, only works if you get it right the first time. Painters don't work that way. They sketch the whole picture, then add color and form, then refine. In chess terms, that's the opening game, the mid game, and the end game.
*Picture: `images/placeholders/mona-lisa.png` (replace with Jeff's own Mona Lisa drawings)*

> **It's not iterating if you do it only once.**

<details><summary>The walking skeleton, and when Claude builds it</summary>

The opening game builds the thinnest version that works from end to end, so everyone can see the parts connect. Put the risky and dependent parts in early. Ideally no brand-new cards show up in the end game, only refinements.

When Claude is building, you don't need the ceremony. Claude still works like a painter: a fast rough sketch first, then you react, then it fills in the details.
</details>

## Risks and next best tests

*Sources: Jeff's Product Opportunity Evaluation handouts ("Expose and Test Your Risks"); "Opportunity Canvas" (assumptions and testing); Jeff's five questions as given on 2026-11-28.*

**You're probably wrong — about something.** Most ideas don't turn out as well as their creators expect. Great ideas look obvious in hindsight, not foresight.

**Five questions find the risks.** Rate each one from 1 to 5:
1. Do you understand the users and their needs, and how they satisfy them today?
2. When they see this solution, will they want to try it?
3. Can they easily learn to use it?
4. Can we build it predictably and at high quality?
5. Will they really keep using it and get value?
*Picture: `images/placeholders/risks-panel.png`*

**At 3 or below, ask two more questions.** What would you need to learn to be confident? What's the fastest, most cost-effective way to learn it? That's your **next best test**.

> **Design like you're right; test like you're wrong.**

<details><summary>What a next best test can be</summary>

Usually it's some research or watching users, a prototype, or a technical experiment. From small to large:
- a few conversations
- an afternoon paper prototype in front of people who know users well
- a five-person usability test
- a fake door, or a version done by hand behind the scenes
- a technical spike
- a release to learn with a handful of early adopters

Pick the cheapest one that answers the question. Agree beforehand what you'll do if the answer is yes, no, or maybe.
</details>

## Facts, assumptions and risks

**Assumptions are potential facts.** A fact is something we know, with evidence behind it. An assumption is something we think is true but aren't sure of yet, until we test it or get more evidence. That's why they share one panel on the board: facts first, then assumptions. When an assumption checks out, it moves up and becomes a fact.

> **Assumptions become risks when they must be true for your idea to succeed.**

Questions work the same way: once a discussion we still need to have is answered, it becomes a fact or a decision.

---

## Satisficing — good enough for now

*(Jeff's word from his teaching. Offer it whenever there's more to ask but they're eager to move on; core principles §2f.)*

**Satisfice means "good enough for now."** We could keep asking questions in this step all day. But a lot of the questions only start to feel important once you've gone deeper and seen where they matter. So it's fine to say "good enough for now," move on, and come back later. Nothing is lost: the open questions wait on the board as discussions we still need to have.

> **Satisfice: good enough for now.**

<details><summary>Where the word comes from</summary>

Herbert Simon, the economist and Nobel prize winner, used "satisficing" to describe how people really decide: when finding the best answer is impossible or costs too much, we settle on one that's good enough. It's usually explained as "satisfy" + "suffice." One account says Simon didn't invent it that way at all: he rescued an old word that he said was Scottish. Use this bit of trivia once, lightly.
</details>

---

## Measures

*Sources: "Opportunity Canvas" (Metrics, Business Impact); User Story Mapping (outcomes and impact).*

**What will people do, and how would we see it?** Decide what to watch and where on the map it happens:
- how many people use it, how efficiently, and how well it works for them
- how long it takes to learn
- how often they come back, and where they give up
*Picture: `images/placeholders/measures.png`*

> **Output is what we ship. Outcome is what people do. Impact is what that means for us.**

## Making it real

*Sources: User Story Mapping (telling the story); this plugin's visualize and narrative skills.*

**Hearing and seeing the story finds the holes.** A narrative tells the map from beginning to end. A design comic or UI screens show it. A storyboard does both. People notice what's missing the moment they can see it.
*Picture: `images/placeholders/design-comic.png` (the plugin draws real comics in its house art style)*

> **Walk the map to test it.**
