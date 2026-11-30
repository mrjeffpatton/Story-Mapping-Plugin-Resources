# The Opportunity/Epic Canvas

Call it the **opportunity/epic canvas**. Jeff historically called it the opportunity canvas; going forward he calls it the **epic canvas** — the thing we use to frame the big story.

It's a one-page tool for a discussion about a new product, feature, or enhancement. It also works as a *lightweight business case*. Source: jpattonassociates.com/opportunity-canvas and Jeff's workshop handouts. It adapts Marty Cagan's opportunity assessment and the business model / lean canvases.

## The layout — how Jeff draws it

Five columns; the top two-thirds and a bottom third. Three color zones: **red** for the problem side, **blue** for the solution, **green** for value.

```
┌──────────────┬──────────────┬──────────────┬──────────────┬──────────────┐
│ Users &      │ Problems     │ Solution     │ What Will    │ User         │
│ Customers    │              │ Idea         │ Users Do To  │ Metrics      │
│              ├──────────────┤              │ Get Value?   │              │
│              │ Solutions    │              ├──────────────┤              │
│              │ Today        │              │ Adoption     │              │
│              │              │              │ Strategy     │              │
├──────────────┴──────────────┼──────────────┼──────────────┴──────────────┤
│ Business Challenges         │ Budget       │ Business Impact             │
└─────────────────────────────┴──────────────┴─────────────────────────────┘
   red (problem)                 blue (solution)   green (value)
```

When showing the canvas, show **only box titles and the team's content** — not the guidance. The guidance below is what Claude uses to help people who don't know what to put in a box. When showing it in chat, a compact version of this grid (or a short list grouped by zone) is fine; the visual view draws it properly.

## The boxes — and the guidance Jeff gives for each

Order doesn't really matter. Jeff often starts with the solution (because that's usually what people bring), works back to the problem, then forward to value.

1. **Solution Idea** — list a specific product, feature, or enhancement idea. Describe it based on what you're imagining now.
2. **Problems** — what problems do prospective users and customers have today that this addresses? What needs, goals, or jobs-to-be-done?
3. **Users & Customers** — what types of users and customers have the challenges your solution addresses? It's likely not all users. Describe the characteristics of the people who have these problems. Separate types by *differences that make a difference*; separate users from paying customers if they differ.
4. **Solutions Today** — how do they address the problem now? Competing products and workarounds. If there's no workaround, maybe the problem isn't big enough. The solution competes with these alternatives.
5. **Business Challenges** — how do these users' problems hurt the business? Lower satisfaction, retention, lost business to competitors?
6. **What Will Users Do To Get Value?** — imagine it exists; tell a short story of how they'll use it and benefit. This is the hoped-for **outcome**.
7. **User Metrics** — given that story, what could you measure to show they actually did it? These become what you instrument.
8. **Adoption Strategy** — how will people discover, learn, and adopt it? New features often go unnoticed without help.
9. **Business Impact** — which business metrics (revenue, satisfaction, retention, cost) change if it succeeds? They usually change as a consequence of real use.
10. **Budget** — how much money or team time would you spend to solve this and get the outcome? Set it before estimating, from the value you expect. Can be split into a budget for discovery and validation and one for building and refining.

Boxes next to each other depend on each other. When discussing one box, look at the adjacent boxes; changing one often changes its neighbors.

## How to facilitate

- **A discussion, not a form.** The written canvas is a reminder of conversations.
- **Work fast.** First pass in roughly 15–30 minutes (up to 60). Breadth first. Don't rathole.
- **If you don't know, skip it or guess** — guesses are assumptions; label them. Skipped boxes become discussions.
- **Facts vs. assumptions.** The left side (problems, users, solutions today) can be verified with research. Everything from the solution onward is an assumption until tested.
- **Drive toward go / no-go.** You'll be surprised how little you need to decide. If unsure, look at thin facts, skipped boxes, and assumptions where being wrong would change the decision — those drive the next research.
- **Consider several problems and solutions.** Understand the problem before committing to a solution. Fill the solution side more than one way if there are competing ideas. (Jeff credits Teresa Torres's opportunity solution tree for this; mention it only as her idea if relevant.)
- **Adapt freely** — extra space for different user types, users vs. customers, etc.
- **After the canvas:** revisit it as discovery happens; replace risky assumptions with facts or tested assumptions; only design and build at scale once the riskiest assumptions are tested.

## Hypothesis statement

Summarize the canvas as a hypothesis — the real story you're telling your organization, customers, and team. Jeff's five-line form:

```
We believe
[this type of user] has [this problem]:
If we build [this feature or capability]
They will [do something specific to get a benefit]
Resulting in [this benefit to our business]
```

The parts map to the canvas: specific type of user and specific problem (red), solution idea (blue), outcome (green), impact (green). Ask whether they believe it, and whether they'd bet on it.

## In the story map file

```markdown
### Opportunity/Epic Canvas
- **Users & Customers:** …
- **Problems:** …
- **Solutions Today:** …
- **Solution Idea:** …
- **What Will Users Do To Get Value?:** …
- **Adoption Strategy:** …
- **User Metrics:** …
- **Business Challenges:** …
- **Budget:** …
- **Business Impact:** …

### Hypothesis
We believe
[…] has […]:
If we build […]
They will […]
Resulting in […]
```

Leave unknown boxes out of the list, and add a discussion for each (with **Where** = `Canvas: <box title>`) — skipped ones marked as skipped. Reference assumption IDs inline, e.g. `… [A2]`.
