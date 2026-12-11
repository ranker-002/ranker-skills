---
name: deep-audit
description: Exhaustive, proof-based audit of any system (app, AI agent/chat, API, desktop, mobile, pipeline, CLI, infra, process) to find every bottleneck and defect that prevents a capability or a user request from executing correctly, then deliver a complete resolution plan. Use whenever the user asks for an audit, a full review, a diagnosis, "find the bottlenecks / choke points / failure points", "why doesn't it work / is it slow / is it fragile", "audit the capabilities / chat / tools / X flow", "what prevents X from working", "leave nothing to chance", "audit before release", or any reliable-state-of-play request, even vaguely worded and without the word "audit". Works for any project, drives a team of sub-agents (by default 5 Haiku high + 2 Sonnet medium + 1 Sonnet high), adversarially verifies each finding, and proves coverage with a capability × lens matrix.
---

# Deep Audit

An audit succeeds when the user can say: "the question I asked got a complete answer, every claim is proven, and I know exactly what to fix, in what order, and how to verify". This skill is not a frozen checklist: it provides a method, a defect vocabulary and coverage machinery, which you **adapt to the user's precise request**.

## What a bottleneck is here

Not just slowness. A bottleneck is **any point in the "request → result" chain where the flow is blocked, throttled, diverted, falsified or slowed**. Seven modes, to name in every finding:

| Mode | Meaning | Generic example |
|---|---|---|
| **Blocks** | the capability cannot execute | tool declared but never exposed, permission refused by default |
| **Throttles** | it executes, but capped | cap at 15 items out of 500, silent truncation |
| **Diverts** | the request goes to the wrong capability | router picks the wrong category, divergent aliases |
| **Falsifies** | apparent success, nothing happened | function returns a plausible result without acting (no-op), swallowed error |
| **Slows** | time/token/money cost over budget | misordered timeout, cold start, N sequential calls |
| **Fragilizes** | works in demo, breaks under load/variation | saturated pool, dependency without fallback, shared state |
| **Blinds** | you cannot see that it fails | metric measuring something else, missing logs, test that never runs |

Defects that **falsify** and **blind** are the most dangerous: nobody notices them. Raise them by one severity level.

## Ground rules

- **Read-only on the target.** An audit modifies nothing (unless the user explicitly requests correction: phase 7). No destructive command, no migration, no message sending, no paid call not requested. Never copy a secret into the report.
- **No finding without proof.** Every finding cites `file:line`, a command output, a database query, a trace or a measurement. "It seems to me that" is not a finding, it is a hypothesis to verify or to classify `PLAUSIBLE`.
- **Measure before reading when possible.** If logs, traces, a database, telemetry or runnable tests are accessible, they tell the truth; the code tells the intention. Run the existing tests/typecheck/lint: a red quality gate or suites that fail to start are already findings.
- **Exhaustiveness by mechanism, not by sample.** A defect in a shared mechanism touches all its instances. Audit the mechanism, then enumerate the instances by scripted sweep (grep/AST/list), not by eyeballing a sample. If you must sample, write it in the matrix.
- **Respect the project's conventions**: read `CLAUDE.md` / `AGENTS.md` / README to know where to put the report, which language, which prohibitions, which memory to update.
- **Answer in the user's language**; the report follows the same language.

## Workflow

```
0 Contract → 1 Mapping → 2 Matrix → 3 Dispatch → 4 Adversarial verification → 5 Coverage closure → 6 Report + plan → 7 Correction (if requested)
```

From phase 0, create a working folder (`<scratchpad>/audit-<slug>/` or, failing that, `.audit/<slug>/`) containing a `ledger.json`. The `scripts/ledger.py` script (stdlib only) keeps the registry: coverage matrix, findings, verifications, completeness gate. See "Registry" below.

### Phase 0: Audit contract

Turn the request into a written contract (5-10 lines, in the ledger and at the head of the report). Deduce everything you can from the request and the context; ask **only one** question, and only if a wrong answer would audit the wrong thing.

- **Object**: which system, which version/branch, which environment (dev, prod, both; the gap between the two is itself bottleneck terrain).
- **Question**: what the user wants to know or guarantee, in their words. "Everything it is capable of doing" = capability audit; "why is it slow" = latency audit; "before release" = gates and regressions audit.
- **Scope**: in / out. By default, the whole chain end to end, including the boundary (hosting platform, external providers, OS).
- **Axis**: by default "everything that can prevent a capability or a request from executing correctly". A narrower axis (security, cost, latency) weights the lenses but never removes the others: an off-axis bottleneck that blocks the capability remains a finding.
- **Depth**: exhaustive by default. A user who says "leave nothing to chance" has already said it: this mandates the full coverage matrix (phase 5).
- **Available means of proof**: code alone, local execution, database, prod logs/traces, tests. Note what is missing: it will go into "Not verified".
- **Deliverable**: report + ordered resolution plan + registry. Plus correction if requested.

Adapt the form to the request. E.g.: "why doesn't X work" → trace a single path differentially (works vs doesn't work) before any sweep. "Audit the chat's capabilities" → the capability inventory is the heart. "It's slow" → latency budget decomposition, measurements first. Read `references/target-types.md` for the type of target encountered.

### Phase 1: Mapping (the audit's denominator)

Establish the list of **what the system claims to do**, from three sources, and compare them:

1. **Declared**: docs, README, system prompts, tool/route/command catalogs, UI menus, API specs, flags, marketing.
2. **Implemented**: entry points, handlers, registries, effective exports.
3. **Exercised**: tests, logs, traces, database rows, real usage.

The gap between these three sets is a class of findings of its own: declared but unreachable, implemented but undeclared (invisible to the user and the router), never exercised (unproven). Number each capability `C01…` (name, entry point, family). If the inventory exceeds ~60 items, the matrix works by **family** (`F-…`), but each family keeps its counted headcount and its instances enumerated by sweep in the ledger.

Then define 5 to 12 **end-to-end scenarios**: the most frequent, the most critical, and adverse cases (ambiguous request, very long, simultaneous, offline, degraded dependency, first launch/cold start, permission refused, partial failure, wrong language, huge input). They serve to trace the complete chain: interaction bottlenecks only appear there.

### Phase 2: Capability × lens matrix

Each capability crosses a **lifecycle chain**; a bottleneck is a broken link:

`Intent → Routing/selection → Exposure (reachability) → Authorization/guardrails → Input contract → Execution (dependencies, resources, time) → Output contract → Presentation/return → Persistence/state → Recovery/observability`

The **lenses** (L01…L17 in `references/bottleneck-taxonomy.md`) are the systematic questions asked at each link: reachability, routing, contracts, caps/truncations, time/timeouts, concurrency/resources, state/context, guardrails, dependencies, errors/false successes, presentation, data, config/env, observability, quality gates, cost/scale, human flow. **Read that file in full before dispatching**: for each lens, it contains the questions, the probes (language-agnostic search patterns) and typical symptoms.

The taxonomy is a menu, not a mandate. Add custom lenses when the request requires it (accessibility, compliance, i18n, energy…): `ledger.py init` accepts custom lenses. Mark a lens `na` only with a written reason.

Explicitly look for **interactions**: two limits each correct but incompatible (upstream timeout shorter than downstream, tool cap < number of exposed tools, retries × concurrency saturating a pool, context compression breaking call/result pairing).

### Phase 3: Sub-agent dispatch

The default team (the skill owner's permanent preference; an opposing user order wins): **8 agents launched in parallel in a single turn**.

| Role | Model / effort | Nature of the work |
|---|---|---|
| 5 × Sweeper | Haiku, `effort: high` | wide, mechanical, enumerable zones: inventory, caps/timeouts/limits, config/env, errors and false successes, tests/gates |
| 2 × Analyst | Sonnet, `effort: medium` | medium-complexity zones: routing/contracts/schemas, state/concurrency/dependencies |
| 1 × Senior tracer | Sonnet, `effort: high` | the hardest part: end-to-end traces of critical scenarios, interactions between limits, then adversarial verification in phase 4 |

Assignment follows **reasoning complexity**, not file size: Haiku excels at enumerating and comparing lists with a strict output format; it is weak at deducing a failure distributed over 5 files. Give Haiku closed tasks ("list every occurrence of X with its value and where it is read"), and Sonnet the causal reasoning. The breakdown detail, brief templates and JSON output format are in `references/agent-roster.md`: **read it before launching**.

Dispatch rules:
- Pass `model` (`haiku` / `sonnet`) and `effort` (`high` / `medium`) to the sub-agent tool; they are explicitly requested here by the user's standing preference. This tool changes name and options across harnesses (`Agent` in Claude Code, `subagent` with an agent name in OpenCode, `spawn_agent` in Codex): search for it if needed, translate `model`/`effort` into what the harness accepts, and if no effort option exists, compensate with task size (narrower = more reliable). Launch in the background, all in the same turn, then wait for notifications (no polling).
- Each brief is self-contained: the agent does not see your conversation. Give it the contract, its zone, its lenses, the proof rules, the output format, the prohibition on writing to the target.
- Agent reports are not visible to the user: you synthesize them. Merge them into the ledger (`ledger.py merge`).
- An agent returning a thin result, without an honest `not-checked` cell or proof, is relaunched narrower (reduced zone, more closed task), not accepted.
- Without sub-agent access, or if the user imposes another team, run the same passes yourself, sequentially, with the same ledger discipline. Tiny target: reduce the number of agents, never the number of lenses.

### Phase 4: Adversarial verification

Audits produce false positives (guard already present upstream, dead code, test-only path, flag disabled in prod, version already fixed). A false finding costs the user's trust.

1. **Deduplicate and group by root cause**: 40 symptoms are often 5 causes. One finding = one cause, N symptoms.
2. **Refutation**: for each P0/P1 finding and any finding of proof level ≤ E2, a *different* agent than the one who found it (the senior tracer, or you) attempts to refute it: rereads the cited code, looks for the guard or fallback that cancels it, checks the path is alive (called in prod, current branch), reproduces if possible. Verdict: `CONFIRMED` / `REFUTED` / `PLAUSIBLE` (requires an execution you cannot perform; say which).
3. Refuted findings stay listed (one line each): they prevent re-deriving them at the next audit.

Proof levels: **E4** reproduced/measured (execution, database, trace) · **E3** traced statically end to end with `file:line` at every link · **E2** reading of a single site · **E1** pattern inference. A P0 requires E3 or E4 and `CONFIRMED`.

### Phase 5: Coverage closure

This is what makes "nothing left to chance" verifiable. Run `python <skill>/scripts/ledger.py check ledger.json`. It fails as long as:
- a capability × lens cell is empty (`unchecked`);
- a `na` or `not-checked` cell has no written reason;
- a finding has no proof, root cause, fix or validation criterion;
- a P0/P1 is not `CONFIRMED`/`PLAUSIBLE` with a named verifier;
- a cell references a nonexistent finding.

Then do a **hole review**: which capabilities appear in no finding and no argued `ok` cell? Which module was opened by no agent? Which taxonomy class was never applied? Were interactions looked for? Each hole found goes back to phase 3 on a narrow zone. Loop until `check` is green. Whatever remains genuinely unverifiable (no prod, no key) is declared in "Not verified", with what would be needed to verify it: never hide a hole.

### Phase 6: Report and resolution plan

Use `references/report-template.md` (imposed structure). The plan must cover **100% of confirmed findings**: each gets a concrete fix (the smallest sufficient change, where), a validation criterion (test, measurement, command) and an effort (S/M/L). Fixes are ordered in **batches** by dependency (what unblocks the rest first, then quick wins, then hardening). Also provide a re-test order: the matrix cells to replay after each batch.

Severity (write the applied rule in the report):
- **P0**: blocks or falsifies a central capability for most use cases; or data loss; or exploitable flaw.
- **P1**: blocks or significantly degrades a significant capability under common conditions.
- **P2**: particular conditions, existing workaround, or moderate degradation.
- **P3**: latent, hygiene, hardening.
Raise by one level any silent defect (mode Falsifies/Blinds).

Write the report in the project's conventional location (docs/notes/memory folder indicated by `CLAUDE.md`/`AGENTS.md`) or, failing that, `audit-<slug>-<YYYY-MM-DD>.md` at the working root, with `ledger.json` alongside. In chat: verdict in 3-6 lines, top bottlenecks, report link, what the user must decide or do. Publish as an artifact only if the user wants to share it.

### Phase 7: Correction (only if requested)

"Audit and fix" or "apply the plan" activates this phase. Work batch by batch, dedicated branch per the project's git rules, one failing-before/passing-after test per finding, then replay the concerned matrix cells and update the ledger (`ledger.py resolve F012 --note …`). Declare a finding resolved only with the proof of its validation criterion. Sensitive or irreversible actions (prod migration, deletion, payment, sending) remain subject to the user's agreement.

## Registry (`scripts/ledger.py`)

```bash
L=<skill path>/scripts/ledger.py
python $L init ledger.json --contract "Object…; Question…" \
   --caps "C01:Create a task:tasks,C02:Web search:search" \
   [--lenses default | L01,L04,… ] [--extra-lens "X1:Accessibility"]
python $L merge ledger.json agent1.json agent2.json     # merge agent outputs
python $L set-cell ledger.json C01 L05 ok --note "30s timeout read at api.ts:41, consistent with the platform"
python $L verify ledger.json F003 CONFIRMED --by "senior-tracer" --note "reproduced, see logs"
python $L status ledger.json        # coverage progress
python $L check ledger.json         # completeness gate (non-zero exit if a hole remains)
python $L report ledger.json        # matrix + findings sorted as Markdown
```

Agent outputs follow the JSON format in `references/agent-roster.md`; `merge` renumbers findings to avoid collisions and rewrites cell references. A wildcard cell (`"cap": "*"`) is allowed for a global sweep, provided a note says what was swept and how.

## Reference files

- `references/bottleneck-taxonomy.md`: the 17 lenses, probes and symptoms. **To read in full before phase 2.**
- `references/target-types.md`: where to find capabilities and which bottlenecks to expect by target type (AI agent/chat, API, front, desktop, mobile, CLI/SDK, pipeline, infra/CI, database, non-code process).
- `references/agent-roster.md`: team breakdown, brief templates, output format. **To read before phase 3.**
- `references/report-template.md`: imposed structure, finding sheet.

## Common audit pitfalls

- Stopping at ten findings because the list "looks complete": the matrix, not fatigue, decides the end.
- Auditing what the code claims to do instead of what happens: always look for a real execution trace.
- Believing a green test: verify it actually runs (silently ignored suites, mocks masking the real path, coverage smoothed by small files).
- Proposing a generic fix ("add retries"): give the place, the value, the test.
- A report that ignores the request: reread the phase 0 contract before delivering; every point of the question must have its explicit answer.
