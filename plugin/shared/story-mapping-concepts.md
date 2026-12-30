# Story Mapping Concepts — Jeff Patton's vocabulary

Use this as the shared vocabulary for every skill. **What Jeff says now comes first,** and this plugin holds his current thinking. After that come his newer articles, then his book *User Story Mapping* (O'Reilly, 2014), then anyone else. Where the book differs, `book-guide.md` says how. If another author's idea isn't covered here, don't introduce it as part of story mapping without saying it comes from elsewhere.

## Why we map

**Shared understanding.** Teams (and teams of AI agents) need it to communicate, solve problems, and build together. If two people use the same name for a customer, problem, or solution but imagine it differently, that is a *lack* of shared understanding. Shared understanding means we say the same thing *and* mean the same thing. Collaborating with stories exists to create and preserve it. Atlassian calls this building a "shared brain."

**Shared documents aren't shared understanding.** There is no perfect document. Understanding comes from documents, models, and examples *plus* conversation with people who understand them. A document is like a **vacation photo**: for the people who were there, it brings back everything that happened; for others, it's just a picture. Use maps as mementos of conversations, and retell the story when sharing them.

**Stories are about outcomes.** A story map tells how people (or systems) will use what we make to get value. That's the **outcome**. We use our understanding of how they'll use it to decide exactly what to build — the **output**. The organization benefits when enough people get that value — the **impact**.

- *Output*: what we make and launch — products, features, capabilities. Measured with time, cost, scope, quality.
- *Outcome*: **the benefit people using your product get.** You see it in what they do, say, and feel as a result. Jeff's mantra: **see it, try it, use it, keep using it, say good things** (acquisition, activation, retention, referral).
- *Impact*: **the benefit your organization gets as a consequence** — revenue, cost, growth, reputation, mission. It's a lagging indicator: it comes from helping people, never the other way round.
- **Outcome and impact pull against each other.** Customers don't want what you want: not your market share, your NPS or more time in your app. If an "outcome" is something only the company wants, it's impact; ask what *they* want. Some people say "user outcome" and "business outcome"; Jeff keeps them apart as outcome and impact so the tension stays visible.
- Business problems aren't customer problems; output isn't outcome; business value isn't customer value.

**Stories solve two problems:** documents don't communicate as well as we think, and there's always too much to build. Maps help with both: they build shared understanding *and* help us build less.

**Origin.** Mapping a story on cards is an old pattern. Screenwriters and directors lay out scenes on index cards — David Lynch reportedly said that once you have ideas for 70 scenes on 3×5 cards, you have a feature film, and his editing room wall was covered in rows of scene cards. Jeff first wrote about the practice in "How You Slice It" (2005) and named it story mapping in "The New User Story Backlog Is a Map" (2008). Story mapping is a pattern sensible people discover, not an invention — similar to Indi Young's mental model diagrams and Todd Warfel's task analysis grid.

**Flat backlogs lose the story.** A flat, prioritized list of stories is "a bag of context-free mulch": it hides what the system does, makes it hard to know if anything is missing, and makes release planning miserable.

## Stories are like rocks (and asteroids)

A big story (often called an **epic**) breaks into smaller stories, just as a big rock breaks into smaller rocks — they're all still rocks. Telling and mapping a story is one of the main ways to break a big idea into smaller parts.

**The Asteroids lesson** (book ch. 17): in the old Asteroids video game, shooting a big rock breaks it into smaller, faster rocks. If you shatter every big rock at once, the screen fills with small fast rocks and you die. Same with backlogs: break big stories down **just in time**, a chunk at a time, for the conversation you need to have now. Leave the rest big.

**Rocks can go back together** (ch. 17). Asteroids can't be un-shot, but stories can. When there are too many tiny cards, or a backlog of hundreds, cluster the ones that seem to belong together, give each cluster one title that says what it's really about ("improve entering and editing comments," not "UI improvements"), and list the small ones inside it.

**Bake cupcakes, not layers** (ch. 10). Split a big thing into small whole things you can taste, never into the front end first and the database last. As Jeff's friend Luke Hohmann puts it, deliver half a baked cake, not a half-baked cake.

**The right size depends on who's talking** (ch. 11). For users, a story is the size of a need. For the business, it's the size of an outcome. For the people building it, it's a few days' work. None of them is wrong, so don't tell someone their story is "too big"; break it down with them when you need to.

## The shape of a map

**Above the map** hang:
1. **The big story** — what frames the whole map: an opportunity/epic canvas, a hypothesis statement, or a short brief.
2. **User models** — who (or what system) the story is about: actors, user types, profiles, or lightweight personas, and the kinds of organizations they work for when that changes what they need.
3. **Other relevant information** — product principles, constraints, dependencies, anything people need to discuss.

**Left to right: narrative flow.** The map tells a story from a **beginning** to an **end**. Decide where the story starts and ends first. (Jeff's example: the story of creating this plugin began when he sat down with Claude and said he wanted to build it; it ends when the plugin is built and used. He could later start it earlier, when he got the idea, or end it later, when someone else succeeds with it.)

**Every card is a short verb phrase** saying what a person or system does — "compose message," "choose a time." If every card is a noun, it's a *feature decomposition*, not a story map. Watch for vague verbs like "manage" or "process"; choose verbs that reveal intention ("make an approval or refusal decision," not "process a loan").

**Steps (user tasks)** are the building blocks: what people do, in the order you'd tell the story.

**Activities** summarize a group of steps people do toward a bigger goal — "write an email message" sits above "address it," "write the body," "attach a file." Activities go at the left edge of their group of steps.

**The backbone** is the activities and high-level steps across the top. It tells the whole story at a glance. Backbone items aren't prioritized against each other — you can't ship email without both composing and reading.

**Who does it.** Above each activity, note which user type or system performs it. Maps can tell a system's story too: treat the system like a person, give it a start, and write the verb phrases it does.

**Typical flow, not correct flow.** There's no single right order. People skip steps, repeat them, do them in different orders. A map is for many users and tells many stories; we arrange steps in an order that helps us tell them. Handle variations in conversation ("people usually do this, but some skip ahead"). A story map is not a flowchart, workflow, or UML model. Keep it flat — the vertical axis is for detail and priority, not branches. When two users act at once, put them side by side, starting with the one you'd naturally begin the story with.

**Below each step (the body or "ribs")** go details, smaller steps, and options:
- **Details** — break the step into what people would do, see, and decide. UI details, business rules, and data elements are fine here.
- **Good, better, best** — what's good enough? Better? Best? Impossibly good? Not great but acceptable? Put all the options in the map. Options aren't requirements; nothing is a requirement until you decide it is.
- **What goes wrong** — what could go wrong at this step, and what would people do to recover? Map those steps too.
- **Other users** — who else shows up in this part of the story?
- Play "wouldn't it be cool if…" Think blue-sky. Scope comes later.

## Goal level

Borrowed from Alistair Cockburn's use-case goal levels:
- **Functional** ("sea level"): something you start and expect to finish before doing something else — like taking a shower. You'd stop only for an emergency.
- **Sub-functional** ("fish level"): the smaller parts of a functional task.
- **Summary** ("kite level" and up): bigger goals made of many functional tasks.

Any step can be decomposed almost infinitely or rolled up into bigger summaries. A map has a **general goal level** — keep the backbone's steps at roughly the same level. Almost every step could be exploded into its own map. Altitude example: "get ready for work" (summary) → "make breakfast" (functional) → "make toast" (sub-functional).

## Common mistakes (from "5 Story Mapping Mistakes")

1. **Losing the story** — mapping features left to right and breaking them down. Fix: people, a beginning and end, verb phrases.
2. **Getting lost in the details** — hundreds of cards, **map shock**. Fix: "mile wide, inch deep"; get to the end before going deep; come back up.
3. **Worrying too much, too early, about flow, branches, and "what-abouts"** — turning the map into a flowchart. Fix: typical flow first, all the way to the end; variations in conversation; keep it flat. **What-abouts have a time and place:** once the story's whole, use them, with a fair bit of pessimism, to consider what might go wrong and to find alternatives.
4. **Mapping the whole product to add a single feature.** Fix: map only that feature's story — from when people first meet it to when they get value. Optionally use a high-level backbone of the product to see where else it touches.
5. **Not anchoring releases to an outcome** — arguing about what fits in release 1. Fix: pick target users, describe the outcome, choose metrics, ruthlessly remove what they won't need, then split and thin what's left.

## Releases and MVP

**Slicing.** The vertical axis carries priority. Horizontal slices (tape lines on a wall) mark releases. Each slice should be a whole, viable experience for its target users — the smallest set of steps that lets them reach their goal.

**Smallest successful release.** The original meaning of MVP (Frank Robinson, SyncDev, 2001): the smallest release that's successful. Because "MVP" now means three different things — the smallest successful release; Eric Ries's *Lean Startup* sense of the next best test to learn; and the anti-definition, "crap, but it works" — prefer **smallest successful release** and **next best test**, and define "minimum" and "viable" with target outcomes.

**Each release is anchored by** a target audience (who's in and who's out), a **target outcome** (what they'll do and how they'll benefit), the **metrics** that show it, and the **impact** expected for the business — the epic canvas's business impact, tailored to this release. Together with the release's **output** (the cards in its slice), that's the chain: output → outcome → impact. Also: an approach to releasing and measuring, a target date, and a size or budget.

**Where will you play? How will you win?** (Roger Martin's two strategy questions.) Make releases smaller by focusing on fewer users or fewer problems, then grow the users and problems solved over time. Releases can also move from good enough → better → best.

**Build to learn vs. build to earn.** A *release to learn* goes to a small group of early-adopting **customer development partners** — people who have the problem, want it solved, and will tolerate rough edges. Hold back features they won't need, operational and go-to-market support, and scale. Measure, interview, and **iterate until it's successful — "nail it before you scale it."** Then *release to earn* to everyone. The release to earn is the first truly viable product. The map usually builds **from** a release to learn **toward** it. Learning isn't a stage you finish; it's a goal of every release.

## Release strategy vs. development strategy

The **release strategy** decides what goes to people in each release and what we expect to happen. The **development strategy** decides, within one release, what we build and review first so we finish more predictably. They're different decisions.

**The Mona Lisa.** Jeff's metaphor from "Don't Know What I Want, But I Know How to Get It": an *incremental* painter finishes the Mona Lisa one corner at a time — which only works if you know exactly what you want and your estimates are dead accurate. An *iterating* painter sketches the whole picture roughly first, then builds it up in layers, seeing and adjusting the whole as it goes. "It's not iterating if you do it only once." Good development strategies iterate *and* increment.

**Walking skeleton** (Alistair Cockburn's term): the thinnest end-to-end version of a release, so the builders can see it working and know all the parts are connected. It relieves risk. It's the painter's sketch on the canvas, or the author's rough first draft. It's a development slice — **not a release**.

**Opening game, mid game, end game.** Take one release and break its cards into smaller buildable parts (the rocks breaking into smaller rocks — just for this release). For each card: *opening game* — the least we can build to see it work; *mid game* — fuller, more complete; *end game* — refine and polish. Some cards aren't played until mid game. Ideally **no new cards get played in end game** — only refinements — so we can be confident we're releasing the best thing we can, in time. Front-load what's risky and what other work depends on (like connecting to outside resources before a big job). Don't build "a car without brakes."

## Discovery and risk

Most ideas fail. Pendo reported in 2019 that about 80% of features in the average software product are rarely or never used. **Design like you're right; test like you're wrong.**

The opportunity/epic canvas's left side (problems, users, solutions today) can be verified with research. Everything from the solution onward is an assumption. Find the riskiest assumptions and test them before building at scale. For each belief you're not confident in, ask: **What would we need to learn to be confident? What's the fastest way to learn it?** That's the **next best test**.

## Collaboration tricks

1. Externalize your thinking — cards, stickies, whiteboards.
2. Say less — let pictures and arrangement communicate.
3. Intuition before analysis — move fast at first.
4. Fewer people — 2–5 per working group.
5. Time-box (10–25 minutes) and **satisfice**: "Is this good enough for now?"

Speak in examples: obvious, typical, complicated, terrible-awful-no-good-very-bad-day, and terrific-happy-day examples.
