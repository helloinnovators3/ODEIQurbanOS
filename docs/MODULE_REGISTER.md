# ODEIQurbanOS Module Register

**Inventory source:** Supplied ODEIQurbanOS Version 1.0/2.0 platform blueprints.  
**Register status:** 24 target modules transcribed; draft acceptance criteria and proposed dependencies are recorded separately; product-owner and architecture approval plus owner assignments remain pending.  
**Last reconciled:** 2026-12-24 (including merged PRs #153–#161, #163, #164, #168, #171, #172, #173 and #174; OQ-17 persistence and independent-connection concurrency coverage are merged).

## Current counts

| Metric | Count | Basis |
|---|---:|---|
| Total target modules | 24 | OQ-01 through OQ-24 in supplied blueprint; formal approval remains pending |
| Built | 0 | No module has passed its full production acceptance criteria |
| In progress | 0 | No module has completed formal acceptance to the In progress module state |
| Remaining | 24 | 24 target modules minus 0 formally Built modules |
| Blocked | 24 | All 24 formal module records remain blocked pending approved requirements, architecture, ownership and acceptance evidence |

**Status note:** All 24 modules are target-scope entries, not approved implementation completions. Non-production technical foundations now exist for identity policy, MAC demo-data state, synthetic paper-order acceptance and file-backed SQLite paper-order persistence (exact replay protection and concurrent acceptance; merged PR #154), OQ-20 paper-only settlement instruction lifecycle (merged PR #160; no real funds movement), OQ-06 market-intelligence metadata validation and file-backed SQLite registry (merged PR #158; metadata-only), deterministic paper risk policy evaluation with aggregate synthetic exposure checks, process-local serialized reservations and a file-backed SQLite reservation adapter, paper OMS lifecycle transition rules and append-only SQLite lifecycle event persistence (merged PR #156), isolated synthetic paper-ledger journal runtime with file-backed SQLite persistence (merged PR #153; connection cleanup hardening merged PR #155), synthetic paper portfolio projection and explicit-mark synthetic paper valuation, and synthetic backtesting, plus a read-only explicit-mapping portfolio-to-ledger reconciliation report ([backtesting foundation](architecture/BACKTESTING_RUNTIME_FOUNDATION.md), [paper risk policy foundation](architecture/PAPER_RISK_POLICY_RUNTIME_FOUNDATION.md), [paper order lifecycle foundation](architecture/PAPER_ORDER_LIFECYCLE_FOUNDATION.md), [paper ledger runtime foundation](architecture/PAPER_LEDGER_RUNTIME_FOUNDATION.md), [paper portfolio projection foundation](architecture/PAPER_PORTFOLIO_PROJECTION_FOUNDATION.md)); these do not satisfy complete OQ-module acceptance. OQ-17 SQLite paper-fill persistence and independent-connection concurrency regression coverage are merged in PRs #173 and #174; these technical foundations do not change the 0 Built / 0 In progress / 24 Blocked formal module counts. Draft acceptance criteria exist in [MODULE_ACCEPTANCE_CRITERIA.md](MODULE_ACCEPTANCE_CRITERIA.md); cross-module interface evidence is mapped in the [Global Ecosystem Research](architecture/GLOBAL_ECOSYSTEM_RESEARCH_AND_PARALLEL_DELIVERY.md), [Research-to-Paper-Trading Integration Contracts](architecture/RESEARCH_TO_PAPER_TRADING_CONTRACTS.md), [Identity/Tenant/Policy Contract](architecture/IDENTITY_TENANT_POLICY_CONTRACT.md), [Portfolio/Ledger/Treasury Contract](architecture/FINANCIAL_LEDGER_PORTFOLIO_RECONCILIATION_CONTRACT.md), [Research/Strategy Reproducibility Contract](architecture/RESEARCH_STRATEGY_REPRODUCIBILITY_CONTRACT.md), and the [machine-readable contract package](../contracts/README.md). The criteria, proposed dependencies, owner assignments and product baseline still require approval. Do not mark a module Built because a screen, route, scaffold or placeholder exists.

## Module inventory

| ID | Module | Scope from source blueprint | Dependencies / notes | Status | Evidence |
|---|---|---|---|---|---|
| OQ-01 | Quant Core | Tenants, workspaces, orchestration, configuration, events and module registry | Cross-cutting foundation; detailed dependencies TBD | Blocked | Version 1.0 §5 |
| OQ-02 | Identity & Access | ODEI ID, MFA, roles, permissions and API credentials | ODEI ID integration; authority model to define | Blocked | Version 1.0 §5.2 |
| OQ-03 | Quant Administration | Users, accounts, providers, policies and platform operations | OQ-01/OQ-02 likely foundations; confirm in architecture | Blocked | Version 1.0 §5.3 |
| OQ-04 | Compliance & Governance | KYC/KYB references, AML controls, jurisdiction rules and audit | Independent compliance authority and jurisdiction policies | Blocked | Version 1.0 §4 |
| OQ-05 | Market Data Engine | Real-time and historical market data | Licensed providers and specialised market-data storage | Blocked | Version 1.0 §6 |
| OQ-06 | Market Intelligence | News, economic events, sentiment and event classification | Market data and licensed sources | Blocked | Version 1.0 §6.2; [event contract foundation](architecture/MARKET_INTELLIGENCE_EVENT_CONTRACT_FOUNDATION.md) |
| OQ-07 | Technical Analysis | Indicators, chart calculations and technical signals | Market data | Blocked | Version 1.0 §4/§6; [deterministic indicator foundation](architecture/TECHNICAL_INDICATORS_RUNTIME_FOUNDATION.md) |
| OQ-08 | Quant Research Lab | Statistical analysis, experiments and mathematical models | Market data; research compute/runtime decisions | Blocked | Version 1.0 §4; [reproducible experiment manifest foundation](architecture/REPRODUCIBLE_EXPERIMENT_MANIFEST_FOUNDATION.md) |
| OQ-09 | AI Quant Engine | AI-assisted analysis, research, reporting and monitoring | Data access, model governance and independent policy controls | Blocked | Version 1.0 §4/§8 |
| OQ-10 | Strategy Studio | Visual, code-based and AI-assisted strategy creation | Identity, research/indicators and strategy validation | Blocked | Version 1.0 §4/§7 |
| OQ-11 | Algorithmic Trading Engine | Signal processing and strategy execution orchestration | Strategy, market data and independent risk authorization | Blocked | Version 1.0 §4 |
| OQ-12 | Arbitrage Engine | Cross-market price and basis opportunity monitoring | Market data and venue/provider coverage | Blocked | Version 1.0 §4 |
| OQ-13 | Backtesting Engine | Historical simulation and performance evaluation | Historical data, strategy definitions, fees and slippage | Blocked | Version 1.0 §4/§7 |
| OQ-14 | Paper Trading | Simulated orders and virtual portfolios | Backtesting/market data, simulated OMS and risk checks | Blocked | Version 1.0 §4/§7 |
| OQ-15 | Order Management System | Order lifecycle, fills, cancellations and status | Simulated lifecycle first; execution boundary to define | Blocked | Version 1.0 §4/§8 |
| OQ-16 | Exchange & Broker Gateway | Provider adapters and execution connectivity | Provider approval, licensing, credentials and sandbox | Blocked | Version 1.0 §4/§8 |
| OQ-17 | Portfolio Management | Allocation, valuation, exposure and attribution | Accounts, positions, pricing and ledger | Blocked | Version 1.0 §4 |
| OQ-18 | Risk Management Engine | Pre/post-trade limits, kill switches and monitoring | Independent authority; must gate every order lifecycle | Blocked | Version 1.0 §4/§8 |
| OQ-19 | Quant Ledger | Double-entry trading accounting and reconciliation | Orders, fills, positions and financial boundaries | Blocked | Version 1.0 §2/§4 |
| OQ-20 | Treasury & Settlement | Cash tracking, settlement and approved funding workflows | ODELPay HUB only through approved arrangements; paper-only settlement instruction lifecycle foundation in PR #160 | Blocked | Version 1.0 §2/§4 |
| OQ-21 | Strategy Marketplace | Approved strategy discovery, licensing and distribution | Strategy approval, commercial and legal controls | Blocked | Version 1.0 §4 |
| OQ-22 | Developer Platform | REST, WebSocket, SDKs, webhooks and sandbox | API security, tenant scopes and versioning | Blocked | Version 1.0 §4/§17 |
| OQ-23 | Subscription & Billing | Plans, invoices, metering and commercial services | Approved commercial model and payment boundary | Blocked | Version 1.0 §4/§15 |
| OQ-24 | Institutional & White Label | Enterprise workspaces, mandates and partner deployment | Tenant isolation, governance and partner controls | Blocked | Version 1.0 §4 |

## Cross-cutting capabilities (not additional OQ module IDs)

- Master Admin Console (MAC): platform configuration control plane, secret references, environment-variable registry, deployment/environment sync, module registry, privileged administration and demo-data lifecycle.
- Master Admin Dashboard (MAD): operational status, module counts, completion percentage, health, environment sync, demo-data state, incidents and evidence.
- Notifications, observability, customer support, security, data governance and multilingual capabilities.
- Autonomous test orchestration and evidence publication.

MAC and MAD are mandatory Version 2.0 platform-wide capabilities. They do not change the 24-module OQ-01–OQ-24 accounting baseline.

## Status rules

- **Not started:** approved module scope exists but implementation has not begun.
- **In progress:** implementation is actively underway against approved scope.
- **Built:** merged to `main` and all required module acceptance tests pass with evidence.
- **Blocked:** a named decision, approval or dependency prevents safe implementation.
- **Deferred:** explicitly postponed by a recorded product decision.

Update this register and [ROADMAP.md](../ROADMAP.md) together. The detailed acceptance criteria and proposed dependency graph are decomposed in [MODULE_ACCEPTANCE_CRITERIA.md](MODULE_ACCEPTANCE_CRITERIA.md); product-owner, architecture and control-owner review, owner assignment and approval remain required before module delivery.


## Verified technical foundations that do not change module status

- **OQ-17:** synthetic position projection/valuation, explicit portfolio reconciliation snapshot adapters and file-backed SQLite persistence for scoped synthetic fills are merged (PR #173). PR #174 adds concurrent replay regression coverage and passed Python runtime and documentation/frontend E2E checks. This is not a production portfolio service.
- **OQ-19:** synthetic journal/trial-balance projection, explicit ledger snapshot adapter and paper-only reconciliation break disposition state machine are present; no durable production accounting service is accepted.
- **OQ-21:** workspace-only paper strategy listing manifest and review lifecycle foundation is under PR #131; it does not provide public distribution, commercial marketplace or execution.


Additional OQ-23 evidence: a versioned subscription entitlement decision schema, synthetic fixtures and fail-closed conformance tests are documented in [Subscription Entitlement Contract Foundation](architecture/SUBSCRIPTION_ENTITLEMENT_CONTRACT_FOUNDATION.md). This is a contract foundation only; the OQ-23 module remains unbuilt under the formal acceptance register.


Additional OQ-01 evidence: the tenant/workspace lifecycle event schema, synthetic fixtures and conformance tests are documented in [Tenant and Workspace Lifecycle Contract Foundation](architecture/TENANT_WORKSPACE_LIFECYCLE_CONTRACT_FOUNDATION.md). This does not change the formal module status.


Additional OQ-01 runtime evidence: the non-production tenant/workspace registry applies lifecycle transitions, tenant/workspace scope checks, scoped idempotency, optimistic concurrency, independent approval callbacks and audit-before-mutation. See [Tenant/Workspace Registry Runtime Foundation](architecture/TENANT_WORKSPACE_REGISTRY_RUNTIME_FOUNDATION.md). It is process-local/in-memory and does not change formal module counts.


Additional OQ-23 runtime evidence: a pure subscription entitlement evaluator validates tenant/workspace scope, subscription eligibility, feature/geography permissions, effective dates and quota usage against the versioned contract. It does not provide billing, payment processing, durable metering or atomic quota reservations. See [Subscription Entitlement Evaluator Foundation](architecture/SUBSCRIPTION_ENTITLEMENT_EVALUATOR_FOUNDATION.md); formal module counts remain unchanged.


Additional OQ-05 technical evidence: a deterministic market-data entitlement evaluator now consumes the v1 rights-decision contract and checks exact provider/agreement/dataset/venue/subject/use scope, trusted tenant/workspace, geography and effective dates. It does not validate underlying provider contracts, grant rights or meter usage. See [Market Data Entitlement Evaluator Foundation](architecture/MARKET_DATA_ENTITLEMENT_EVALUATOR_FOUNDATION.md). Formal module counts remain unchanged.


**OQ-06 technical evidence:** A versioned market-intelligence event contract, synthetic fixture and deterministic validator now bind event metadata to trusted tenant/workspace context, source-record provenance, a content digest and a source-rights reference. The validator checks event category, timestamp ordering, impact/sentiment enums, instrument/geography scope, permitted uses and retention metadata. It does not ingest full articles, prove contractual rights or change OQ-06's formal Blocked status.


**OQ-07 technical evidence:** Pure research-only SMA, EMA and Wilder RSI calculations now consume strictly ordered, completed Decimal bars and reject bars after the decision cutoff. Warm-up periods are explicit. The runtime has no data-provider integration or execution authority and does not change OQ-07's formal Blocked status.


**OQ-08 technical evidence:** The research-only experiment manifest validator binds exact dataset/strategy digests, rights-decision reference, engine version, full source commit, canonical parameter digest, random seed, environment and timestamps. A file-backed SQLite registry now adds atomic tenant/workspace-scoped persistence, unique experiment/run references, exact-replay idempotency, immutable conflict rejection and scope-bound reads. It does not execute experiments, authenticate callers, verify licences, or authorize orders; deployment durability and operations remain incomplete. Formal OQ-08 status remains Blocked.


**OQ-18 SQLite reservation evidence:** [SQLite paper exposure reservation foundation](architecture/SQLITE_PAPER_EXPOSURE_RESERVATIONS.md) adds transactional file-backed reservation persistence, scoped uniqueness/idempotency, expiry, release and concurrent-connection limit enforcement. The caller-supplied baseline exposure and trusted scope still require authoritative authenticated upstream services; SQLite is not distributed HA or live authorization. OQ-18 remains Blocked and module counts remain 0/0/24.


**OQ-19 persistence evidence:** [SQLite Paper Ledger Foundation](architecture/SQLITE_PAPER_LEDGER_FOUNDATION.md) documents a file-backed, transactional paper-only journal adapter with restart-safe projection and scoped uniqueness. This is a technical foundation, not production ledger completion; formal module counts are unchanged.


**OQ-06 SQLite registry evidence (merged PR #158):** The file-backed metadata registry applies tenant/workspace-scoped uniqueness to event and source-record identities, exact idempotent replay, changed-payload conflict detection, restart-safe reads and bounded listing. It stores validated metadata and provenance references only; it does not ingest article bodies, verify provider contracts or grant data rights. See [OQ-06 registry implementation](../src/odeiqurbanos/intelligence/sqlite_registry.py) and its architecture record.

**OQ-20 paper settlement lifecycle evidence (merged PR #160):** A deterministic paper-simulation-only state machine models draft, validation, independent approval, submission, settlement confirmation, failure and pre-submission cancellation. It enforces scoped identity fields, canonical positive decimal amounts, currency/date validation, optimistic version checks, unique event references and evidence-reference requirements. Evidence references are caller-supplied and not authenticated by this component. It does not transfer funds/assets, connect to payment rails, brokers, clearing or custody, or provide durable settlement operations. See [Paper Settlement Instruction Lifecycle Foundation](architecture/PAPER_SETTLEMENT_INSTRUCTION_LIFECYCLE_FOUNDATION.md). These are technical foundations only; formal OQ module status and acceptance counts remain unchanged.


**OQ-20 SQLite persistence evidence (merged PR #163):** A file-backed SQLite adapter adds transactional, tenant/workspace/account-scoped settlement instruction and append-only event persistence, exact create/transition replay, changed-payload rejection, optimistic version checks, restart-safe reads and bounded event listing. It is paper-simulation-only; external evidence and approver identifiers are recorded but not authenticated. It does not move funds/assets or integrate with payment, broker, clearing or custody infrastructure. See [SQLite Paper Settlement Store Foundation](architecture/SQLITE_PAPER_SETTLEMENT_STORE_FOUNDATION.md). Formal OQ-20 status remains Blocked.


**OQ-02 durable nonce evidence (merged PR #171):** A file-backed SQLite implementation of the authorization `NonceStore` protocol atomically consumes nonce digests across concurrent connections, persists replay markers across restarts and supports explicit expiry cleanup. **Durable session revocation foundation (merged PR #184):** adds file-backed, tenant/workspace-scoped SHA-256 session revocation markers, exact idempotent replay, cross-connection serialization and expiry cleanup. Neither component authenticates identities, verifies signed decisions, invalidates external identity-provider tokens or makes audit evidence tamper-evident. OQ-02 remains Blocked.

**OQ-17 portfolio persistence status:** PRs #173 and #174 are merged. PR #178 adds a fail-closed 10,000-fill projection limit. OQ-17 remains Blocked pending full module acceptance.


## 2026-12-24 SQLite reliability delivery updates

- **Merged PR #188 (OQ-18):** Reservation release replay is exact: the original release reference is idempotent; a changed release reference is rejected. SQLite busy-timeout validation rejects booleans, non-finite and non-positive values.
- **Merged PR #190 (OQ-15):** SQLite OMS lifecycle storage now requires a finite, positive, non-boolean busy timeout.
- **Merged PR #191 (OQ-18):** Exact reserve-command replay preserves original decision evidence while returning the current durable lifecycle status after expiry or release. A new reservation with an expired timestamp remains invalid.
- **Merged PR #193 (OQ-03/MAC, OQ-14, OQ-19):** SQLite demo-data metadata, paper-order acceptance and paper-ledger stores now reject boolean, non-finite and non-positive timeout configuration, with regression tests.
- These changes harden local persistence adapters only. They do not authenticate actors, provide distributed HA, enable live execution or complete any formal module acceptance. Formal status remains 0 production-complete / 0 formally in progress / 24 remaining or blocked.


**OQ-02 authorization/revocation integration review:** The active review branch wires the durable SQLite session-revocation protocol into audited authorization. If both the store and session ID are supplied, every invocation checks the exact tenant/workspace scope before evaluating the policy permit; revoked sessions and store failures fail closed and are audited. The branch includes active/revoked/store-failure/incomplete-integration regression cases. This is not yet merged, does not authenticate sessions or prove every protected route is wired, and does not change formal module status.
