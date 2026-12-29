# Development Strategy — Jeff Patton's approach

Sources: Jeff's "Don't Know What I Want, But I Know How to Get It" (the Mona Lisa), *User Story Mapping* (ch. 4, planning to finish on time; also ch. 9, 10, 16 and 18), and Jeff's notes for this plugin. Jeff will add more.

## Release strategy vs. development strategy

- **Release strategy:** what goes to people in each release, and what we expect to happen (target users, outcome, metrics, impact).
- **Development strategy:** for one release, what we choose to build and review first. Its purpose is to finish more predictably by front-loading the risky things and the things other work depends on.

## The Mona Lisa

- **Incrementing** builds a fully formed idea one finished piece at a time — like painting the Mona Lisa one corner at a time. It needs a fully formed vision and dead-accurate estimates.
- **Iterating** starts with a rough sketch of the whole ("woman in a pastoral setting"), then builds it up in layers, seeing the whole and adjusting at each pass.
- "It's not iterating if you do it only once."
- Good development strategies do both: build all the major parts a little at a time, and improve them as you learn.

## Walking skeleton

The thinnest end-to-end version that helps the builders see it working and relieves risk by making sure all the parts are connected. Alistair Cockburn's term. Like a painter's sketch on the canvas before painting, or an author's rough first draft before refining it into something to publish. It's a development slice, not a release.

## Rocks and Asteroids

Stories break into smaller stories. When building a release, break *its* cards into smaller buildable parts — but only that release. Shatter every rock on the map at once and you'll be overwhelmed (the Asteroids game).

## Opening game, mid game, end game

For each card in the release:
- **Opening game:** the least we can build to see it work.
- **Mid game:** fuller features; more complete.
- **End game:** refine and polish.

Some cards aren't played until mid game. Ideally **no new story cards get played in end game** — only refinements to things already done. That's how we can be confident we're releasing the best thing we can, in time. Don't build "a car without brakes": every major part should exist early, even if crude.

The same goes for good, better, best: get to good everywhere before going for better anywhere.

## Front-load risk and dependencies

- **Risk:** the parts we're least sure we can build, integrate, or make perform — and the parts we're least sure users will accept. Do them early, while there's time to change course.
- **Dependencies:** what must exist before other work can start — access to outside systems, data, environments, decisions. Example: connecting to outside resources before doing a big job.
- **Put what you don't know on the map.** In the book (ch. 4), a team at SEP added "risk stories": cards for what they still had to learn. The map finally showed how big the job really was, and as risks got settled, the customer could see progress even when few features were finished.

## Treat the estimate as a budget

Before building, the people who'll build it estimate it, because they understand it best. From then on it's a budget to spend, not a promise to defend. Every small piece shows what things really cost. Halfway through the money and a third of the way through the work is worth knowing in week three, not week ten. Then borrow from somewhere: thin a card, or drop one from better to good enough.

## Review points

Stop and look at the whole thing working — after the skeleton, after mid game — with the team, stakeholders, and sometimes customer development partners. Adjust the plan at each review.

## Looking at what you built

**The people who built it look first,** without an audience, so they can be honest. Grade three things from 1 to 5, out loud, because the grading starts the useful arguments:
- **How it feels to use:** straightforward? As good as we hoped?
- **How well it works:** is it solid, or are more bugs lurking?
- **How well it's made:** easy to build on, or did we just write next year's mess?

**Then two questions, kept apart:**
1. Did we build what we agreed to build? If so, well done. Say it.
2. Now that we can see it, is it what we need? Often not quite, and that's normal. Each change becomes a card.

Alistair Cockburn told Jeff that for every story you write, you should plan on three: the story, the fix, and the fix for the fix. Leave room for it.

**Then everyone else, once there's enough for them.** One small piece rarely means anything outside the team:
- **Users:** enough to finish something they really want to do. Watch them do it; don't demo it.
- **Customers:** enough to see why it's worth paying for.
- **Stakeholders:** progress toward the release, not a list of small parts. Start by reminding them who it's for and the outcome, and tell them why it looks like a sketch.

## In the story map file

```markdown
## Development Strategy

### R1 — development strategy
- **Walking skeleton:** pick a child → see three fixed slots → confirm → get a text, end to end with fake data
- **Front-load risks:** live availability from the scheduling feed [A6]
- **Dependencies:** scheduling feed test access before any real-availability work
- **Review points:** after the skeleton; after mid game with two partner families

#### See next available slots
- opening: show three hard-coded slots
- mid: real availability from the feed [needs: feed access]
- end: loading and empty states
#### Fix a wrong booking
- mid: front desk can cancel and rebook
- end: clearer error messages
```

The visual view shows each card's opening/mid/end parts in a table, marks cards "not played yet" in opening game, and warns about any card first played in end game.

## When Claude builds it

A development strategy is for organizations building software a piece at a time. When Claude is building a release in the session, there's little need for a formal one. The idea still applies at a small scale. Claude works like a painter or a writer: a fast rough sketch of the whole release first, then the person reacts, then Claude fills in the details and refines it. That's sketch → color and form → refinement (the Mona Lisa), or opening → mid → end game, without the paperwork.
