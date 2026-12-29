# Release Strategy — Jeff Patton's approach

Sources: Jeff's plugin notes, *User Story Mapping* (chapters 2–4, 11, 14), the Story Mapping Workshop Guide, the Product Opportunity Evaluation workshop handouts, the Story Map Quick Reference, and "5 Story Mapping Mistakes." Jeff will extend this.

## The core idea

Slice out a series of **smallest successful releases**. Each release focuses on a **subset of users and problems**; then grow the users and problems solved over time. Release strategies may also move from **good enough → better → best**.

There's always more to build than time and money allow. You and your customers can imagine a perfect version that does everything — and it would cost a fortune and take forever. The real challenge: *What's the smallest version that's successful, useful, and still the cheapest to build?* Then how do you follow it with more successful releases?

## The slicing mechanics

- The map's vertical axis carries priority; **horizontal slices** (tape lines on a wall) mark releases.
- Each slice should be **holistic** — spanning the users and the story it serves, start to end — not a horizontal layer of the architecture.
- The smallest set of steps that lets target users reach their goal is a viable release.
- Note the target outcomes for each slice beside it.
- Don't prioritize backbone activities against each other; they're all essential. Prioritize the options and details beneath them.
- **Read down the left edge.** Each slice is named for its outcome, so the left edge is a roadmap made of benefits, not features. If it reads like a feature list, rename the slices.

## What each piece is for (when a group can't agree)

From a story in the book (ch. 2) about a credit union building online banking. The group labeled every card with why it was there, then talked about the disagreements:
- **Differentiator:** sets us apart from the competition
- **Spoiler:** takes away someone else's differentiator
- **Cost reducer:** makes it cheaper for us to operate
- **Table stakes:** we need it just to be in the game

One person's differentiator is often another's table stakes. That argument is the point, so have it before slicing. Offer this only when a group is stuck on what matters; it doesn't replace starting from an outcome.

## Anchor every release to an outcome (mistake #5 fix)

1. Decide which users each release focuses on.
2. Describe in a sentence or two how those users will do things better. Faster? Better? Those are the outcomes.
3. Define a few metrics that show whether they really are.
4. Ask what users need to do to reach those outcomes. Ruthlessly remove everything they won't need.
5. For each remaining item, **split and thin**: what's the minimum needed for users to succeed? What can wait?

Releases anchored this way end up smaller and more successful than people expect.

## Where will you play? How will you win?

Roger Martin (HBR, "The Big Lie of Strategic Planning") distills strategy to two questions. Use them to focus a release:
1. **Where will you play?** Which market — which customers and users? The sharper the focus, the clearer the strategy.
2. **How will you win?** What will you offer them that's better than their other options today?

One simple way to find a focused release: choose a target market (a specific type of customer and user), then refine further by choosing specific jobs or activities to focus on. Slice the map based on that choice.

## Articulate each release — output → outcome → impact

1. Description and **output** — what's in it: the cards in the slice
2. Target audience — who you're focusing on; who's not included
3. **Target outcome** — how you expect the target audience to use the release and benefit
4. **Metrics** — short-term measurable signs of the outcome
5. **Impact** — the business benefit expected from *this* release: the epic canvas's Business Impact, tailored to this release's users and size (a release to learn may only aim to learn whether the impact is reachable)
6. Approach to release and to measuring outcomes after delivery
7. Target date
8. Size or budget, where appropriate

## MVP and why it doesn't mean what you think

Three definitions in circulation:
1. **Smallest successful release** — the original meaning (Frank Robinson, SyncDev, 2001).
2. **Next best test** — Eric Ries's *Lean Startup* (2011) meaning: the smallest thing you can do to learn. Conceptually sound but confusing — "viable" and "product" don't mean what people think.
3. **The anti-definition: "crap, but it works"** — what companies end up with when the first two get lost in translation.

Use target outcomes to say what "minimum" and "viable" mean. Choose learning outcomes and/or outcomes that measure market success. Prefer "smallest successful release" and "release to learn."

## Build to learn, then build to earn

**Early tests aren't software at all.** If you think you know what to build, look hard at your assumptions about users and outcomes. The best early tests may be interviews, prototypes at various fidelities, and other clever approaches that may not involve software.

**Last-best tests are software.** Sometimes the only way to be confident is to see people using it. But don't ship less-than-viable to everyone and cross your fingers.

**Release to learn:**
- Release to a small, closed group of **customer development partners** (CDPs) who fit an **early adopter** profile: they have the problem, they're motivated to solve it, and they'll tolerate imperfect solutions. (Early adopters don't need reviews or evidence; think Kickstarter backers.)
- For B2C, release to a small percentage of users, ideally selectable by geography and usage pattern — no sense releasing to people who'll never try it.
- For B2B and internal products, choose a set of early adopters.
- **Hold back** features they won't need (a game would ship a couple of levels; business software would hold back configuration); **operational and go-to-market support** (customer service, sales, marketing); and **scale and performance** — build it just well enough for the small group. Keep track of what you held back; you'll likely need it for the full release.
- After every release to partners: use metrics to see real use, then interviews and observation to understand why they do or don't use it as expected — they rarely do on early releases.
- Plan to release to partners several times. **Iterate until awesome.**
- Target outcomes for a release to learn are about **learning**, not adoption or growth.
- **Nail it before you scale it.** Find minimum and viable for everyone by shipping less than viable to a few people. Then release to earn — to the whole customer base.

## Release strategy is not development strategy

The release strategy decides what goes to people and what we expect to happen. How a team builds a release — walking skeleton, front-loading risks and dependencies, opening/mid/end game (the Mona Lisa) — is the **development strategy**, handled by the plan-development-strategy skill. A walking skeleton is a development slice, not a release.

## Questions to ask when a release looks too big

- Can we focus on fewer users? A narrower situation?
- Can we solve fewer problems first?
- Is there a good-enough option for this step instead of the better/best one?
- What can we hold back because only scale needs it?

## Slicing when building is fast

When an AI can build a working release in hours, as Claude did for Pete's vinyl-collection app (R1 live by lunch, R2 the same night), slices sized to what a team can build in a sprint matter much less. Pete put it this way: "the AI build process is so fast that traditional slices may or may not feel as relevant." Slice instead by:
- **What each release will teach you.** For example: "Will he really catalog every record?" or "Will family really shop from the list?"
- **Real deadlines.** For example, holiday gift shopping, a demo, or a season.

Each release still has target users, a target outcome, metrics and impact. Then expect the plan to change. No release survives real use unchanged, and the next one is never what you predicted, so look at what you learned before building the next slice.
