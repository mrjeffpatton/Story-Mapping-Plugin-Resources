---
title: Clinic Booking
type: storymap
created: 2026-11-16
updated: 2026-11-17
---

# Clinic Booking — Story Map

> Example file showing the format. The content is invented for illustration.

## Progress
| Step | Status | Note |
|---|---|---|
| Get some context | done | idea notes shared |
| Frame the problem | done | |
| Frame the solution | done | budget talk skipped |
| Explore possible solutions | done | kept the original idea |
| Dig deeper on users | open | Triage Assistant: decide later |
| Map the solution | done | |
| Expand the map | done | |
| Create your release strategy | open | R2 cost not discussed |
| Development strategy & build | open | R1: 4 of 10 built |
| Release and learn | not yet | |
| Map your users' journey today | done | done before mapping |
| Envision your solution | open | R1 comic + screens; not shown to families yet |
| Identify metrics | open | M1–M4; spot checks not planned |
| Test confidence & find your next best test | open | T1 feed spike not run |

Now: Development strategy & build

## Source Material
- **Idea notes** — `notes/clinic-booking-idea.md` — the team's write-up of the idea: parents, phone holds, early ideas (shared 2026-11-16)

## Big Story

### Opportunity/Epic Canvas
- **Users & Customers:** parents of children under 12 at our three clinics; front-desk staff
- **Problems:** parents spend 15–25 minutes on hold to book; they're unsure whether a symptom needs a visit [A4]
- **Solutions Today:** phone calls; walk-ins; urgent care down the road
- **Solution Idea:** let parents book a same-week visit from their phone
- **What Will Users Do To Get Value?:** book a visit in under 2 minutes without calling, and know what to expect
- **Adoption Strategy:** hold message pointing to the app; front desk mentions it at checkout
- **User Metrics:** share of bookings made online; time to book; no-show rate
- **Business Challenges:** front desk overloaded every morning; parents go to urgent care instead [A2]
- **Business Impact:** fewer booking calls; fewer visits lost to urgent care

### Hypothesis
We believe
[parents of young children at our clinics] are [frustrated they can't book a visit quickly by phone]:
If we build [phone booking with next-available slots]
They will [book online in under 2 minutes, relieved it was quick and confident it's right]
Resulting in [fewer front-desk calls and fewer visits lost to urgent care]

### Solutions We've Considered
| Solution | Description | From | Size | Status | Who |
|---|---|---|---|---|---|
| Book online | Phone booking with next-available slots | on hold | Medium | chosen | you |
| Call-back with a slot | Leave your number; we call back with today's best open slot | on hold, re-dialing | Medium | parked | you |
| Sick-visit block | Hold back an hour each day for same-day sick visits | no slots | Small | parked | Claude |

## Users

### Dana — Busy Parent
- **Card:** persona
- **Kind:** person
- **Why different:** books for someone else, usually in a hurry before work
- **About:** 38, two kids, works early shifts at a distribution center — proto-persona (hypothesis)
- **Behavior:** books 3–4 visits a year per child, usually 7–8am at home [F1]; coordinates pickups with her partner by text
- **Motivations:** pains — long holds [F2]; obstacles — not sure if it's serious enough to come in [A4]; joys — a same-day slot before her shift

### Front Desk Staff
- **Card:** profile
- **Figure:** hair: curly; props: headset; glasses: round
- **Kind:** person
- **Why different:** confirms and fixes bookings rather than making them
- **About:** three per clinic; long-tenured; know many families by name
- **Behavior:** answer phones 7–10am; reconcile the day's schedule; handle walk-ins
- **Motivations:** pains — phones ringing while families wait at the desk; rewards — a calm morning

### Triage Assistant
- **Card:** type
- **Kind:** agent
- **Description:** an AI helper that suggests whether a symptom needs a visit — later releases only [A7] [S3]

### Grandparent Helper
- **Card:** type
- **Figure:** pose: cane
- **Kind:** person
- **Description:** books on a parent's behalf when the parent is at work

### Clinic Scheduling System
- **Card:** type
- **Kind:** system
- **Droid:** sentinel
- **Description:** holds doctors' availability; sends reminders

## Other Context
- **Product principles:** never make a parent feel judged for booking
- **Constraints:** must use the existing scheduling system's availability feed [A6]

## Today's Journey
Begins: Dana notices her son is sick · Ends: a visit is booked
User: Busy Parent

### Activity: Decide whether to see a doctor — Dana
#### Step: Notice the child is sick
- pain: unsure if it's serious enough to call [A4]
- context: early morning, at home, before work
#### Step: Ask other parents
- workaround: posts in the class group chat

### Activity: Book a visit by phone — Dana
#### Step: Call the clinic
- pain: on hold 15–25 minutes [F2]
- idea: see open slots without calling
#### Step: Agree on a time
- joy: gets a same-day slot sometimes

## Story Map
Begins: Dana decides her son should see a doctor · Ends: she arrives knowing what to expect
Goal level: functional

### Activity: Book a visit — Dana, Grandparent Helper
#### Step: Choose the child and reason
- Pick the child from saved profiles [R1] [good] [built 2026-11-26 12:10]
- Pick from common reasons [R1] [good] [built 2026-11-26 12:10]
- Describe symptoms in own words [R2] [better]
- Get advice on whether to come in at all [best] [A7]
- No reason fits — leave a note for the nurse [recover] [R1] [S2]
#### Step: Pick a time
- See next available slots [R1] [M1] [D2] [built 2026-11-27 09:40]
  - why: parents want a slot that fits before work [F1]
  - looks like: the R1 slot screen in the design comic, panel 2
  - build: availability comes from the scheduling system's feed [A6]
  - claude (2026-11-27): the feed spike (T1) hasn't run yet, so "real slots" is still an assumption
- Show a slot is taken while you look [R1] [recover] [added 2026-11-27]
- Filter by preferred doctor [R2]
- No slots this week — join a waitlist [recover] [R2]
#### Step: Confirm the visit
- Get confirmation on screen [R1] [M3]
- Add to phone calendar [R2] [better]

### Activity: Prepare for the visit — Dana
#### Step: Get reminded
- Get a text the day before [R1] [M2] [built 2026-11-27 09:40]
  - why: no-shows cost the clinic a slot someone else needed
  - build: the scheduling system already sends texts; reuse its template
- Reschedule from the reminder [R2]

### Activity: Send reminders — Clinic Scheduling System
#### Step: Send a reminder
- Text parents the day before [R1]

### Activity: Get to the clinic — Dana
#### Step: Find the clinic
- Get directions from the confirmation [R2]
- Running late — tell the clinic [recover] [R2]
- Share the visit with a partner [best]
#### Step: Check in
- Check in from the parking lot [R2] [better]
- Skip the clipboard: forms filled ahead [best]

### Activity: Check the booking — Front Desk Staff
#### Step: Review today's online bookings
- See online bookings in the existing schedule [R1] [A6]
- Fix a wrong booking [recover] [R1]

## Releases

### R1: Nail it at Riverside — build to learn
- **Description:** a first booking flow for partner families at one clinic
- **Target users:** busy parents at the Riverside clinic booking routine sick visits (not: specialists, newborn checkups)
- **Target outcome:** partner families book routine visits on their phones without calling, and tell us what's missing
- **Metrics:** M1, M3
- **Impact:** fewer booking calls at Riverside — enough to decide whether to roll out
- **Approach:** release to 30 customer development partner families; weekly interviews; iterate until they'd be upset to lose it
- **Target date:** end of Q1
- **Budget:** one team, one quarter

### R2: All parents at Riverside — build to earn
- **Description:** booking for every Riverside family, with more flexibility
- **Target users:** all Riverside parents
- **Target outcome:** most routine bookings at Riverside happen online
- **Metrics:** M1, M2
- **Impact:** front desk spends mornings on families in the clinic, not the phone

## Development Strategy

### R1 — development strategy
- **Walking skeleton:** pick a child → see three fixed slots → confirm → get a text, end to end with fake data
- **Front-load risks:** live availability from the scheduling feed [A6]
- **Dependencies:** scheduling feed test access before any real-availability work
- **Review points:** after the skeleton; after mid game with two partner families

#### Pick the child from saved profiles
- opening: one hard-coded child
- mid: add and choose saved children
- end: tidy layout
#### See next available slots
- opening: show three hard-coded slots
- mid: real availability from the feed [needs: feed access]
- end: loading and empty states
#### Fix a wrong booking
- mid: front desk can cancel and rebook
- end: clearer error messages

## Discussions We Still Need to Have

| ID | Discussion | Why it matters | Where | Raised in | Status |
|---|---|---|---|---|---|
| D1 | What's this worth to us? | sets the budget before anyone estimates | Canvas: Budget | frame-the-story | skipped — later |
| D2 | What happens when two parents book the same slot? | a hole in the booking story | Story Map: Pick a time | expand-the-map | still to have |
| D3 | Do parents need to cancel online in R1? | could change R1's scope | Release R1: Description | slice-release-strategy | still to have |
| D4 | What should R2 cost? | R2 can't be sized yet | Release R2: Budget | slice-release-strategy | skipped — later |
| D5 | What's different about how a grandparent books a visit? | Dana and the Grandparent Helper share Book a visit, but the story only covers Dana. If nothing's different, they may not be different users | Story Map: Book a visit | build-the-backbone | still to have |

## Decisions

| Date | Decision | Why | Who |
|---|---|---|---|
| 2026-11-17 | R1 is Riverside only | smallest group of real users we can reach quickly | product team |
| 2026-11-17 | Online triage advice waits until after R2 | parents' trust in it is untested [A7] | product team |

## Assumptions & Evidence

| ID | Claim | About | Fact or assumption | Evidence / source | Confidence | Cost if wrong | Status |
|---|---|---|---|---|---|---|---|
| F1 | Most bookings happen 7–9am | behavior | fact | call logs Q3 | — | — | — |
| F2 | Average hold time is 18 minutes | behavior | fact | phone system report | — | — | — |
| A2 | Parents who can't get through go to urgent care | behavior | assumption | front-desk anecdotes | medium | high | to test |
| A4 | Parents are often unsure whether to come in | desire | assumption | team hunch | low | medium | to test |
| A6 | The scheduling system's availability feed is real-time | technology | assumption | vendor sales deck | low | high | testing |
| A7 | Parents would trust online advice on whether to come in | desire | assumption | none | low | high | to test |

## Confidence Log

| Date | Step | Confidence (1–5) | Bet | Why | Who |
|---|---|---|---|---|---|
| 2026-11-16 | after framing | 4 | lunch | parents complain about holds constantly | product team |
| 2026-11-17 | after expanding | 3 (spread 2–4) | lunch | unsure the scheduling feed is real-time [A6] | product team |

## Risks & Tests

### Confidence check — 2026-11-18 — R1
- **Problem:** 4
- **Want to try:** 3 (spread 2–4)
- **Easy to learn:** 4
- **Can build:** 2 (the availability feed)
- **Keep using:** 3

### T1: Is the availability feed real-time? — tests A6
- **Test:** Feed timing spike
- **Risk:** Can build it
- **Confidence (1–5):** can build it 2
- **What we need to learn:** whether slots shown match the schedule within a minute
- **Fastest way to learn:** two-day technical experiment against the vendor's test environment
- **Decision rule:** if not real-time, R1 shows "request a time" instead of live slots
- **Result:** (pending)

## Measures

| ID | Metric | Kind | Direction | Target | One that matters | Proxy for | Capture | Where in map |
|---|---|---|---|---|---|---|---|---|
| M1 | Share of partner families' bookings made online | use | increase a lot | — | ✓ | | instrumented: booking_confirmed(channel) | Book a visit › Pick a time |
| M2 | No-show rate for online bookings | effectiveness | decrease | — | | | observed: schedule data | Prepare › Get reminded |
| M3 | Time from opening the app to confirmation | efficiency | decrease | under 2 minutes (a guess) | | | instrumented: app_open → booking_confirmed | Book a visit |
| M4 | Front desk says mornings are calmer | effectiveness | increase | — | | fewer booking calls | spot check: ask the desk each Friday | Check the booking |

## Narrative
It's 6:50 on a Tuesday and Dana's son Leo wakes up with a fever and a cough. She has to be at work by 8. Last time she spent twenty minutes on hold and gave up. This time she opens the clinic app, taps Leo's name, picks "fever" and sees a 9:15 slot at Riverside. Her partner can take him. She confirms, gets a text the night before the next visit, and the front desk sees the booking in the schedule they already use. Nobody waited on hold.

## Experience
- **Board:** web page
- **Evidence board:** (this preview)
- Design comic (R1, manga): [Clinic Booking — design comic](https://claude.ai/artifact/WRGD6kVUeUXMNY1gkt7UTo)
- UI screens (R1): `clinic-booking.screens.html`
- PDF summary: [Clinic-Booking-evidence-board-summary.pdf](Clinic-Booking-evidence-board-summary.pdf)
- Prototype: `prototype/r1/index.html`

## Delivery
- 2026-11-26 — R1 built with Claude, slice by slice (no Jira)

## Build History
### 2026-11-27 09:40 — Real slots and reminders
- See next available slots, from the live feed
- Get a text the day before
### 2026-11-26 12:10 — Walking skeleton
- Pick the child from saved profiles; pick from common reasons

## Claude's Suggestions
| ID | Suggestion | Where | Date | Status |
|---|---|---|---|---|
| S1 | Busy parents want a slot that fits around work | User: Busy Parent | 2026-11-17 | kept for now |
| S2 | No reason fits — leave a note for the nurse (recover) | Story Map: Choose the child and reason | 2026-11-17 | reviewed — kept |
| S3 | A triage assistant (AI agent) user type | Users | 2026-11-18 | decide later |

## Where We Stopped
- **When:** 2026-11-28 18:00
- **Step:** building R1 — slots and reminders built
- **Next:** finish R1 (confirmation, front-desk view), then review with partner families
- **Waiting:** D2, D3

## Activity Log
- 2026-11-16 09:00 · Get some context · start
- 2026-11-16 09:12 · Get some context · exchange
- 2026-11-16 09:20 · Frame your idea · start
- 2026-11-16 09:34 · Frame your idea · exchange
- 2026-11-16 09:50 · Frame your idea · satisficed
- 2026-11-16 09:51 · Dig deeper on users · start
- 2026-11-16 10:20 · Dig deeper on users · exchange
- 2026-11-16 10:35 · Dig deeper on users · satisficed
- 2026-11-16 10:36 · Dig deeper on users · end of session
- 2026-11-17 13:00 · Map the solution · start
- 2026-11-17 13:25 · Map the solution · exchange
- 2026-11-17 14:30 · Expand the map · start
- 2026-11-17 14:52 · Expand the map · done

## Change Log
- 2026-11-29 — Fully loaded demo for the evidence board review
- 2026-11-17 — Example updated for v0.2.0
