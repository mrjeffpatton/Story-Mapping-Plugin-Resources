# Exposing and Testing Risk — Jeff Patton's approach

Sources: Jeff's Product Opportunity Evaluation workshop handouts ("Expose and Test Your Risks," "Discover"), the opportunity canvas page, the Story Mapping Workshop Guide, and *User Story Mapping* chapters 3, 13 and 15.

## You're probably wrong

Your idea likely won't be nearly as good as you think. About 90% of tech startups fail. Pendo reported in 2019 that, based on aggregated anonymized usage data, 80% of features in the average software product are rarely or never used — maybe people couldn't find them, or they just weren't useful. Great ideas seem obvious in hindsight, not foresight.

"Are you right? What would you bet — lunch? A day's pay? A week's vacation? A new car? A new house?"

## Five confidence questions (1–5, fist of five)

Jeff's simplest approach (wording as of 2026-11-28):

1. Do you understand the users and their needs, and how they satisfy them today?
2. When they see this solution, will they want to try it?
3. Can they easily learn to use it?
4. Can we build it predictably and at high quality?
5. Will they really keep using it and get value?

5 = "Yes, absolutely!" … 1 = "No, definitely not." For anything at **3 or below**: *What would you need to learn to be confident?* Then: *What's the fastest, most cost-effective way to learn this?* That answer is the next best test. Low numbers or big spreads mean it's time to talk.

Next best tests are often research or watching users, a prototype, or a technical experiment or research. Claude should suggest good ones when people are stuck.

## Expose your beliefs

Using the opportunity/epic canvas, expose beliefs about:
- who the customers and users are, and their needs
- what they'll do with the solution (outcomes) and how you'll measure it
- how current behavior is bad for the business and how good outcomes will help it
- how, and how long, it'll take to build

The canvas's left side (problems, users, solutions today) can be verified with research; everything from the solution onward is an assumption. If you're honest, you'll be less than confident about some of them.

## Build to learn — the next best test

For each belief you're not confident about:
1. **What would we need to learn to be confident we're right?**
2. **What's the fastest way to learn it?**

The answer is usually a learning activity — a test. What comes out is information to improve the idea, or to kill it and pivot. This is the *other* meaning of MVP (Lean Startup's): your **next best test**.

Really think about the *fastest* way. You could spend weeks building a great functional prototype, recruit ideal users, and spend days testing — or spend an afternoon on a paper prototype and put it in front of people in your organization who know users well enough to pretend to be them.

The heartbeat of discovery is the **validated learning loop**: make sense of what you understand → expose risks and build a test → test → make sense of what you learned. (Lean Startup's build-measure-learn.)

## Two tests from the book

**Show them a comic** (ch. 15). The people behind JSTOR, the library of scholarly articles, had an idea for students and a few beliefs about their problem. Before writing any software they drew a short comic of a student with the problem and their solution. They interviewed students about how things work today first, then walked them through the comic. Within days they'd learned that some students didn't have the problem at all. If the person has a design comic from **envision-the-experience**, it's already a test they could run this week. Ask about today *before* showing it. It won't tell you whether the thing is easy to use.

**Rehearse it** (ch. 13, from Erin Beierwaltes and Aaron White). When a team is sure its map is right, give a few people a persona and a goal, but no instructions, and let them act it out with whatever exists. Others watch without helping. Then have the actors map what they *actually* did, before they see the original. The differences between the two maps are the holes. It takes an afternoon.

**Watch, don't demo.** Showing it off and asking "would you use this?" gets you politeness. Give people something real to get done, and keep quiet. "That's great" teaches you nothing. "Now that I'm using it, I wish it…" is what you came for.

## Test ideas by question (examples to offer, not a menu to impose)

| Low confidence on… | Fast ways to learn |
|---|---|
| 1. Understand the problem | interview and observe people who have it; tap existing sources — customer service, reviews, professional services, product metrics; map today's journey |
| 2. Will they try it | prototypes to test desirability — from paper to clickable — shown to real or stand-in users |
| 3. Can they learn it | a rough design, a prototype, and simple usability testing |
| 4. Can we build it predictably | small technical experiments to test feasibility; build the riskiest part of the walking skeleton first |
| 5. Will they keep using it and get value | a **release to learn** with customer development partners — measure real use, then interview and observe |

## Release to learn

When the only real evidence is people using it over time: release to a small group, don't build to scale.
- **B2C:** a small percentage of users, ideally selectable by geography and usage pattern.
- **B2B / internal:** a set of early adopters — **customer development partners** — who have the problem, want it solved, and have patience for imperfect solutions.
- Hold back features they won't need, operational and go-to-market support, and scale and performance.
- Measure use; interview and observe to understand why. Iterate until awesome.
- **Nail it before you scale it.** Don't invest in building something well until you're confident it'll succeed.

## Assumption mapping

For a more structured way to map and rank assumptions, Jeff recommends David Bland's approach and his book *Testing Business Ideas* (with Alex Osterwalder). Mention it as a further reference if they want more; don't replace this skill's simple confidence × cost ranking with it unless they ask.

## In the story map file

```markdown
## Risks & Tests

### T1: Will parents trust online triage? — tests A7
- **Confidence (1–5):** problem 4 · will try it 2 · can learn it 3 · can build it 4 · will keep using 2
- **What we need to learn:** whether parents follow the "stay home / come in" advice
- **Fastest way to learn:** paper prototype with 5 parents from the partner clinic this week
- **Decision rule:** if 4 of 5 would follow it, keep triage in R1; otherwise move it to R2 and keep "call the nurse"
- **Owner / date:** Priya, by Nov 28
- **Result:** (pending)
```
