<div align="center">

# council

*Improve through scored rounds — until the target score.*

</div>

---

A closed loop, driven by evidence:

```
measure → improve → commit → the council scores → repeat
```

Each round, an **independent LLM council**, in a fresh thread, scores the real result of a benchmark — never the intentions of the code. You advance until the target (10/10 by default), or until a proven ceiling.

## How it works

1. **Round 0** — a frozen scoring grid (3 to 6 criteria), a real benchmark through the actual entry points, a measured baseline. No measurable benchmark, no start.
2. **The loop** — the smallest complete change that fixes the #1 gap from the previous verdict, tests green, re-measure, one commit per round.
3. **Stopping** — target reached, or a plateau on an external wall (missing secret, quota, network): the loop stops and names the exact action that unblocks it.

## Triggering

> "run a council on web search, target 9/10"
>
> "improve the checkout until 8/10"

The skill then asks its three questions before any code: the target, the council model (the same for every round), and the feature in one sentence.

## Contents

- [`SKILL.md`](SKILL.md) — the full protocol: benchmark, loop, council brief, stopping rules, pitfalls learned in real conditions.

[← ranker-skills](../README.md) · [MIT](../LICENSE)
