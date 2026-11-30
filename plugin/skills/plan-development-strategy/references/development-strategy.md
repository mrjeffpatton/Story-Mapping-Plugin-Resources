# Development Strategy — Jeff Patton's approach

Sources: Jeff's "Don't Know What I Want, But I Know How to Get It" (the Mona Lisa), *User Story Mapping* (chapters on planning to build less and to finish on time), and Jeff's notes for this plugin. Jeff will add more.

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

## Front-load risk and dependencies

- **Risk:** the parts we're least sure we can build, integrate, or make perform — and the parts we're least sure users will accept. Do them early, while there's time to change course.
- **Dependencies:** what must exist before other work can start — access to outside systems, data, environments, decisions. Example: connecting to outside resources before doing a big job.

## Review points

Stop and look at the whole thing working — after the skeleton, after mid game — with the team, stakeholders, and sometimes customer development partners. Adjust the plan at each review.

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
