# ODEIQurbanOS Research-to-Paper-Trading Integration Contracts

**Status:** Architecture-neutral interface and safety contract draft.  
**Applies to:** OQ-01, OQ-02, OQ-05, OQ-07, OQ-08, OQ-09, OQ-10, OQ-13, OQ-14, OQ-15, OQ-17, OQ-18 and OQ-19.  
**Related research:** [Global Ecosystem Research and Parallel Delivery Plan](GLOBAL_ECOSYSTEM_RESEARCH_AND_PARALLEL_DELIVERY.md).  
**Approval:** Product owner, architecture, security, independent risk/compliance and finance/control approvals remain outstanding.

This defines stable domain boundaries for the first synthetic-data research-to-paper-trading vertical slice. It deliberately does not choose a programming language, application framework, database, broker, market-data provider, cloud, message bus or production deployment topology. It is an interface contract for parallel work, not an implemented service or permission to activate trading.

## 1. Design objectives and invariants

1. **Research first:** only deterministic synthetic fixtures are permitted until licensed datasets and their use rights are approved.
2. **Paper only:** every order in this slice is simulated. There is no live gateway, broker credential, payment, custody, settlement or external notification capability.
3. **Independent risk:** strategies, backtests, AI agents and OMS callers cannot issue or forge risk approval. The risk decision is a separately authenticated and auditable input.
4. **Tenant isolation:** actor, tenant, workspace and environment are established by trusted server-side identity context, never accepted solely from caller-supplied payload fields.
5. **Reproducibility:** every result is bound to immutable dataset, strategy, parameter, engine and cost-model versions.
6. **Idempotency:** every state-changing command has an idempotency key and stable command identity; retries cannot create duplicate orders, fills or ledger postings.
7. **Event provenance:** timestamps, source identity, schema version, correlation and causation identifiers are retained.
8. **Fail closed:** missing identity, stale data, invalid schema, unavailable risk service, expired approval or inconsistent ledger state blocks downstream action.
9. **Financial separation:** simulated balances and positions are isolated from customer money, broker assets, payment ledgers and corporate funds.
10. **Auditability:** state transitions and authorization decisions produce append-only evidence with redaction of secrets and unnecessary personal data.

## 2. Shared message envelope

Every command, event and decision carries this logical envelope; serialization and transport remain architecture decisions.

| Field | Requirement |
|---|---|
| `schema_version` | Explicitly versioned contract identifier |
| `message_id` | Globally unique immutable message identifier |
| `message_type` | Stable domain message name |
| `occurred_at`, `recorded_at` | UTC domain-event and receiver-recorded timestamps |
| `correlation_id`, `causation_id` | End-to-end workflow and immediate cause references |
| `tenant_ref`, `workspace_ref` | Checked against authenticated server context |
| `environment` | Explicit isolated development, test or paper-simulation scope |
| `actor_ref` | Authenticated actor/service principal |
| `idempotency_key` | Required for state-changing commands |
| `data_classification` | Classification and handling policy |
| `provenance` | Source, source-record reference and transformation lineage |

Unknown major schema versions are rejected. Caller-supplied tenant fields never replace trusted identity context. Extensions cannot weaken authorization or safety rules.

## 3. Core domain contracts

### 3.1 Instrument and market-data observation — OQ-05

A normalized instrument reference includes stable internal ID, asset class, venue/source namespace, native symbol, quote/base currency where relevant, price/quantity precision, trading-calendar reference and effective-dated mapping version.

A market-data observation includes instrument, observation type (trade/quote/bar/reference/synthetic), event and receive timestamps, source sequence when available, explicit units/currency/precision, provider/source reference, entitlement reference, dataset version and synthetic/real-data classification. Quality flags identify stale, delayed, corrected, duplicate, out-of-order, incomplete or invalid observations.

Unknown instrument mappings, invalid units, non-finite numbers, impossible timestamps, missing provenance, disallowed entitlements and conflicting duplicate sequences are rejected or quarantined. Synthetic fixtures record deterministic IDs, generator version and seed; they are never labelled as licensed/live observations.

### 3.2 Research dataset snapshot — OQ-08

A run references an immutable dataset ID/version and content digest; instrument universe and point-in-time inclusion rules; source/entitlement classification; time window, calendar/timezone and missing-data policy; corporate-action/survivorship treatment where relevant; synthetic generator/seed or licensed-source provenance; and transformation version/quality report. Missing mutable inputs invalidate reproducibility.

### 3.3 Strategy definition and version — OQ-10

A strategy version is immutable and records ID/version, author/service principal, instruments/timeframes/required fields, typed parameter schema/defaults/bounds, entry/exit/sizing logic reference, deterministic execution contract, risk assumptions, code/artifact digest, runtime compatibility, review status and change lineage. Strategy output is an **order intent**, never an executable order or risk approval. Strategy execution has no implicit network, filesystem, secret or broker access.

### 3.4 Backtest run and result — OQ-13

A request binds immutable strategy and parameter digest, dataset snapshot, engine version, calendar/timezone/session semantics, versioned fee/spread/slippage/financing/borrow/latency assumptions and deterministic seed. Results include run ID, source digests, status, event/trade counts, return/drawdown/exposure/turnover/fee metrics, formula and annualization definitions, warnings and limitations. Synthetic/incomplete data is disclosed; results are not forecasts or guarantees.

### 3.5 Independent risk decision — OQ-18

Risk independently resolves authenticated actor, tenant/account scope, positions/exposure, instrument eligibility, data freshness, policy version and limits. A decision records ID, policy version, exact order-intent digest and scope, outcome (`APPROVE_PAPER`, `REJECT`, `REVIEW_REQUIRED`), reason codes, measured inputs, issued/expiry times, one-time nonce, risk-service identity and audit reference.

Only an unexpired `APPROVE_PAPER` for the exact intent digest and scope may proceed. It cannot be reused after changes to quantity, instrument, side, account, price constraints or strategy version. Risk outage, missing state, stale data or policy ambiguity fails closed. AI and strategy code cannot create, edit, replay or override risk decisions.

### 3.6 Paper order and lifecycle — OQ-14 / OQ-15

A paper-order request references unique client order ID/idempotency key, risk decision/nonce/intent digest, instrument/side/quantity/order type/price constraints, time-in-force, simulation scenario/market snapshot, strategy/research context and correlation ID. OMS validates identity, scope, schema, risk decision, expiry and idempotency before accepting it. The only execution adapter is an isolated deterministic simulator with no broker/venue network route.

Canonical lifecycle:

`RECEIVED → VALIDATED → RISK_APPROVED → ACCEPTED → PARTIALLY_FILLED → FILLED`

Alternative paths: `REJECTED`; `CANCEL_PENDING → CANCELLED`; `EXPIRED`; or `ERROR_RECONCILIATION_REQUIRED`. Partial fills may continue or be followed by cancellation of the remainder. Illegal transitions are rejected and audited. Duplicate commands return the original outcome and cannot create a second order.

### 3.7 Paper fill, portfolio and ledger — OQ-14 / OQ-17 / OQ-19

A fill references order, instrument, side, quantity, execution price, fee components, simulated venue/scenario, event time and unique fill ID. Cumulative fills cannot exceed accepted quantity.

Portfolio is a derived projection of validated fill and ledger events, not an independently editable source of truth. It exposes valuation timestamp, price provenance, realized/unrealized calculation method, currency and stale-price warnings.

Ledger postings use balanced debit/credit entries with declared currency/precision; unique posting ID, source fill/fee reference, account scope, posting date and policy version; idempotency on source identity; immutable entries corrected through linked reversals/adjustments; and reconciliation to fill quantity, fees and simulated cash/position changes. The paper ledger is a separate synthetic namespace and cannot call or mutate ODELPay HUB, a real payment ledger, customer funding account or broker-held account.

## 4. Canonical order transition guards

| Current state | Permitted next state(s) | Required guard |
|---|---|---|
| RECEIVED | VALIDATED, REJECTED | Schema, identity and scope validation |
| VALIDATED | RISK_APPROVED, REJECTED, REVIEW_REQUIRED | Independent decision bound to exact intent |
| RISK_APPROVED | ACCEPTED, EXPIRED, REJECTED | Decision valid, one-time nonce, paper-only environment |
| ACCEPTED | PARTIALLY_FILLED, FILLED, CANCEL_PENDING, EXPIRED, ERROR_RECONCILIATION_REQUIRED | Simulated adapter event validated |
| PARTIALLY_FILLED | PARTIALLY_FILLED, FILLED, CANCEL_PENDING, EXPIRED, ERROR_RECONCILIATION_REQUIRED | Cumulative fills do not exceed order quantity |
| CANCEL_PENDING | CANCELLED, PARTIALLY_FILLED, FILLED, ERROR_RECONCILIATION_REQUIRED | Race-safe ordering of fill/cancel events |
| FILLED, CANCELLED, REJECTED, EXPIRED | — | Terminal |
| REVIEW_REQUIRED | REJECTED or a new separately approved request | No direct execution transition |
| ERROR_RECONCILIATION_REQUIRED | Explicitly authorized reconciliation resolution | No new execution until resolved |

These semantics require approval by product, architecture, independent risk and operations owners before implementation.

## 5. Error and retry semantics

| Condition | Required behavior |
|---|---|
| Missing/expired authentication | Reject before domain processing |
| Tenant/workspace mismatch | Deny and emit security audit event |
| Unknown major schema | Reject; do not guess conversion |
| Duplicate idempotency key, same payload | Return original result |
| Duplicate key, different payload | Conflict and audit |
| Stale/unentitled market data | Quarantine or block consuming action |
| Risk unavailable/decision expired | Fail closed; no OMS acceptance |
| Simulated adapter timeout | Idempotent lookup/reconciliation; never blindly resubmit |
| Duplicate/out-of-order fill | Deduplicate and reconcile discrepancies |
| Unbalanced ledger or posting conflict | Stop projection and require reconciliation |
| Cancellation/fill race | Preserve both event facts and derive valid state |

Retries are command-specific, bounded and use the same idempotency key. A timeout does not prove a command failed.

## 6. Audit and observability

Record correlation ID, actor/service, tenant/workspace/environment, command/event ID, policy/schema versions, decision reference, state transition, outcome, timestamp and reason code. Redact secrets and unnecessary personal data.

An end-to-end trace must identify the dataset and rights; strategy and parameter version; backtest run and cost assumptions; independent risk decision; OMS transitions and simulated fills; portfolio projection and balanced ledger postings; test run and cleanup evidence.

## 7. Required negative and acceptance scenarios

1. Missing identity, expired session and cross-tenant references are denied.
2. Caller-supplied tenant identity cannot override trusted authenticated scope.
3. Unknown instrument, invalid units, stale data and missing provenance are rejected/quarantined.
4. Changed order intent cannot reuse a previous risk approval.
5. Strategy/AI cannot call OMS directly or manufacture risk approval.
6. Duplicate submission with same key produces one order; same key/different payload conflicts.
7. Risk outage, stale risk state and expired decision fail closed.
8. Partial fills, overfills, duplicate fills, late fills and cancel/fill races reconcile deterministically.
9. Every ledger posting balances; duplicate source events do not double-post; correction is reversal-linked.
10. Paper simulation cannot reach broker/exchange/payment/custody/live-notification endpoints or credentials.
11. Portfolio and ledger projections reproduce from the same immutable event set.
12. Demo-data reset/remove is scoped to the isolated synthetic namespace.
13. Every run reproduces from captured data, strategy, engine, parameter, cost and seed references.
14. Audit/test artifacts contain no secrets or unnecessary personal data.

## 8. Parallel ownership boundaries

| Parallel lane | Modules | Shared contract artifact |
|---|---|---|
| Foundation | OQ-01, OQ-02, OQ-03 | Identity/tenant context, module registry, audit envelope |
| Controls | OQ-04, OQ-18 | Policy decision, jurisdiction applicability and risk authorization |
| Data | OQ-05, OQ-06 | Instrument, observation, entitlement and provenance |
| Research | OQ-07, OQ-08, OQ-10, OQ-12 | Dataset snapshot, deterministic calculations, strategy version |
| AI | OQ-09 | Typed tools, retrieval provenance and bounded research task |
| Simulation | OQ-11 (simulation only), OQ-13, OQ-14, OQ-15 | Backtest, order intent, paper order and state machine |
| Finance | OQ-17, OQ-19, OQ-20 (paper boundary only) | Fill, portfolio projection, ledger posting and reconciliation |
| External/commercial/platform | OQ-16, OQ-21, OQ-22, OQ-23, OQ-24 | Provider/legal gates, entitlements, API/tenant and commercial boundaries |

## 9. Explicitly out of scope until approval

Live order submission, broker/exchange credentials or live routing; customer deposits/withdrawals, payment execution, custody or settlement; production account creation, KYC decisions or investment advice; real market-data ingestion/redistribution without rights; selection of model, hosting, database, application framework, broker, venue, payment provider or cloud region; production deployment or claims of regulatory authorization.

## 10. Approval and status

This contract supports parallel synthetic-fixture design, test-case development and architecture review. It does not mark any OQ module Built or In Progress. Counts remain **0 built / 0 in progress / 24 remaining** until approved application functionality is implemented, merged and accepted under [MODULE_ACCEPTANCE_CRITERIA.md](../MODULE_ACCEPTANCE_CRITERIA.md).

Required reviewers: product owner; technical architect; identity/security owner; independent risk/compliance owners; quant research owner; finance/control owner; operations owner.


## 11. Machine-readable v1 contract package

The language-neutral JSON Schema, deterministic synthetic examples and standard-library conformance suite are maintained in [contracts/README.md](../../contracts/README.md). The versioned schema defines message envelopes and seven domain message families: market-data observations, immutable research datasets, paper order intents, independent risk decisions, paper-order lifecycle events, simulated fills and paper-ledger postings.

The conformance tests exercise authenticated tenant/workspace matching, synthetic provenance, paper-only environment, idempotency, exact-intent risk authorization, decision expiry and nonce replay, fill quantity bounds and balanced debit/credit totals. They are contract tests, not a full JSON Schema validation engine or production service implementation. Every production adapter must repeat authorization and safety checks server-side. The production module status remains unchanged until actual services pass the approved module acceptance criteria.
