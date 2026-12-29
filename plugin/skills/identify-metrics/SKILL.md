---
name: identify-metrics
description: "Helps someone decide what to measure: metrics that show whether people change their behavior and get value. Metric, then direction, then a target only if wanted; the one metric that matters; proxy metrics; instrumented, observed or spot-checked capture. Any time, sharper as the design takes shape. Use when someone says \"metrics\", \"what should we measure\", \"how will we know it worked\", \"success measures\", \"analytics\", or \"instrument the release\"."
---

# Identify Metrics

Decide what to measure so the team can tell whether people use what was built and whether their behavior changes the way we hoped. Output is easy to measure (did we ship?). Outcomes are what matter: do people use it, keep using it, and get value?

**Identifying** metrics (deciding what to measure) comes first and can happen any time. **Instrumenting** them (building measurement into the product) is part of building. You can't instrument what you haven't identified.

## Before you start

Do the **standard start** in `../../shared/core-principles.md` (§0; paths are relative to this skill's base directory).

**Requires: the problem side of the Big Story.** Metrics can be considered from the moment there's a framing, **even before there's a solution.** Problem-side metrics are outcomes with a direction that don't depend on any feature: "getting an appointment with my doctor booked faster ↑" is true whether the answer turns out to be booking online or a call-back. Start there when they started with a problem; add feature metrics ("share of bookings made online") once there's a chosen solution, and keep the problem-side ones as the outcome they serve. Say once, plainly: until the product is designed, and you know what it looks like and exactly what people can do in it, it's hard to know precisely what to measure or where to instrument. As the vision of the product gains fidelity (map, details, envisioned screens, a release), you'll both get better ideas. Come back to this skill as it does.

*If the shared files can't be read:* help them do it, don't do it for them; ask one question at a time, with buttons for simple answers; ask → show → confirm → record; nothing they haven't kept goes in the file, and never write "draft" on anything; challenge claims about people, desires, behavior, and technology; and open a first session with "Hi! I'll help you story map your idea the way Jeff Patton would: get the big picture, find the holes in your thinking, and plan small releases that actually work. Where would you like to start?" and four buttons: Learn a bit about stories and story mapping · Take a tour of what this plugin does · Dive in with my own idea · Start in the middle with a skill

## Open

In one or two sentences, say that you'll decide together what to measure, so they'll know whether people really change what they do and benefit. Work at the level they're at:
- the frame: what would show the outcome and impact?
- the map: which activities and steps matter?
- a release: default R1 if releases exist.

**Open the measures board** on the evidence board (`--only measures`, or the Metrics area on their Miro board). It has one column per activity, with any measures already agreed under it.
- Suggest metrics from the frame's User Metrics and the release's target outcome. You should suggest; that's part of the job. **Put them on the board in the same turn you suggest them** (the measures board and, if it's empty, the canvas's User Metrics box), with a dashed outline, so the board opens at them with the new ones glowing (core principles §2b). Then offer them the usual way (core principles §1). Never wait to be asked to update the board.
- Empty columns show where nothing is measured yet, which is often the point worth discussing.

## 1. Start from the behavior change

**First, the plainest question.** *"When this ships, how will you answer: did anybody use it, and how do they like it?"* Jeff walks into teams proud of what they shipped, asks that, and gets a blank stare. **Every release needs at least one use metric for the thing it shipped.** It's the one teams skip because they're busy measuring market share and revenue.

Read back the epic canvas's User Metrics and Business Impact. If working on a release, also read its target users, target outcome, metrics and impact. Ask: "If this succeeds, what will these people be doing that they weren't doing before?" Every metric should trace back to that story.

Challenge vanity metrics, such as page views or sign-ups alone, that wouldn't tell them whether the behavior changed. Challenge **company wants posing as outcome metrics** too: market share, revenue, NPS, more time in the app. Those are impact (step 6). Ask what the people using it get out of it.

**A handy walk:** Jeff's *see it, try it, use it, keep using it, say good things* (acquisition, activation, retention, referral). Offer it alongside the kinds of metric below.

## 2. Metric → direction → target (rising fidelity)

Build each metric up in steps. Each step adds fidelity, and each is optional beyond the first.

1. **The metric**: what we want to measure. For example: "share of partner families' bookings made online."
2. **Direction**: increase, decrease or stay the same, optionally with a modifier like "increase a lot" or "hold steady." For example: "share of bookings made online — increase a lot."
3. **Target** (only if they want one). For example: "60% of partner families' bookings made online by week 6."

Direction alone is fine. Some people are persnickety about targets. Don't push for one, and never treat a missing target as a gap.

**Releases to learn:** you release to learn because you don't know. A target there is a guess. If they want to guess, that's okay; record it as a guess. Say kindly that nobody should be shocked if the result is way off, or if it turns out they weren't sure what to measure. Learning that is a result too.

## 3. Choose by walking the slice

Go left to right through the map, or through the release's slice. For the whole, and for the activities and steps that matter most, consider these kinds of metric:

| Kind | What it tells you |
|---|---|
| **Use** | Do people use the product, the feature, or this step at all? |
| **Efficiency** | How long does it take? |
| **Effectiveness** | Mistakes made; the quality of the result |
| **Time to learn** | How long it takes the first time |
| **Frequency** | How often people use it |
| **Retention** | How many keep using it routinely, and for how long |
| **Abandonment** | Where people give up during use, or stop using it over time |

**Use is required, per release.** Whatever else you choose, each release gets at least one **use** metric for what it ships. Everything else is optional.

Abandonment along the story (people who start the first step but never reach the last) is often the most revealing.

**Proxy metrics.** Sometimes you can't measure what you really want. Find something else that would only happen if people did what you hoped. The classic example is Van Halen's contract rider: it banned brown M&Ms backstage. A bowl with brown ones told the band the venue hadn't read the contract closely, so they knew to double-check the safety-critical details too. Ask: "If we can't see that directly, what would we see that only happens when they do?" Name proxies as proxies, with what they stand in for.

## 4. Focus: there are always too many things to measure

Help them prioritize. Find the **one metric that matters** for this release: the one most relevant to detecting the outcome or behavior change it's focused on. The idea comes from *Lean Analytics* by Alistair Croll and Benjamin Yoskovitz.

You don't need only one metric, but 20 won't help anyone focus. Aim for the one that matters plus a few supporting metrics. Mark the one that matters on the measures board, and keep the rest as nice-to-know or for later.

## 5. How each metric will be captured

Not everything can, or should, be built into the product. Think of the doctor's SOAP note (`explanations.md`, *Measures*): **objective** data (instrumented) and **subjective** data (observed, spot-checked, how it felt) are combined in an assessment. Relying on either alone is malpractice. **The one metric that matters gets at least one subjective companion:** a spot check or observation beside it.

For each metric, agree on how it will be captured:

- **Instrumented**: an event or data point built into the product, in plain language. For example: "event: booking_confirmed with channel and time from start." Instrumenting is part of building, so remind them it needs stories or acceptance criteria when they build.
- **Observed**: some behavior can only be seen. Watch people use it, in person or by screen share.
- **Spot-checked**: after release, talk to people. Ask, observe, and check in on a handful. You get less data than from instrumentation, but it's far better than nothing, and it lets you see and measure things outside the product: what people do before and after, and what they use instead.

Also agree, for each metric:
- what exactly is counted or timed, and for whom (the release's target users, if there is one)
- where in the map it's captured (activity or step)
- any baseline needed from today (**map-todays-journey** may help)

Challenge technology and data assumptions: "Can we actually capture that? Is the data there? Are there privacy or consent issues?" Record what's uncertain as assumptions. Some metrics simply can't be measured or instrumented easily. Say so, and offer observation, a spot check or a proxy instead.

## 6. Connect to impact

Ask how these outcome metrics should move the business impact measures from the frame: revenue, retention, satisfaction or cost. Impact usually lags, and it takes many people using the product.

## Show and confirm

Confirm by looking at the measures board, not a table: "Here's what we'd measure, and how. Is this the one that matters most? What's missing?"
- Look at the empty columns together. Is it fine not to know what happens there?
- Redraw each metric with a plain outline as it's kept.
- The release's metrics also show beside its lane on the map.

## Record

- **## Measures** table, with these columns:
    - ID (M1…)
    - Metric
    - Kind
    - Direction (increase / decrease / hold, with any modifier)
    - Target (optional; "guess" if it's a release to learn)
    - One that matters (✓)
    - Proxy for (if any)
    - Capture (instrumented / observed / spot check, and how)
    - Where in the map
- `[M#]` tags on the relevant cards in **## Story Map** (they show on the card's back with the metric's name and direction).
- If working on a release, update its Metrics line in **## Releases**.
- Assumptions, discussions and the Change Log.

## End

**Track it** (core principles §11g). *Reached* means they've chosen the one metric that matters and how to capture it. Wins to watch for: `measured` when a real number comes in; `found-hole` when nobody could say what success looks like.

Update **## Progress** (core principles §11c): "Identify metrics" is *done* once the release being built has its one metric that matters, a direction, and a way to capture it; *open* while it has only candidates.

Offer one of these:
- **envision-the-experience**: seeing the screens sharpens what to measure.
- **test-risky-assumptions**: if the metrics revealed shaky beliefs.
- **plan-development-strategy** or **send-to-delivery**: instrumentation becomes stories or acceptance criteria.
- **release-and-learn**: once a release is out, plan spot checks and compare results.
