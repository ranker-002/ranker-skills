# Target types: where to find capabilities and what to expect

Identify the type (a target often cumulates several: a desktop app with an AI-agent chat is simultaneously Desktop, AI Agent, API). For each type: capability sources (phase 1), typical lifecycle chain, statistically frequent bottlenecks, specific verifications.

Contents: AI agent / conversational assistant · Backend / API · Web app (front) · Desktop (Tauri/Electron/native) · Mobile · CLI / library / SDK · Data pipeline / ML · Infra / CI-CD · Database · Non-software process

---

## AI agent / conversational assistant (chat, tools, MCP, multi-agent)

**Capability sources**: tool catalog/registry, tool schemas, system prompts and their capability lists, MCP servers, router/planner/intent classifier, skills/plugins, generated workflows, slash commands, templates, memory, card/panel UI. Count tools declared, exposed by default, exposed after discovery, actually called (traces/database).
**Chain**: message → language/intent detection → routing (deterministic fast path or LLM) → tool-subset selection → prompt construction → model call (streaming) → tool call → execution → result returned to the model → loop → final answer → rendering → memory.
**Frequent bottlenecks**:
- Reachability: complete tool absent from the exposed catalog; "discovered" out-of-category tool never loaded; cap on the number of tools shown to the model (a few dozen out of hundreds); two entry points (API and MCP) not applying the same aliases.
- Contract: same field named `id` and `xId` in the same domain, the model gives the right value under the wrong key; global replacement breaking schemas; required parameters not indicated.
- Loop: turn cap reached and "done" status; catch-up overwriting the plan; compression breaking call/result pairing; tool loop without a stopping criterion or effect assertion.
- Time: prompt of tens of thousands of tokens evicting the fast provider and breaking streaming; three stream deadlines (setup/idle/absolute); reasoning discarded or buffered ("I see nothing"); sequential LLM calls that could be parallel; cost = call count × output size.
- False successes: tool returning a plausible success without acting; the agent announces it did what it did not do (invented narrative); sub-agents/multi-agent without effect assertion; declared but unmeasured cost.
- Output: rendering derived from the model's text instead of execution data; truncation of a tool result at N characters with no handle to fetch the rest; artifacts never attached to the panel.
- Guardrails: confirmations accepted ~100% (empty guard) or, conversely, blocking; capability allowlist excluding legitimate tools.
- Memory: written by telemetry, read by nobody; decorative page context (ID absent from the prompt, read by zero tools).
**Specific verifications**: replay typical requests in the request × expected-capability matrix; read failed runs in the database (trace tables) before reading code; measure tokens/calls per request type; verify every prompt capability exists in the catalog and vice versa.

## Backend / API / services

**Sources**: routes/controllers, OpenAPI specs, jobs/cron/queues, webhooks, event handlers, RPC, GraphQL. **Chain**: request → auth → validation → logic → DB/external → response → event/side effect.
**Bottlenecks**: inconsistent validation between routes; no idempotence (retries = double effects); connection pool vs serverless concurrency; platform max duration < operation duration; scheduled jobs never wired in prod; webhooks without recovery; missing pagination; N+1; generic 500 errors; rate limits; CORS/CSP; transactions unavailable on the HTTP driver; unapplied migrations; compute region ≠ DB region.
**Check**: actually call the routes (staging/local) with valid, invalid, huge inputs; read 5xx logs and p95 latencies; list jobs and their last run.

## Web app (front)

**Sources**: routes/pages, interactive components, forms, network calls, state stores, service workers. **Chain**: UI action → state → API call → result rendering.
**Bottlenecks**: state read late (closure); broken hydration; bloated bundle (huge catalogs, dead imports); lying dev cache; missing empty/loading/error states; API envelopes not unwrapped (blank screen); global shortcuts capturing input; mounted/unmounted component losing state; accessibility; CSS differing dev/prod; mobile/small screens.
**Check**: production build, bundle sizes, walk the scenarios in a real browser, screenshots.

## Desktop (Tauri, Electron, native)

**Sources**: IPC commands, window capabilities/permissions, native plugins, menus, shortcuts, tray/island/widget, sidecars, auto-update, local tools (shell, files, screenshots, automation). **Chain**: UI → IPC → native host → OS/local tool → return.
**Bottlenecks**: missing permission/capability on a window (silent failure, build only); window created off the main thread; system dependencies absent for the user (ydotool, AT-SPI, Wayland vs X11, browser); processes `kill` that kill nothing; index serving stale content; lost temporary profile; client pointed at a dev server; paths/rights; unpackaged sidecar; CSP; updates/signing; missing local failure journal.
**Check**: run the real build (not just dev); list IPC commands declared vs registered vs called; permissions × windows matrix; test on each targeted OS/display server.

## Mobile

**Sources**: screens/navigation, native modules, permissions, deep links, notifications, storage. **Bottlenecks**: packages misaligned with the SDK version; undeclared peers (the app does not even bundle); runtime permissions refused without fallback; unstable/offline network; background killed by the OS; API envelopes white-screening; theme/contrasts; screen sizes; stores (review, signing).
**Check**: actually bundle/compile; verify version alignment; offline scenarios.

## CLI, library, SDK

**Sources**: commands/subcommands/flags, exported public API, doc. **Bottlenecks**: documented flag not implemented; ignored exit codes; missing error message; different non-interactive (CI) behavior; executable version compatibility; missing export (`index`); wrong types; drifted documentation.
**Check**: execute each command with valid/invalid input; compare exports vs doc.

## Data pipeline / ML

**Sources**: steps/DAG, sources and sinks, models, evaluation sets. **Bottlenecks**: step absorbing errors and passing empty data; schema drift between steps; non-idempotent partial resume; train/test data leakage; throughput limited by the slowest step (identify which by measurement); recompute cost; inconsistent embedding dimension/type; unmonitored drift; unwired scheduler.
**Check**: volume per step (in/out), time per step, failing row; replay a window.

## Infrastructure, CI/CD

**Sources**: pipelines, deployment scripts, IaC, secrets, environments. **Bottlenecks**: runner billing/quotas blocking everything; `continue-on-error` steps; stale caches; missing secrets in an environment; non-reproducible deployment; no rollback; regions; out-of-process crons; token permissions; job durations.
**Check**: run history (failure rate, duration, skipped steps), environment diff.

## Database

**Sources**: real schema (introspection), migrations, application queries, indexes. **Bottlenecks**: migration journal desync from the real schema; unindexed queries; long locks; cold connections; size limits; missing constraints; never used/written tables (0 rows); ill-suited types.
**Check**: compare expected/real schema; slow queries; per-table counts; execution plans.

## Non-software process (operations, team, business flow)

The method applies as-is: "capabilities" = tasks/services the process promises; "chain" = steps, handoffs, validations, tools; "bottlenecks" = single overloaded step, approval waiting, information lost in transfer, ambiguous rule, dependency on one person, step without feedback, missing measure. Evidence = histories, tickets, measured delays, interviews. Lenses: reinterpret L04 (capacity), L05 (waiting delays), L08 (approvals), L10 (silent rework), L14 (visibility), L17 (human load).
