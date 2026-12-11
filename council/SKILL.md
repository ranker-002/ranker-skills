---
name: council
description: "Council loop: improve a feature through rounds scored /10 by an independent LLM council until the target score (10/10 by default). Use whenever the user asks for a council, a scored loop, 'improve until X/10', 'run the council', or wants to iterate with external evaluation at each improvement — even without the word council, if the request is to improve iteratively up to a measured score."
compatibility: "Requires a way to delegate to a configurable model in a separate thread each round (sub-agent/delegate_task with chosen model+variant), git, and the ability to run a real benchmark of the feature."
---

# Council — improve through scored rounds until the target

A closed loop: **measure → improve → commit → the council scores → repeat**, until the target score or until a proven ceiling. The council is a separate LLM, in a fresh thread each round, that judges real results (a benchmark), never the intentions of the code.

## 0. Invocation — the three questions before any code

1. **The target**: the score requested by the user; by default, **10/10**.
2. **The council model**: if it is not named in the request, **ask the question first** (before any setup): propose the environment's default model (often the powerful free model available, high variant) + the alternatives actually available (via the delegation capabilities). The chosen model applies to **all** rounds. Resolve its **exact ID** (provider/model/variant) in the capabilities and note it in the ledger — "Spark xhigh" is not enough, the resolved ID is. The user may interrupt at any time to change it: acknowledge, note the change in the ledger, apply it from the next round.
3. **The feature**: one sentence — what, for whom, what "done" looks like.

If the request contains neither the word council nor a scored loop, do not start this loop: it is an ordinary improvement task.

## 1. Round 0 — benchmark, grid, baseline (before any code of the feature)

1. **Clean branch**: dedicated worktree/branch from a fresh `origin/main` (fetch first). Never the dirty checkout or an existing feature branch. One commit per round on that branch.
2. **Frozen scoring grid**: 3 to 6 criteria tailored to the feature (e.g. relevance, coverage, usability, reliability, honesty for a search; correctness, robustness, performance, perceived quality for a tool), each /10 plus an overall /10. Written once, **never modified afterwards** — otherwise scores are no longer comparable.
3. **Mandatory real benchmark**: a way to exercise the feature through its real entry points (no mocking the thing being measured) on cases representative of real usage, with outputs saved per round: `baseline`, `r1`, `r2`… in dated, never-overwritten files (often `/tmp/opencode/` for network benchmarks, a versioned script/test otherwise). The benchmark precedes any code: **no measurable benchmark = escalate, do not start**.
   - Disclose environment limits in the benchmark (rate-limited IP, quotas, cold first call): the council must be able to separate noise from structure.
   - A warmup request at the head if the process's first call is penalized (cold DNS, JIT) — labeled as such, excluded from scoring.
4. **Measured baseline** before the first improvement. The ledger starts here.

## 2. The round loop

1. **Read the previous verdict** (or the baseline at round 1): take its prioritized gaps in order. Classify each failure **system vs model** from the traces/outputs — fix the system in code; turn model faults into guards (refusal + retry in the tool result, effect verification, assertion), never into a longer prompt.
2. **Implement** the smallest complete change that addresses the top gaps (code + tests for the new rules).
3. **Test**: targeted suites green, typecheck, lint on touched files.
4. **Re-measure**: rerun the benchmark → new `r<N>` file (never overwrite previous ones).
5. **Commit** the round (message: what changes + why, not the score — it comes after).
6. **Run the council**: new thread/sub-agent, chosen model+variant, self-contained brief (template §4). The council modifies nothing.
7. **Report the score to the user** in one line per round (score, delta, gap #1).

## 3. Stopping rules

- **Target reached** (overall score ≥ target) → finish (§5).
- **Plateau**: 2 consecutive rounds with no overall-score gain **and** the council attributes the ceiling to an external wall (missing secret, quota, network/IP, provider) → **escalate**: stop the loop, document the ceiling and the exact action that only the user can take (e.g. "create a free X API key and put it in .env"), deliver anyway (§5). Never spin idle against an external wall.
- **Model changed by the user** mid-loop: apply from the next round, note it in the ledger. This is not a restart.
- A regressing round is corrected in the next round; an honest label regression (e.g. `strong`→`weak`, justified) is not a code regression — say so explicitly.

## 4. Council brief (template, to fill per round)

> You are the EVALUATION COUNCIL, ROUND <N> (fresh thread), of the feature <X> of <project>. No code modification. Score /10, proof, skeptical.
>
> HISTORY: <score trajectory + commits per round, 1 line each>. Frozen grid (round 0): <criteria>. This round implemented: <summary of the commit>. (Round >1: its prioritized gaps were <list>.)
>
> BENCHMARKS: baseline <file>, previous round <file>, current round <file> (any warmup excluded). Code: <path/branch>. Environment context to distinguish from the structural: <known limits>.
>
> METHOD: benchmarks + code only. Do not rerun a benchmark in a burst if the measured resource is rate-limitable; at most one pass via <measurement means> if a number is missing.
>
> CRITERIA per case: <frozen grid>. For each criterion, say whether the measured signal can be gamed (e.g. a max that whitewashes a batch, a title containing the word without answering) — the council scores what was delivered, not the best candidate.
>
> OUTPUT (in the user's language):
> - OVERALL SCORE X/10 (history: …)
> - Per-case scores of the current benchmark + cited proof (lines)
> - Each gap from the previous round: resolved / partial / present / regression introduced
> - REMAINING GAPS prioritized toward the target (precise code cause + fix; code vs environment vs secret)
> - VERDICT: real gain vs previous round? Is the ceiling without the secret reached? What is the minimum secret/action that would unblock the next step, rung by rung in the relevant code?

## 5. Delivery

- One commit per round; **final PR toward the default branch, never merged without the user's explicit go-ahead**. The PR body contains: score trajectory per round, benchmark-by-benchmark proof (2-3 lines), ceiling reached if any + the action required from the user, risks/rollback.
- Cleanup: delete unversioned temporary benchmarks (throwaway tests), keep benchmark outputs out of the repo or in the ledger if the project keeps them.
- If the project has a durable memory (Brain, learnings…), record there: scores per round, ceiling, pending secret/action — one lesson per file, not a report.

## 6. Loop pitfalls (learned in real conditions)

- **Same thread = complacent council.** Fresh thread each round, without history: it can only be influenced by the benchmarks and the code, not by the previous round's justifications.
- **Scoring the code, not the delivered.** The council must judge the benchmark outputs (real results), proof by proof. A fix "present in code" with no effect on the benchmark = partial, not resolved.
- **Noisy benchmark = noisy scores.** IP rate limits, quotas, cold DNS and cold first calls dominate micro-diffs: require the council to separate noise from structure, and never conclude a code regression from a single uninstrumented sample.
- **Self-awarded labels by the measured system.** If the feature produces its own quality indicator, the council must challenge it (can it be saturated by well-formed noise?). An honest label that lowers the score is a gain, not a regression.
- **The judge needs budget.** If the feature has a judging/re-ranking stage, reserve its time in the total budget — otherwise it never runs and everything rests on lexical proxies.
- **Do not confuse code ceiling with environment ceiling.** When the council says "without secret X, ceiling ~N", the loop stops (§3): what follows is a user action, not one more round.
- **The benchmark is replayed, never rewritten.** Same cases, same protocol from one round to the next; enrich the benchmark (scores, dates, more candidates shown) only by announcing it, never by changing cases mid-route to raise the score.
