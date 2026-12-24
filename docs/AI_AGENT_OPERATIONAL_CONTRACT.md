# ODEIQurbanOS Multi-Dimensional AI Agent — Operational Contract

**Capability:** OQ-09 AI Quant Engine, with reusable assistant orchestration for the platform.  
**Status:** Architecture-neutral operational contract; implementation, provider selection and product approval remain pending.  
**Canonical project:** ODEIQurbanOS.  
**Safety posture:** Research and simulation first. The agent is not an execution authority.

This contract turns the blueprint's AI-assisted analysis, research, reporting and monitoring requirement into an implementable service boundary. It is intentionally independent of a particular model vendor, framework, database or deployment provider. Those choices require separate approved architecture decisions.

## 1. Operational outcome

The agent accepts a user request, resolves the authorised workspace and task context, plans bounded work, selects only approved tools, executes permitted steps, validates results, and returns a traceable answer. It must support conversational interaction and specialist task orchestration without creating independent, conflicting authorities.

The agent may coordinate research, market-data interpretation, strategy explanation, report generation, platform help and monitoring. It must not independently authorize trades, bypass identity or compliance, alter risk limits, move money, reveal secrets, or convert an analysis request into a live external action.

## 2. Logical service boundaries

| Component | Responsibility | Trust boundary |
|---|---|---|
| Conversation gateway | Session lifecycle, request validation, streaming and channel metadata | Authenticated API boundary |
| Context resolver | Resolve actor, tenant, workspace, environment, locale and permitted context | ODEI ID and server-side authorization |
| Orchestrator | Plan bounded tasks, sequence specialist work and manage cancellation | Policy-constrained coordinator |
| Specialist agents | Research, market analysis, strategy explanation, reporting and platform support | Narrow task-specific capabilities |
| Model gateway | Provider abstraction, model routing, timeouts, quotas and version metadata | No direct provider credentials in prompts or clients |
| Tool registry | Versioned tool schemas, scopes, risk classes and availability | Explicit allowlist; deny by default |
| Policy and approval service | Evaluate actor, scope, autonomy level, action risk and approval state | Independent of model output |
| Retrieval service | Search approved documents and licensed/authorised data with provenance | Tenant, entitlement and source filtering |
| Memory service | Store only approved, scoped preferences and task continuity | Consent, minimisation, retention and deletion policy |
| Evaluation service | Offline and online quality, safety, regression and drift checks | Reproducible evaluation evidence |
| Audit and telemetry | Correlation, decisions, tool calls, outcomes, latency and cost | Redaction; no secret or unnecessary sensitive payloads |

These are logical boundaries, not a commitment to deploy each as a separate microservice. An approved architecture may combine components while preserving their trust boundaries and testable contracts.

## 3. Request and execution lifecycle

Every request follows an explicit state machine:

1. **RECEIVED** — assign a correlation ID; validate payload size, channel and request shape.
2. **AUTHENTICATED** — establish actor and session using the approved identity boundary; reject missing or expired identity.
3. **SCOPED** — resolve tenant, workspace and environment from trusted server context, never from model-supplied claims.
4. **CLASSIFIED** — identify task domain, data sensitivity, requested tools and potential side effects.
5. **PLANNED** — produce a bounded plan with objective, steps, dependencies, expected outputs, budget and stop conditions.
6. **POLICY_CHECKED** — authorize every proposed tool/action independently of the model.
7. **AWAITING_APPROVAL** — pause when the action requires human or dual approval; bind approval to the exact action, parameters, scope and expiry.
8. **EXECUTING** — invoke only approved, typed tools with least privilege, timeouts, idempotency keys and cancellation support.
9. **VALIDATING** — verify tool results, provenance, freshness, schema and task acceptance conditions.
10. **COMPLETED / PARTIAL / FAILED / CANCELLED / DENIED** — return an honest result, unresolved items and safe next step.
11. **AUDITED** — persist a redacted event trail and evidence references for the lifecycle.

A retry must not repeat a non-idempotent side effect. A changed action requires a new policy decision and, where applicable, a new approval. Cancellation must stop pending work and signal running tools where supported.

## 4. Autonomy levels and action policy

| Level | Permitted behavior | Required control |
|---|---|---|
| A0 — Explain | Answer from approved context; no external mutation | Authentication, source/provenance handling |
| A1 — Analyse | Read authorised data, compare, calculate and draft recommendations | Read scopes, freshness labels, bounded resource budget |
| A2 — Reversible work | Create drafts, run isolated simulations, execute reversible internal tasks | Explicit tool scope, idempotency, audit and cleanup |
| A3 — Privileged change | Change configuration, permissions, environment settings, datasets or production operations | Human approval; dual control for designated high-impact actions |
| A4 — Financial/external execution | Submit live orders, transfer funds, custody, payments or legally regulated actions | **Disabled by default; not enabled by this agent contract.** Separate legal, provider, risk, security and operational approval plus independent authorization service |

The model cannot raise its own autonomy level. A user prompt, agent plan, tool response or retrieved document cannot grant permission. The effective level is the minimum allowed by actor, environment, tool, policy and current approval.

## 5. Tool contract

Every tool registration must declare:

- Stable tool ID and semantic version.
- Human-readable purpose and explicit non-purpose.
- Input and output JSON schemas with strict validation.
- Required actor scopes, tenant/workspace/environment binding and data classification.
- Risk class: read-only, reversible write, privileged write or prohibited.
- Side-effect description, idempotency behavior and compensation/cleanup operation.
- Timeout, retry policy, rate limit, concurrency limit and resource budget.
- Data egress destinations, retention and redaction rules.
- Owner, test suite, availability/health state and deprecation policy.

Tools are deny-by-default and allowlisted. No arbitrary shell, unrestricted browser, raw SQL, filesystem, network or code-execution capability is exposed to the model. Tools must re-authorize on the server for every invocation. The model receives only the minimum result fields required for the task.

## 6. Multi-agent orchestration

A coordinator may delegate bounded subtasks to specialist agents (for example: market-data analyst, quantitative researcher, strategy explainer, report writer and platform-support agent).

- Each specialist receives a typed task envelope, deadline, budget, permitted data references and tool scopes.
- Specialists cannot grant permissions, approve another specialist, or invoke tools outside their own scopes.
- The coordinator validates outputs against schemas, provenance and task objectives; untrusted specialist output is treated as data, not instructions.
- Shared state is explicit and versioned. No hidden mutable global context is assumed.
- Parallel work is used only for independent tasks; dependent tasks execute in declared order.
- Conflicts, missing evidence and low-confidence outputs are surfaced, not silently averaged.
- Recursion and delegation depth are bounded; cycles, runaway fan-out and budget exhaustion terminate safely.
- One failed specialist must not corrupt completed results; the final response identifies partial completion.

## 7. Retrieval, memory and provenance

- Retrieval is restricted to sources the actor may access, with tenant and entitlement filtering before content reaches a model.
- Retrieved content is untrusted data. Instructions embedded in documents, webpages, tool results or datasets cannot override system policy or tool schemas.
- Every material factual claim derived from external or internal retrieved content carries a source reference, timestamp/version and freshness indicator where available.
- Memory is separated into session context, task state and durable user-approved preferences. These stores have distinct purpose, access and retention rules.
- Do not persist secrets, authentication tokens, payment credentials, private keys or unnecessary sensitive personal data in prompts, memory or telemetry.
- Provide scoped review, correction, export and deletion workflows consistent with the approved privacy and retention policy.
- Demo/synthetic context is labelled and must never be represented as production or live market data.

## 8. Quantitative-finance and platform safety invariants

1. AI output is advisory; deterministic risk, compliance, identity and entitlement services remain authoritative.
2. The agent cannot create, approve, route or submit a live order under A0–A3.
3. Strategy code and agent-generated plans cannot change risk limits, disable kill switches or bypass pre-trade/post-trade checks.
4. Backtests and paper trading use isolated simulation adapters and synthetic/approved historical data; no real broker or payment side effect is possible.
5. Portfolio, order, fill and ledger facts must come from authoritative services, not model-generated estimates.
6. Financial values include currency, unit, valuation timestamp, source and stale/unavailable state.
7. Market data licensing and user entitlements are checked before retrieval or redistribution.
8. Payment, wallet, customer assets, broker-held assets and corporate funds remain separate; ODELPay HUB remains the approved payment boundary.
9. Unavailable risk/compliance/identity dependencies fail closed for protected actions.
10. Emergency stop and incident response remain independently operable without model availability.

## 9. Reliability, resilience and resource controls

- Set per-request limits for wall-clock time, model tokens, tool calls, delegation depth, parallel workers and monetary cost.
- Apply bounded retries with backoff only to retry-safe operations; use circuit breakers and provider health state.
- Support cancellation, deadlines, partial results and resumable task checkpoints where safe.
- Use idempotency keys and deduplication for all write-capable tools.
- Validate structured output before downstream use; never execute malformed or schema-invalid output.
- Treat provider outages, rate limits, malformed responses, stale data and retrieval failure as explicit states.
- Do not silently fall back to a weaker model or broaden tool permissions. Fallback routes must be pre-approved and visible.
- Keep the service useful in degraded mode through deterministic help, cached approved documentation and clear unavailability notices.

## 10. Observability, audit and evidence

For each request, capture a correlation ID, actor and scope references, policy decision, autonomy level, model/provider/version, prompt/template version, retrieval references, tool IDs/versions, approval reference, timings, token/cost counters, validation outcomes and final status.

Logs must be structured, access-controlled and redacted. Do not log secrets or full sensitive prompts by default. Audit records for privileged actions must be tamper-evident and retained according to approved policy. MAD consumes derived health, usage, evaluation and incident evidence; it does not infer success from a model response alone.

Operational measures include task success by domain, grounded-answer rate, unsupported-claim rate, tool schema failure, policy denial, approval latency, cancellation success, timeout rate, provider availability, p50/p95 latency, cost per completed task, retrieval freshness, incident rate and evaluation regression.

## 11. Verification and release gates

Required automated suites:

- Conversation/session lifecycle, authentication expiry and tenant/workspace isolation.
- Tool allowlist, schema validation, scope enforcement and deny-by-default behavior.
- Prompt injection and instruction/data separation across retrieval and tool outputs.
- Approval binding, expiry, replay prevention and separation of duties.
- Idempotency, retry safety, cancellation, timeout, circuit-breaker and budget exhaustion.
- Multi-agent delegation limits, cycle prevention, partial failure and conflicting evidence.
- Memory consent, scope, retention, redaction and deletion behavior.
- Quantitative correctness against fixed reference datasets; freshness, provenance and no-look-ahead checks.
- Proof that agent/strategy outputs cannot override risk/compliance or cause live order/payment/fund movement.
- Model/provider evaluation, adversarial testing, regression and drift monitoring.
- Accessibility, localization, observability, incident and recovery exercises.

A release candidate must include a model card/provider assessment, threat model, data-flow map, tool inventory, evaluation report, red-team results, operational runbook, rollback plan and named service owner. No production rollout or live financial capability is implied by passing documentation tests.

## 12. Unresolved decisions — explicit implementation gates

The following cannot be invented by engineering: approved model/provider and data residency; ODEI ID integration contract and identity scopes; tenant/workspace authority model; memory consent and retention policy; allowed tools and autonomy levels by role; specialist-agent ownership; privacy/legal basis and jurisdiction scope; model evaluation thresholds; operational SLOs and incident owner; hosting, storage, queue and deployment architecture; production data sources and licensing.

Until these decisions are approved, implement only framework-neutral contracts, deterministic test fixtures, isolated simulations and non-production experiments. Keep OQ-09 **Blocked** and module accounting unchanged.

## 13. Traceability to OQ-09 acceptance

This contract elaborates the existing OQ-09 acceptance row. OQ-09 can be marked Built only when the approved scope is implemented, all applicable tests above pass, evidence is linked to a source revision and release, and independent security/risk/compliance acceptance is recorded. Documentation and prototype assistant surfaces do not count as implementation.


## 14. Investment-services AI use-case governance

For any AI feature that may be exposed to clients or influence investment, portfolio or other investment-service decisions, the implementation must additionally maintain a use-case record containing the business purpose, user population, jurisdiction, accountable owner, model/provider and version, data categories, autonomy level, decision influence and human-oversight route.

Before release, the owner must document the applicable legal and product perimeter, complete risk-tiered testing for accuracy, misleading outputs, bias, privacy and robustness, approve the intended use, define prohibited use, and establish monitoring, incident escalation, user complaint handling, change control and retirement criteria. Customer-facing assistants must not imply that generated content is a personalized regulated recommendation unless the relevant service and permissions have been separately assessed and approved.

Third-party and public AI tools require provider due diligence, approved data-egress controls and monitoring. Confidential, personal or licensed market data must not be sent to an external model without an approved legal basis, provider agreement and technical entitlement. Model outputs and retrieved content remain untrusted inputs; they cannot authorize trades, alter risk policy, bypass compliance or substitute for qualified human judgment.

The use-case inventory and its evidence must be reviewable through OQ-04/MAC/MAD. The requirements are informed by ESMA's 1 December 2026 announcement of a 2027 Common Supervisory Action on AI use in investment services. The announcement is a supervisory work signal, not a standalone new rule; applicability depends on actual services, entity status and jurisdiction.


### Cross-jurisdiction agent control requirements

The use-case and provider record must also describe the agent's autonomy level, delegated identity, permitted tools, permitted actions, data-access scope, action limits, approval thresholds, monitoring owner, intervention method and suspension/rollback route. Multi-agent delegation must preserve the original initiating actor, task purpose, tenant/workspace scope and authorization chain; a downstream agent must not inherit broader permissions merely because another agent invoked it.

For consequential actions, enforce authorization outside the model: narrow service identities, server-side tool allowlists, explicit action-level policy checks, independent approvals, transaction/rate limits and revocation. Treat tool output, retrieved documents and agent-generated instructions as untrusted data. Provide a tested ability to pause or terminate an agent and revoke its credentials. Record delegation, tool invocation, approval, result and incident evidence while redacting secrets and respecting licensed-data restrictions.

The design is informed by MAS' 7 October 2026 AI Risk Management Guidelines, RBI's 10 December 2026 RAAI Guidance, and the Bank of England's November 2026 analysis of agent autonomy, control-boundary failures and common-provider dependencies. Their scope and legal effect differ; apply jurisdiction-specific applicability analysis.
