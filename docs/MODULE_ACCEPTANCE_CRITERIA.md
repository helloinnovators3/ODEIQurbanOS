# ODEIQurbanOS — Draft Module Acceptance Criteria

**Status:** Engineering decomposition draft; product-owner and architecture approval pending.  
**Source:** ODEIQurbanOS platform blueprints, Versions 1.0 and 2.0.  
**Baseline:** 24 modules (OQ-01–OQ-24).  
**Implementation status:** No module is verified as built or in progress.

This document translates the supplied module descriptions into testable delivery gates. It is not an approval record, implementation claim, final dependency graph, or permission to enable live-money execution. Dependencies below are proposed engineering prerequisites inferred from the responsibilities in the source blueprints and must be confirmed during architecture review. Module owners remain TBD until assigned by the product owner.

## Shared acceptance rules

Every module must have:
- Approved requirements and scope, a named accountable owner, and an approved dependency list.
- Tenant/environment-aware authorization and data isolation where applicable.
- Input validation, safe failure behavior, observability and audit events appropriate to its risk.
- Unit, integration, negative/authorization and security tests; load/resilience tests where relevant.
- Versioned interfaces and documented operational behavior.
- Reproducible evidence linked to the exact source revision and test run.

A module is **Built** only when its approved scope is implemented, merged to `main`, all required acceptance tests pass, security and operational evidence is available, and the module register is updated. A UI, route, scaffold, mock, or design alone is not sufficient.

## Module acceptance matrix

| ID | Module | Draft prerequisite dependencies | Draft acceptance criteria |
|---|---|---|---|
| OQ-01 | Quant Core | Approved architecture | Tenant/workspace lifecycle is isolated; module registry enforces unique IDs and declared states; configuration is environment-scoped and versioned; events are traceable and idempotent; health and audit data are queryable; failure recovery and tenant-boundary tests pass. |
| OQ-02 | Identity & Access | ODEI ID integration contract; OQ-01 tenant model | Authentication delegates to the approved ODEI ID boundary; MFA/session lifecycle is enforced; RBAC and ABAC decisions are server-side; privileged actions and API credentials are scoped, revocable and audited; cross-tenant authorization tests pass. |
| OQ-03 | Quant Administration | OQ-01, OQ-02 | Authorized administrators can manage users, accounts, provider metadata, policies and approvals; every privileged mutation records actor, scope, timestamp and outcome; separation of duties and unauthorized-action tests pass. |
| OQ-04 | Compliance & Governance | OQ-01, OQ-02; approved jurisdiction rules | Customer eligibility and KYC/KYB references are evaluated against approved policies; AML and jurisdiction restrictions produce explainable allow/deny/escalate outcomes; policy versions and evidence are retained; restricted users cannot bypass controls; legal rules are reviewed by qualified authorities. |
| OQ-05 | Market Data Engine | OQ-01; licensed provider contracts; storage architecture decision | Provider adapters normalize approved instruments and feeds; timestamps, units and provenance are preserved; stale, missing, duplicated and out-of-order data are detected; historical retrieval is reproducible; data entitlements and provider failure tests pass. |
| OQ-06 | Market Intelligence | OQ-05; licensed news/economic data sources | News and economic events retain source, timestamp and licensing metadata; event classifications are versioned; sentiment/classification uncertainty is exposed; duplicate and delayed events are handled; unlicensed data is not ingested or redistributed. |
| OQ-07 | Technical Analysis | OQ-05 | Indicator calculations are deterministic against reference vectors; missing/stale input behavior is explicit; time windows and timezone semantics are tested; look-ahead bias is prevented; formula/version provenance is recorded. |
| OQ-08 | Quant Research Lab | OQ-01, OQ-05, OQ-07 | Research runs capture dataset, code, parameters and environment versions; experiments can be reproduced; statistical outputs include assumptions and limitations; compute/resource isolation and data access controls pass. |
| OQ-09 | AI Quant Engine | OQ-01, OQ-05, OQ-06, OQ-08; approved model governance | AI outputs identify model/version and supporting evidence; evaluations cover accuracy, hallucination, drift and reliability; sensitive data is protected; AI cannot authorize orders or override risk/compliance/permissions; unsafe or unsupported outputs are handled safely. Implement the lifecycle, autonomy levels, typed tool registry, multi-agent delegation limits, retrieval/memory boundaries, observability and release gates in [AI Agent Operational Contract](AI_AGENT_OPERATIONAL_CONTRACT.md); implementation and approval remain blocked. |
| OQ-10 | Strategy Studio | OQ-02, OQ-07, OQ-08, OQ-09 | Strategies can be created, validated, versioned and retrieved; code execution is sandboxed with resource and network limits; inputs/outputs and parameter schemas are validated; strategy versions are immutable and reproducible; unsafe execution paths are denied. |
| OQ-11 | Algorithmic Trading Engine | OQ-05, OQ-10, OQ-15, OQ-18 | Signals are deterministic for the same inputs; duplicate events do not create duplicate intents; every order intent obtains independent risk authorization; kill-switch and stale-data controls stop new execution; live routing remains disabled until separate release approval. |
| OQ-12 | Arbitrage Engine | OQ-05, OQ-07, OQ-18 | Cross-market opportunities use synchronized, sufficiently fresh prices; fees, spreads, slippage, latency and venue constraints are included; uncertainty and stale-data conditions suppress opportunities; alerts are auditable; no execution occurs without OQ-18 authorization and separately approved routing. |
| OQ-13 | Backtesting Engine | OQ-05, OQ-07, OQ-10 | Backtests are deterministic and reproducible; fees, slippage and realistic execution assumptions are configurable and disclosed; look-ahead/survivorship bias checks exist; performance metrics include drawdown and risk-adjusted measures; results link to immutable strategy and dataset versions. |
| OQ-14 | Paper Trading | OQ-05, OQ-10, OQ-13, OQ-15, OQ-18 | Simulated orders traverse a realistic lifecycle with deterministic fills/fees; virtual balances and positions reconcile; risk controls are applied; no broker, payment, custody or live-money side effect is possible; resettable synthetic test scenarios pass. |
| OQ-15 | Order Management System | OQ-01, OQ-02, OQ-18 | Order state transitions are validated and auditable; idempotency prevents duplicate submission; partial fills, rejects, cancellations, timeouts and late confirmations are handled; reconciliation detects inconsistent states; live order submission is gated by independent authorization. |
| OQ-16 | Exchange & Broker Gateway | OQ-02, OQ-04, OQ-15, OQ-18; provider/legal approval | Adapters use approved provider contracts and sandbox credentials; secrets are held in a secret manager; provider failures, timeouts, duplicate callbacks and rate limits are handled safely; live capability is disabled by default and cannot activate without documented legal, provider, risk and operational approval. |
| OQ-17 | Portfolio Management | OQ-05, OQ-15, OQ-19 | Positions, valuations, exposures and attribution reconcile to authoritative order/fill/ledger records; valuation timestamps and stale prices are visible; tenant/account boundaries are enforced; portfolio calculations are reproducible. |
| OQ-18 | Risk Management Engine | OQ-01, OQ-02, OQ-05; independent governance approval | Pre-trade and post-trade rules execute independently of strategies and AI; limits, exposure, stale data and emergency stop are enforced; denials cannot be overridden by strategy code; every decision is traceable; fail-closed behavior and kill-switch tests pass. |
| OQ-19 | Quant Ledger | OQ-01, OQ-15; approved accounting model | Every posting is balanced double-entry; entries are immutable or corrected through auditable reversals; fees, fills, positions and reconciliation are traceable; idempotency prevents duplicate postings; customer, broker-held and corporate funds remain separate. |
| OQ-20 | Treasury & Settlement | OQ-04, OQ-19; ODELPay HUB approved integration | Cash and settlement states reconcile with approved external references; funding and settlement workflows require authorization and idempotency; ODELPay HUB remains the payment/wallet authority; successful payment is not treated as proof of broker credit; financial boundaries are tested. |
| OQ-21 | Strategy Marketplace | OQ-04, OQ-10, OQ-19, OQ-23 | Only reviewed strategies can be published; version, author, permissions, licensing and disclosures are visible; entitlements and revocations are enforced; commercial and jurisdiction restrictions are tested; marketplace activity is auditable. |
| OQ-22 | Developer Platform | OQ-01, OQ-02, OQ-04 | APIs are versioned and documented; scopes, tenant boundaries, validation, rate limits and idempotency are enforced; webhooks are signed, timestamped, retryable and replay-safe; SDK examples match contract tests; secrets never appear in logs. |
| OQ-23 | Subscription & Billing | OQ-01, OQ-02, OQ-20; approved commercial model | Plans, metering, invoices and entitlements reconcile; billing events are idempotent; refunds/adjustments are auditable; payment integration uses approved boundaries; billing records never mutate trading balances or the Quant Ledger improperly. |
| OQ-24 | Institutional & White Label | OQ-01, OQ-02, OQ-03, OQ-04, OQ-17, OQ-18 | Institutional tenants, mandates, roles and delegated approvals are isolated; white-label configuration cannot cross tenant boundaries; institutional risk/compliance policies are enforced; audit/export and partner acceptance tests pass. |

## Cross-cutting MAC and MAD acceptance

MAC and MAD are mandatory platform-wide capabilities, not additional OQ module IDs.

- **MAC:** server-authorized privileged configuration; ODEI ID/MFA integration; RBAC/ABAC and separation of duties; secret references only; environment-variable inventory and reviewed Vercel mappings; all seven demo-data lifecycle controls; immutable administrative audit trail.
- **MAD:** derived module totals and completion percentage; per-module owner/status/dependencies/health/test evidence; environment synchronization, demo-data state, incidents and release readiness; no manually fabricated status totals.
- **Autonomous test orchestration:** deterministic synthetic seed → test → verify → report → cleanup; isolated side effects; evidence publication; cleanup proof; never route to live-money execution by default.

## Proposed delivery order (requires architecture approval)

1. Platform and security foundations: OQ-01, OQ-02, OQ-03, OQ-04, MAC/MAD authority and audit.
2. Data and research: OQ-05, OQ-06, OQ-07, OQ-08, OQ-09.
3. Strategy and simulation: OQ-10, OQ-13, OQ-14, with OQ-18 and OQ-19 foundations established before order lifecycle integration.
4. Controlled order and portfolio simulation: OQ-15, OQ-17, OQ-18, OQ-19, OQ-11, OQ-12.
5. External and commercial integrations: OQ-16, OQ-20, OQ-21, OQ-22, OQ-23, OQ-24 after separate approvals.

The proposed prerequisite graph is checked for unknown references, self-dependencies and cycles. The OQ-01/OQ-02 circular prerequisite was removed from this draft by treating Quant Core's tenant/workspace foundation as a prerequisite to Identity & Access. The complete graph and sequence still require architecture approval before implementation.

## Approval checklist

- [ ] Product owner approves scope and requirement traceability for all 24 modules.
- [ ] Technical architect approves dependencies, interfaces and delivery sequence.
- [ ] Security owner approves threat model, tenant isolation and privileged-access controls.
- [ ] Independent risk/compliance owners approve their authority and non-override boundaries.
- [ ] Legal/compliance review approves jurisdiction-specific constraints and external integrations.
- [ ] Module owners are assigned and detailed test plans are linked.


## Automated document-integrity checks

The repository test suite validates that this matrix contains each module ID OQ-01 through OQ-24 exactly once, that module names match the complete architecture inventory, and that every row has explicit draft dependencies and substantive acceptance criteria. It also guards the shared Built definition and cross-cutting MAC/MAD acceptance section. These checks prevent documentation drift; they do not imply product approval or implementation completion.


## Cross-module research-to-paper-trading contract

The architecture-neutral [Research-to-Paper-Trading Integration Contracts](architecture/RESEARCH_TO_PAPER_TRADING_CONTRACTS.md) now defines shared message provenance, trusted tenant/workspace context, market-data observations, immutable dataset snapshots, strategy versions, reproducible backtest inputs, independent risk decisions, paper-only order lifecycle, fill/portfolio/ledger boundaries, idempotency, failure semantics and negative acceptance scenarios.

| Contract area | Related modules | Acceptance evidence to produce |
|---|---|---|
| Identity, tenant and audit envelope | OQ-01, OQ-02, OQ-03 | Cross-tenant denial, authenticated context, correlation and immutable audit tests |
| Instrument, observations and dataset provenance | OQ-05, OQ-06, OQ-07, OQ-08 | Deterministic fixtures, entitlement labels, stale/duplicate/out-of-order and point-in-time tests |
| Strategy, AI and reproducible research | OQ-08, OQ-09, OQ-10, OQ-12, OQ-13 | Immutable versions, sandbox limits, deterministic results and no-look-ahead evidence |
| Independent authorization and order lifecycle | OQ-04, OQ-11, OQ-15, OQ-18 | Exact-intent risk binding, fail-closed decisions, idempotency and state-transition tests |
| Paper fills, portfolio and accounting | OQ-14, OQ-17, OQ-19, OQ-20 | Isolated simulated fills, balanced postings, replay/reconciliation and no real-funds side effects |
| External, commercial and platform boundaries | OQ-16, OQ-21, OQ-22, OQ-23, OQ-24 | Provider/legal approval records, tenant-scoped API tests and entitlement/payment-boundary tests |

This cross-module contract is a draft engineering interface, not a signed architecture decision or application implementation. Product, architecture, security, independent risk/compliance, finance and operations owners must approve the contract before production integration. The module counts and statuses are unchanged.


## MAC, MAD, demo-data and environment operations contract

The [MAC, MAD, Demo-Data and Environment Operations Contract](architecture/MAC_MAD_DEMO_DATA_OPERATIONS_CONTRACT.md) decomposes Version 2.0 cross-cutting requirements into server-side privileged access, dual approval, the seven distinct demo-data actions, metadata-only environment-variable inventory, secret-manager/KMS boundaries, conditional Vercel synchronization, evidence-derived MAD accounting and isolated autonomous test orchestration. Its negative tests cover cross-tenant/environment access, approval replay, secret leakage, production-target denial, demo cleanup and stale evidence.

This remains an architecture-neutral draft. It does not mean MAC/MAD, demo-data lifecycle, secrets synchronization or autonomous orchestration are implemented. Product, security, operations, finance, risk and compliance approvals remain required.


## Machine-readable research-to-paper-trading conformance

The [machine-readable contract package](../contracts/README.md) provides the versioned JSON Schema, seven deterministic synthetic message fixtures and a standard-library conformance suite. Acceptance evidence for the first research-to-paper-trading vertical slice must include schema-reference integrity, trusted tenant/workspace context, paper-only environment, synthetic provenance, idempotent commands, exact-intent and unexpired independent risk authorization, nonce replay denial, fill bounds and balanced paper-ledger postings. These tests are contract conformance evidence only; they do not establish that production services exist or satisfy module acceptance.


## Identity, tenant and policy decision conformance

The [Identity, Tenant and Policy Decision Contract](architecture/IDENTITY_TENANT_POLICY_CONTRACT.md) and its [machine-readable schema and fixtures](../contracts/README.md) define authenticated actor context, server-resolved tenant/workspace membership, authorization request, exact-scope policy decision, independent approval and redacted audit event. Required negative evidence includes invalid/expired/revoked/wrong-audience sessions, tenant/workspace spoofing, high-risk MFA failure, policy outage/deny/expiry, parameter mutation, nonce replay, requester self-approval, delegation escalation and secret leakage. This contract does not itself implement authentication or authorization services.


## Portfolio, Quant Ledger and Treasury conformance

The [financial separation contract](architecture/FINANCIAL_LEDGER_PORTFOLIO_RECONCILIATION_CONTRACT.md) and [machine-readable financial-control package](../contracts/README.md) define derived portfolio projections, immutable balanced journals, idempotent source-event posting, linked reversals, reconciliation breaks and simulated settlement references. Acceptance evidence must cover tenant/account/domain isolation, decimal precision, per-currency balancing, stale valuation, material-break resolution evidence, counterparty settlement confirmation and no ODELPay HUB/customer/broker/corporate-ledger side effects. These are contract tests, not production finance services.


## Research, strategy and backtest reproducibility

The [research and strategy contract](architecture/RESEARCH_STRATEGY_REPRODUCIBILITY_CONTRACT.md) and [machine-readable package](../contracts/README.md) define versioned indicators, immutable strategy artifacts and parameters, no-lookahead signal provenance, bounded AI research outputs, reproducible backtest inputs and non-executable arbitrage estimates. Acceptance evidence must cover warm-up/completed-bar semantics, future-event leakage, sandbox network/filesystem/secret/broker denial, model/prompt provenance, cost-model and seed capture, deterministic replay, stale quote and entitlement denial, and positive net edge after costs. These contract tests do not implement a production research or execution engine.
