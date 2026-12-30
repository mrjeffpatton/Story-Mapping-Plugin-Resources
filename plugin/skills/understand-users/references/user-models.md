# Simple User Models — Jeff Patton's approach

Source: Jeff's workshop handouts and *User Story Mapping* chapters 1 and 14.

## Types → profiles → personas

1. **Types.** Segment the audience into types. For business software, types often follow job roles; for consumer software, the primary activities and goals people engage in.
2. **Profiles.** Add what you understand today about each type.
3. **Personas.** Create an example user (or customer; for a company, see *example organization* below) by choosing representative data from the profile. A profile is a pool of people; the persona is one good example from that pool. When asking the questions that build it, say that's why you're asking: to make this person more real and to pick the best example from the pool.

**Each step replaces the one before it.** A profile is a type with more detail, and a persona is a profile with more detail: the same user, at higher fidelity. So a profile *replaces* its type card, and a persona *replaces* its profile. You can also step back down, from a persona to a profile. Each kind of user has one card on the board: never a profile and a persona of the same type side by side.

Consider the design implications of everything in a profile or persona. **If a detail doesn't affect the design, leave it out.**

## Differences that make a difference

Just because people use the same functionality doesn't make them the same type. Someone planning a vacation in Trello has different needs from a team member managing work in the same tool.

Identify types by differences in how they'd use the solution:
- goals, motivations
- responsibilities or job role
- place and time they use the solution
- collaborators
- organization size and type they work for (if this is the difference that matters, see *Organization types, profiles and examples*)

What differences in users' goals and behavior would change how they choose to buy and use the product? A user with different needs is likely a different type of user.

## Profile checklist

On the card, General information → **About**, Behavior → **Behavior**, Motivations → **Motivations**.

**General information**
- Age, gender, education, economic background — *only if relevant to design*
- Subject matter expertise
- Technology skills

**Behavior**
- Activities or work users do routinely where the solution is relevant
- Frequency: how often might they use it?
- Collaborators: do they work with others? Share information?
- Locations: where are they when they'd use it?
- Other tools they use alongside it, or like using
- Alternatives and workarounds — what they use instead of, or as well as, the solution

**Motivations**
- Pains: what are they trying to avoid?
- Obstacles: what gets in the way of their work?
- Rewards & joys: what delights or pleasantly surprises them?

**Relevancy test:** *Would knowing this change the way we design or build this solution?* If "not likely," discard it.

## Organization types, profiles and examples

*Jeff, 2026-12-29. Organizational profiles are also in User Story Mapping (ch. 14), where Jeff credits Lane Halley for showing him how to write one as an example, the way you'd write a persona.*

Sometimes what makes people different is the kind of organization they work for. People at a security-first organization may have the same job and goals as everyone else, but someone inside is wringing their hands about what Claude might share with the outside world. That changes what they need, so it changes the product.

- **Organization type:** a simple name, maybe a one-sentence description, and an outline of a building that reflects its size.
- **Organization profile:** the type, plus a lot more of what we know, in one **About** box. It takes the type's place, and its building is more finished, with a shaded side. The more sophisticated picture lets people know they've made the transition. No Behavior or Motivations box for now: Jeff hasn't settled what would belong there.
- **Example organization:** one made-up but believable organization, picked from the profile the way a proto-persona is picked from a pool of people. It has a name, and specifics instead of ranges: "Riverside Clinics, six clinics, one IT person who also fixes the printers." It takes the profile's place, and its picture is in color, with its name on the sign. Never call it a persona: a company isn't a person.
- **Key characteristics** might be size or industry. Whether they matter is a judgment, made with the relevance test: *Does knowing this information change what they need, and what your product should do in response?* If so, it's relevant.
- **Where they come from:** usually a constraint someone mentions.
- **Look inside:** the person who does the worrying may be a user type too.

**Example, from this plugin:** a few people asked for a version with no outside links. The difference wasn't the people, or how big their companies were. It was that security comes first where they work. The response was a separate, secure version of the plugin, and notes for whoever has to approve it.

## Personas, persona hypotheses, proto-personas

- Personas built from assumptions and anecdotal experience are hypotheses. A **proto-persona** or **persona hypothesis** is one built on what we believe today, not necessarily research.
- In practice, a persona is never pure fact or pure hypothesis — teams start with a mix.
- Sketch personas collaboratively with people who have experience with users.
- When it's done, have an honest talk about how much of it is a guess. A beautiful persona poster nobody helped make is mostly decoration.
- After creating a persona, identify which information is hypothesis, which hypotheses are riskiest, and what research would validate them. **Don't make important, expensive decisions based on guesses.**
- Use personas as **design targets**: delight this person and similar users will be happy too. A shared target prevents arguments caused by team members imagining different users.
- Personify when the user group is large and diverse, or churns. With a few users you know by name and talk to often, stop at the profile.
- **Speak in examples:** not "tech savvy" but "uses an iPhone he's jailbroken to run apps the App Store won't allow."

## Systems and agents as users

A map can tell a system's story too. Treat a system or AI agent like a person (and give it a droid card): a type, what it's responsible for, what triggers it, what it needs, and what it hands off. Challenge claims about what it can actually do.

## User cards

Jeff draws user models as hand-drawn cards. The visual view does the same:

| Card | Heading | Contents | Picture |
|---|---|---|---|
| **type** | the type | a short description | none for people; a droid for systems/agents |
| **profile** | the type | 2×2 grid: Picture (upper left) · About (upper right) · Behavior (lower left) · Motivations (lower right) | house-style picture (or their picture) |
| **organization type** | the type | maybe one sentence | an outlined building that reflects its size |
| **organization profile** | the type | Picture · About (nothing else for now) | the same building with a shaded side |
| **example organization** | Name — Type | Picture · About | one place in color: its name on a sign, a tree, people outside |
| **persona** | Name — Type | same grid | house-style picture with a little more detail (or their picture) |

Every card has a small label above it saying what kind it is — **User type**, **User profile**, **Proto-persona**, **Organization type**, **Organization profile** or **Example organization** — so people can see at a glance what they have. A suggestion that hasn't been kept yet has a dashed outline. There's no tag, and never the word "draft". Types stay small: a title and a short description. The bigger profile canvas appears only once a type gets a profile or proto-persona, and then it takes the type card's place.

## The droid cast (for systems and AI agents)

Original robots made for this plugin. Pick the one whose personality fits the system's job — and have fun introducing it.

| Droid | Look | Personality — good for |
|---|---|---|
| `sentinel` | tall, a single glowing visor slit, antenna | deadpan, by-the-book — security, authentication, scheduling, compliance, monitoring |
| `scrapper` | patchwork panels, mismatched eyes, a little flag on a bent antenna | scrappy, opinionated, rebuilt from leftovers — integrations, legacy systems, data pipelines |
| `worrier` | a small cube with a screen face and a sweat drop | anxious, eager to please — notifications, reminders, queues, error handling |
| `tinker` | one springy leg, a magnifier eye on a stalk, a claw arm | curious and inventive — AI agents, recommendations, search, analysis |

Never draw droids or characters from films or other franchises.

## In the story map file

*Busy Parent became Dana, so Busy Parent has no separate profile card: one card per kind of user.*

```markdown
## Users

### Front Desk Staff
- **Card:** type
- **Kind:** person
- **Description:** confirms and adjusts bookings; handles exceptions

### Grandparent Helper
- **Card:** profile
- **Kind:** person
- **Why different:** books on a parent's behalf, for a grandchild, while the parent is at work
- **About:** retired; uses a phone mostly for calls and photos
- **Behavior:** books a few visits a year, mid-morning [A8]
- **Motivations:** pains — not knowing the child's details; joys — helping out

### Dana — Busy Parent
- **Card:** persona
- **Kind:** person
- **Picture:** pictures/dana.jpg
- **Why different:** books for several children, on a phone, under time pressure
- **About:** 38, two kids, works shifts — proto-persona (hypothesis: shift work [A5])
- **Behavior:** …
- **Motivations:** …

### Clinic Scheduling System
- **Card:** type
- **Kind:** system
- **Droid:** sentinel
- **Description:** holds availability; sends reminders

### Security-first organization
- **Card:** profile
- **Kind:** organization
- **Figure:** building: mixed
- **Why different:** nothing may leave the building without someone's say-so
- **About:** any size; someone inside worries what an AI might share outside [A9]
```
