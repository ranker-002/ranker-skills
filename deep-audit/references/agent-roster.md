# Agent team: breakdown, briefs, output format

Contents: Principle · Default team · How to break down by target · Brief template · JSON output format · Adversarial verifier brief · Intake and relaunch · Without sub-agents

## Principle

The team serves two things: **covering wide** (many zones to sweep in parallel) and **reasoning deep** (a few hard causal chains). Assignment is not by file size but by **nature of reasoning**:

- **Enumerate / compare / count** (lists of tools, constants, env vars, timeouts, silent catches, tests) → fast model, closed task, strict format. This is the role of Haiku `high`.
- **Connect several places to explain a behavior** (routing → catalog → contract → execution) → Sonnet. `medium` when the chain fits in 2-3 files, `high` when it crosses the whole stack or when refutation is needed.
- **Arbitrate and verify** → never the author of the finding. The Sonnet `high` serves as adversarial verifier in phase 4.

## Default team (8 agents, one turn, in parallel)

| # | Agent | Model · effort | Zone (adapt to the target) | Main lenses |
|---|---|---|---|---|
| 1 | Sweeper-Inventory | haiku · high | exhaustive inventory of declared / implemented / exercised capabilities; diff of the three sets | L01, L02 |
| 2 | Sweeper-Limits | haiku · high | every cap, deadline, size, quota constant; where each is read; cross-layer comparison | L04, L05 |
| 3 | Sweeper-Errors | haiku · high | every `catch`/failure/fallback/stub/no-op; side-effecting functions without proof of effect | L10 |
| 4 | Sweeper-Config | haiku · high | env reads, flags, hardcoded endpoints, dev/prod differences, build/package, dependencies and versions, platform capabilities/permissions | L09, L13, L08 |
| 5 | Sweeper-Quality | haiku · high | existing vs executed tests, documented vs real commands, per-file coverage, observability (traces, metrics, logs) | L15, L14 |
| 6 | Analyst-Contracts | sonnet · medium | schemas, validation, field naming, aliases, routing/selection, output shapes and rendering | L02, L03, L11 |
| 7 | Analyst-State | sonnet · medium | state, context, cache, persistence, data, concurrency/resources, cost/scale | L06, L07, L12, L16 |
| 8 | Senior-Tracer | sonnet · high | end-to-end traces of the phase 1 critical scenarios; interactions between limits; human flow; then adversarial verification in phase 4 | L17 + all (cross-cutting) |

Adjust the zones to the target type (`target-types.md`). Adaptation examples: for a data pipeline, "Sweeper-Inventory" lists steps and sources; for a mobile app, "Sweeper-Config" adds OS permissions and SDK alignment; for a non-software process, sweepers become "fact gathering" (histories, delays) and analysts interpret.

**Deliberate overlap**: every lens must be covered by at least one agent, and high-risk lenses (L01, L04, L05, L10) by two different angles (a mechanical sweep + a trace). Two agents finding the same thing = increased confidence; a single one finding it = to verify.

If the user imposes another composition, use it. If the target is tiny, reduce the agents but keep all lenses.

## How to break down by target

1. After phase 1, write the list of **zones** (folders/modules/layers) and the list of **lenses**.
2. Verify no critical zone is orphaned and no lens is agent-less.
3. Give each Sweeper a **mechanical cross-cutting zone** (one or two lenses, over the whole target) rather than a folder: one sweeper per lens over the whole codebase finds more defects than one sweeper per folder, because cross-layer comparison is where bottlenecks are born.
4. Reserve critical paths (the phase 1 scenarios) to the Senior-Tracer and the concerned Analyst.

## Brief template (fill in and pass as-is)

```
You are <ROLE> in a read-only audit. You modify NOTHING in the target
(no writing, no commit, no migration, no sending, no paid call).
You may read, search, run read-only/local test commands with no side effects.

AUDIT CONTRACT
<object / question / scope / axis, 5-10 lines>

INVENTORY (capabilities to cover)
<C01… list with name and entry point, or the family>

YOUR ZONE
<precise folders / layers / mechanisms>

YOUR LENSES
<ids + text of the questions and probes copied from bottleneck-taxonomy.md for these lenses>

YOUR MISSION
<closed, numbered tasks. E.g.: "1. List every timeout constant. For each:
value, file:line, where it is read (or 'never read'). 2. Compare with the maximum duration
imposed by the platform. 3. Flag any incoherent ordering between layers.">

PROOF RULES
- Every finding cites file:line (or command output, query, trace) for EACH link.
- A finding without proof is a hypothesis: put it in "not_checked" or level E1.
- Actively look for the guard/fallback that would cancel your finding before declaring it.
- Conclude "ok" only by citing what you looked at (at least 1 sentence).
- Say what you did NOT manage to verify, unembellished.
- Levels: E4 reproduced/measured · E3 traced end to end · E2 single site · E1 inference.
- Modes: Blocks, Throttles, Diverts, Falsifies, Slows, Fragilizes, Blinds.
- Proposed severity P0..P3 (P0: blocks/falsifies a central capability; P1: significantly degrades; P2: particular conditions; P3: latent). Silent defect = one level up.
- For each finding: root cause, concrete fix (where, what value/change), validation criterion (test/measurement), effort S/M/L.

OUTPUT
Write your result to <path>/<agent>.json in the format below, in UTF-8 with original accents
(never transliterated ASCII: the report annexes are generated from this JSON),
and return as final answer only a 5-line summary + the file path.
No prose outside the JSON.
```

## JSON output format (consumed by `ledger.py merge`)

```json
{
  "agent": "sweeper-limits",
  "cells": [
    {"cap": "C03", "lens": "L04", "status": "finding", "finding": "f1", "note": "cap 15 vs 523 tools"},
    {"cap": "C04", "lens": "L04", "status": "ok", "note": "no cap constant on this path (read a.ts:10-80)"},
    {"cap": "*", "lens": "L05", "status": "ok", "note": "sweep of all timeouts (grep timeout|deadline, 14 occurrences): all consistent with the platform"}
  ],
  "findings": [
    {
      "ref": "f1",
      "title": "Only 15 tools are exposed to the model out of 523 declared",
      "mode": "Throttles",
      "severity": "P1",
      "evidence_level": "E3",
      "caps": ["C03"],
      "lenses": ["L04", "L01"],
      "evidence": ["src/catalog.ts:120 MAX_TOOLS = 15", "src/catalog.ts:131 slice(0, MAX_TOOLS)", "src/tools/index.ts: 523 entries"],
      "root_cause": "…",
      "impact": "…what the user sees…",
      "fix": "…where and what value / what change…",
      "validation": "…test or measurement proving the correction…",
      "effort": "S",
      "depends_on": []
    }
  ],
  "new_caps": ["Capability discovered outside the inventory"],
  "not_checked": [{"what": "production behavior", "why": "no access to logs"}]
}
```

Rules: a `status` among `finding | ok | na | not-checked`. `na` and `not-checked` require a reason note. A `finding` cell points to the finding's `ref`. A finding listing `caps` × `lenses` automatically attaches its cells. Wildcard cells (`"*"`) require a note describing the sweep (≥ 20 characters): they serve global mechanical sweeps, not avoiding work.

## Adversarial verifier brief (phase 4)

```
You are an adversarial VERIFIER. Here is a finding produced by another agent. Your goal is to REFUTE it.
Finding: <finding JSON>
1. Reread each cited file:line: does the code really say that, in the current version/branch?
2. Look for the guard, fallback, configuration or alternative path that cancels the problem.
3. Verify the path is alive (called in production, not test-only, flag active).
4. If possible, reproduce (command, test, query) and paste the output.
5. Verify the proposed fix is sufficient and breaks nothing obvious.
Verdict: CONFIRMED / REFUTED / PLAUSIBLE (say which execution is missing), with proof and, if CONFIRMED,
an adjusted proof level. Also state whether the severity seems right to you.
```

Send P0/P1 findings and all E1/E2 in batches of 3 to 6 to the same verifier (the Senior-Tracer) to limit cost; P0s one by one.

## Intake and relaunch

- Read each output: valid JSON? does every `cells` entry have concrete notes? cited proof? An agent answering "all ok" without citing what it looked at has failed: relaunch on a narrower zone with a more closed task.
- Merge: `ledger.py merge`. Then `ledger.py status` to see what remains empty, and targeted relaunch on empty cells (phase 5).
- Contradictions between agents (one `ok`, another `finding` on the same cell): `finding` wins at merge, and the finding goes through adversarial verification.
- An agent can hallucinate a `file:line`. The verifier rereads the cited lines; never reuse a citation without it having been reread at least once by another agent or by you for P0/P1.

## Without sub-agents

Run the 8 roles yourself in sequence, one JSON file per role, with the same discipline: closed tasks for "sweeper" roles, causal reasoning for "analysts", then phase 4 deliberately changing posture ("I want to refute this finding"). The load is bigger; the matrix and the `check` are what keep exhaustiveness.
