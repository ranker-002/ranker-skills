# Bottleneck taxonomy: 17 lenses

Each lens is a question asked **of every capability and every link of the chain**. For each: the question, what to look for, the probes (patterns to search regardless of language, to adapt to syntax), and the symptoms a user or a log shows.

Contents: L01 Reachability · L02 Routing · L03 Contracts · L04 Caps & truncations · L05 Time · L06 Concurrency & resources · L07 State & context · L08 Guardrails & permissions · L09 Dependencies · L10 Errors & false successes · L11 Presentation · L12 Data · L13 Config & environments · L14 Observability · L15 Quality gates · L16 Cost & scale · L17 Human flow

Most recurrent defect families in real audits, to look for first: false successes (no-op), declared but unreachable capability, cap that caps nothing or, conversely, that cuts silently, several stacked deadlines of which only one was noticed, same field named two ways, tests/gates that do not run or have been red for a long time, "works in dev, not in prod", metric measuring something other than what you think.

---

## L01 Reachability: declared ≠ exposed

**Question**: for each capability, does a real, complete path exist from the user to execution?
**Look for**: capability implemented but never registered; registered but filtered (allowlist, category, role, platform, flag); exposed but never offered by the router/UI; documented but removed; dead code; two registries that diverge; lazy loading that never triggers; planner → category → catalog chain cut at one link.
**Probes**: list of identifiers in the registry vs in the doc vs in the UI (set difference); callers of each handler (zero callers = dead); `enabled|disabled|flag|feature|beta|allowlist|whitelist|hidden|deprecated`; multiple entry points (HTTP, CLI, MCP, queue, cron) not all applying the same aliases/guards.
**Symptoms**: "the doc says it can do X but it never does", capability at 0 invocations in production.

## L02 Routing and selection

**Question**: does a real request land on the right capability, stably?
**Look for**: ambiguity between neighboring capabilities; names or descriptions too close; intent classifier with incomplete categories; uncovered language; out-of-category capability never loaded; limit on the number of candidates shown to the model/router; aliases defined in two places that diverge; deterministic router masking the LLM (or the inverse); wrong default fallback.
**Probes**: alias/synonym/regex tables; `fallback|default|else|catch-all` in the router; number of capabilities shown vs available; test-request set × expected capability (confusion matrix if runnable); prompts/instructions naming nonexistent capabilities.
**Symptoms**: wrong action for a clear request; "delete" that lists; different results depending on phrasing.

## L03 Contracts and schemas

**Question**: do producer and consumer speak exactly the same shape?
**Look for**: field named differently per domain (`id` / `taskId`); mismatched types (number vs string, date); undeclared required parameters; validation too strict (rejects legitimate input) or too lax (lets through, fails later); silent coercion; schema version drifting between client, server, database, doc; duplicated definitions; mass global replacements that broke schemas; response envelopes the client never unwraps.
**Probes**: all definitions of the same concept (grep the name); validation schema vs TypeScript/Python type vs table; `as any|cast|unwrap|!|unsafe|ignore|passthrough|additionalProperties|optional`; error contract.
**Symptoms**: 400/422 on "correct" calls, blank screen on unexpected envelope, valid ID passed under the wrong key.

## L04 Caps, limits and truncations

**Question**: which quantities are bounded, by whom, and what happens at the edge?
**Look for**: max tokens/characters/items/pages/steps/turns/depth/file size/lines; cap that retains nothing (counted but never enforced); cap enforced without signal (silent truncation, "2,000 chars with no handle to fetch the rest"); incompatible caps between layers (UI 50, API 20, DB 100); exposed-tool limit below the useful set; loop stopped at the cap but reported "done".
**Probes**: `max|limit|cap|top_k|take|slice|head|truncate|ellipsis|\.\.\.|page_size|batch|chunk|MAX_|_LIMIT|budget|quota|depth|steps|turns|iterations`; compare each value to the real data size and to the neighboring layer's value; check where each value is **read** (a never-read constant caps nothing).
**Symptoms**: incomplete results with no warning, "done" when only part was processed, long task cut at the same point.

## L05 Time: latency, timeouts, retries

**Question**: does total time fit every budget, and are deadlines ordered?
**Look for**: a flow often has **several** deadlines (connection setup, inactivity between chunks, absolute duration): noticing only one is useless; maximum duration imposed by the hosting platform vs real operation duration; upstream deadline shorter than downstream (the client gives up before the server finishes); cold start; sequential calls that could be parallel; retries without backoff/jitter amplifying the outage; missing keepalive on long streams; polling too frequent or too rare; huge prompt that switches provider or breaks streaming; time measured off the real path.
**Probes**: `timeout|deadline|maxDuration|keepalive|heartbeat|retry|backoff|sleep|poll|interval|ttl|abort|signal|cold|warm`; establish a budget: sum of serial steps vs the lowest cap in the chain; real traces/timestamps if accessible (percentiles, not averages).
**Symptoms**: intermittent cutoffs at constant duration, "works locally", slow first call, second request succeeds.

## L06 Concurrency and resources

**Question**: what happens when several things arrive at once or resources are scarce?
**Look for**: saturated connection pool (the error often blames the database while the local pool is full); slow cold connection; locks, queues, semaphores without limit or deadline; event loop blocked by synchronous work; descriptor/memory/process leak; race between writes; no backpressure (producer faster than consumer); provider rate limits; reentrancy (same action launched twice); double-click/burst; background tasks without an owner.
**Probes**: `pool|max_connections|semaphore|mutex|lock|queue|worker|thread|spawn|async|await|Promise.all|rate|throttle|debounce|singleton|global state|setInterval`; (retries × concurrency) vs pool size; no idempotence = double effects.
**Symptoms**: connection errors under load, total freeze then recovery, doubled effects, climbing memory.

## L07 State, context and memory

**Question**: is the needed information still there, consistent and in the right order when needed?
**Look for**: context window growing until overflow; compression/summarization breaking tool call↔result pairing or losing the goal; in-memory state lost on restart/deploy/different serverless instance; stale cache; state lagging behind the UI (reading stale state in a closure); impossible resume after a cut; session mixed between users/projects; memory written but never read back (telemetry disguised as memory); plan overwritten by a catch-up; idempotence.
**Probes**: `cache|memo|session|store|state|ref|global|singleton|localStorage|redis|ttl|invalidate|compact|summarize|truncate history|resume|checkpoint`; for each piece of "remembered" data: who writes it, who reads it (zero readers = decorative).
**Symptoms**: the assistant "forgets", stale text served, different behavior after a refresh/redeploy.

## L08 Guardrails, permissions, authorizations

**Question**: do the guards let legitimate use through and stop illegitimate use, and at what cost to the user?
**Look for**: missing permission/scope/capability silently blocking (very frequent on capability apps: desktop, mobile, extensions); refusal by default without a message; confirmations so frequent they are accepted 99% of the time (approval fatigue = empty guard); guard applied on one entry point but not another; too-narrow allowlist; sandbox forbidding the necessary path; expired tokens without renewal; dev/prod rights difference; missing access controls (also a security risk: flag it).
**Probes**: `permission|scope|capability|allow|deny|guard|policy|confirm|approve|sandbox|role|acl|csp|cors|origin|token|expires|refresh`; compare the set of allowed actions to the set each capability needs; accepted/refused confirmation rate if logged.
**Symptoms**: "nothing happens" on click, silent refusal, window or resource inaccessible only in build.

## L09 Dependencies and integrations

**Question**: what happens when what you depend on is slow, absent, changed or refuses?
**Look for**: single provider without fallback; fallback masking the outage; removed/changed version/model/API; exhausted quota/credit; missing key in prod; network/proxy/firewall; local dependency (binary, service, driver, OS, Wayland vs X11, browser) absent for the end user; transport that only works locally (localhost called from a remote function); "free" providers that disappeared; stale model/provider list; misaligned packages (undeclared peers, mismatched SDK versions).
**Probes**: all hardcoded URLs/hosts/endpoints; `localhost|127.0.0.1|0.0.0.0`; list of external dependencies and for each: fallback? deadline? surfaced error?; `package.json`/`pyproject`/`Cargo.toml`: peers, floating versions, duplicated packages; health check.
**Symptoms**: works only on the developer's machine, sudden outage with no code change, 401/403/429/5xx errors.

## L10 Errors, recovery and false successes

**Question**: when something fails, does the system know, say so, and know how to recover?
**Look for**: **silent no-op** (the function returns a plausible result while doing nothing: default value, empty list, constant `ok: true`, "not implemented" path returning success); swallowed exceptions (`catch {}`, `except: pass`, `.catch(() => {})`); partial failure reported as success; "done" status on cap reached; fallback overwriting the previous model/step's answer; half-done side effects without rollback; untyped errors (everything becomes "unknown error"); ignored exit codes; missing effect assertion (nobody checks the action actually happened); retry loops on unrecoverable errors, and conversely the one recoverable error left unhandled.
**Probes**: `catch|except|rescue|recover|unwrap_or|\|\| \[\]|\?\? \{\}|return true|ok: true|success: true|TODO|FIXME|not implemented|stub|noop|mock|fallback|ignore|swallow|exit code|\.status`; for each side-effecting function: where is the proof the effect happened? Write test: call with invalid input, watch whether the failure is visible.
**Symptoms**: the assistant announces it did what it did not do; zero errors in the logs while the user sees the failure.

## L11 Output and presentation

**Question**: does the obtained result reach the user, readable and faithful?
**Look for**: result produced but not displayed (hidden panel, tab, scroll); rendering derived from the model's text instead of execution data; display truncation with no way to fetch the rest; broken formatting (markdown, `$` currency, apostrophes, fences shared with the stream); UI language different from the detected language; missing progress indication ("it's slow" = "I see nothing"); links/IDs copied by the model instead of injected; components vanishing on some routes; theme (contrast, light/dark mode).
**Probes**: render paths for each result type; component per output type: does it exist?; `dangerouslySetInnerHTML|innerHTML|overflow:hidden|display:none|hidden|truncate|line-clamp|ellipsis`.
**Symptoms**: "it worked but I saw nothing", empty card, text cut clean off.

## L12 Data and persistence

**Question**: is what is written consistent, durable, retrievable?
**Look for**: unapplied migrations or desync journal; code schema ≠ database schema; missing transactions where needed (or drivers not supporting them); non-atomic writes; missing keys/uniques; missing indexes (slow query at scale); orphan data; fields written never read; ill-suited column type (embedding dimension, text vs vector); backups; timezones/date formats; unfiltered soft deletes.
**Probes**: migrations vs introspection of the real schema; `transaction|BEGIN|commit|rollback|unique|index|foreign key|cascade|deleted_at|default|NOT NULL`; count real rows per used table (a 0-row table is a capability never exercised).
**Symptoms**: "table does not exist" in prod only, duplicates, vanished data, query crawling as volume grows.

## L13 Configuration, environments, deployment

**Question**: does the system actually built, deployed and launched behave like the one tested?
**Look for**: missing env var in prod (or declared but never read); different default per environment; flag enabled only in dev; build stripping code or permissions (tree-shaking, window capabilities); client pointed at a dev server; compute region ≠ database region (latency); static assets missing from the package; CSP/CORS; out-of-process scheduler/cron never wired in prod; stale `dist/` artifact; secrets in plaintext; repo documentation drifted from reality (test command that does not start, dead scripts).
**Probes**: all env reads (`process.env|os.environ|env::var|getenv|import.meta.env`) vs what is set; `.env.example` files, deployment config, CI; dev/prod behavior diff; actually run the build command.
**Symptoms**: "works only in dev", crons at 0 executions, a function existing locally and not in prod.

## L14 Observability and diagnosability

**Question**: if it fails, will we know, and can we find out why quickly?
**Look for**: untraced call (a whole path missing from traces, making measured latency misleading); metric not measuring what it claims; logs without a correlation ID; missing flush on ephemeral platform (everything lost silently); log level cutting useful info; missing alerts; uncategorized errors; failures shown to the user without a reason; telemetry feeding no decision.
**Probes**: `trace|span|metric|log|logger|sentry|otel|telemetry|flush|correlation|request_id`; list of critical paths and for each: trace? metric? alert?; compare measured duration to perceived duration.
**Symptoms**: "we don't know why", outages discovered by users.

## L15 Quality gates and tests

**Question**: do tests and checks actually prove it works?
**Look for**: suite that does not start (right command ≠ documented one); tests excluded by config or never run in CI; CI gate red for a long time (people learn to ignore it); test depending on an LLM/network and flaking; mocks replacing the actually failing path; coverage smoothed by small files while the core sits at 0-10%; trivial assertions; non-blocking typecheck; no integration tests on critical paths; undocumented pre-existing failure.
**Probes**: run the **documented** test command and note what happens; test file list vs what the config includes; coverage per file (not global); `skip|todo|xit|ignore|only|@pytest.mark.skip|continue-on-error`.
**Symptoms**: "it's green" but the regression slips through; number of executed tests far below the number existing.

## L16 Cost and scale

**Question**: at 10× or 100× the load, do budgets (money, tokens, compute) hold?
**Look for**: multiplied LLM/API calls (call count × output size = cost and latency); giant prompt rebuilt every turn; N+1; quadratic algorithms; unbounded growth (logs, history, cache, queues); no pagination; no cache where the result is stable; no spend cap; uncoordinated parallel tasks exhausting a quota; client-side rebuild of large data (catalog in the bundle).
**Probes**: loops containing I/O calls; payload sizes; `for ... await|map(async|SELECT in loop|.all()|findMany() without limit`; tokens consumed per typical request (measured if telemetry exists).
**Symptoms**: bill/latency exploding with usage, memory or database growing endlessly.

## L17 Human flow and experience

**Question**: can a real user carry the request through without being blocked by the design?
**Look for**: dead end (no next step, no way back); too many confirmations or choices; exposed internal vocabulary; first launch/onboarding showing no step; permissions to grant with no explanation; incomprehensible errors; shortcuts conflicting with each other (a global shortcut blocking a floating composer); accessibility (keyboard, screen reader, contrasts); broken layout (mobile, small screens, windows); missing empty/loading/error states; buried capability nobody finds.
**Probes**: walk the phase 1 scenarios as a user; inventory states (empty/loading/error/success) per screen; global event listeners; visible text vs target-audience vocabulary.
**Symptoms**: "I didn't know that existed", abandonment at a precise step, support repeating the same explanation forever.

---

## Custom lenses

When the request invites it (compliance, accessibility, i18n, energy, backward compatibility, privacy…), create an `X1…` lens: a question, what to look for, probes, symptoms, in the same format. Declare it in `ledger.py init --extra-lens`.

## Interactions to look for systematically

1. Upstream deadline < downstream deadline (the client gives up before the server).
2. Cap (tools, items, tokens) < size of the set it must process.
3. Retries × concurrency > pool or quota capacity.
4. Context compression × tool call/result protocol.
5. Guard applied on one entry point, absent on the others.
6. Robustness fallback masking the failure supervision was supposed to see.
7. Dev ≠ prod: transport, address, flags, regions, build permissions.
8. Aliases/mapping tables defined twice and diverging.
9. Complete capability but behind a category/planner that never picks it.
10. Green test replacing with a mock exactly the failing component.
