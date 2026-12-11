<div align="center">

# deep-audit

*Find every bottleneck — and prove it.*

</div>

---

A bottleneck is not just slowness: it is any point in the *request → result* chain where the flow is blocked, throttled, diverted, falsified or slowed.

| | | | |
|---|---|---|---|
| **Blocks** | cannot execute | **Falsifies** | apparent success, nothing happened |
| **Throttles** | silently capped | **Slows** | over the time / token budget |
| **Diverts** | goes to the wrong capability | **Fragilizes** | breaks under load or variation |
| | | **Blinds** | you cannot see that it fails |

The last two modes are the most dangerous: nobody notices them.

## How it works

```
Contract → Mapping → Matrix → Dispatch → Adversarial verification → Report + plan
```

- **Capability × lens matrix** — every capability crossed with 17 systematic lenses; coverage is proven, cell by cell, in a registry kept by script (`scripts/ledger.py`, stdlib only).
- **Team of sub-agents** — sweepers, analysts and a senior tracer, each on their zone, no finding without `file:line` proof.
- **Adversarial verification** — every P0/P1 finding is actively refuted by a different agent before it enters the report.
- **Ordered plan** — fix, validation criterion and effort for 100% of confirmed findings, delivered in batches by dependency.

## Triggering

> "audit the chat's capabilities, leave nothing to chance"
>
> "why is it slow? find the bottlenecks"
>
> "audit before release"

## Contents

- [`SKILL.md`](SKILL.md) — the full method, phases 0 to 7.
- [`references/`](references/) — the 17-lens taxonomy, team breakdown, brief templates, report template.
- [`scripts/ledger.py`](scripts/ledger.py) — the registry: coverage matrix, findings, verifications, completeness gate.

[← ranker-skills](../README.md) · [MIT](../LICENSE)
