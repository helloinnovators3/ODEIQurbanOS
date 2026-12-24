# ODEIQurbanOS — Complete Visual Architecture and Project Map

**Product owner:** Open Innovations Platforms and Technologies (OIPTECH)  
**Ecosystem:** ODEI Multi-Ecosystem  
**Repository:** [ODEIQurbanOS](https://github.com/helloinnovators3/ODEIQurbanOS)  
**Product baseline:** Supplied Version 1.0 blueprint plus mandatory Version 2.0 enhancements  
**Document purpose:** Comprehensive, navigable target-state visual architecture and implementation map  
**Status:** Target architecture and requirements; not evidence of implemented application functionality  
**Last reconciled against repository:** 2026-12-24

> **Important status statement:** The repository currently documents 24 target modules. The verified application-module count is 0 built, 0 in progress and 24 remaining/blocked. MAC, MAD, environment synchronization and autonomous application-test orchestration remain requirements, not implemented product capabilities. Demo-data lifecycle has a development/test metadata state machine and a proposed durable SQLite adapter (PR #179), but no production MAC UI, fixture loader or verified cleanup worker. This document must never be interpreted as proof of deployment or completed functionality.

## 0. Latest implementation reconciliation — 24 December 2026

The repository now contains additional non-production foundations for synthetic paper portfolio projection and explicit-mark valuation, including strict input validation, plus a read-only paper trial-balance projection scoped to one tenant, workspace, paper account and currency. The global ecosystem research addendum has also been refreshed with 2026 CCAF/IIF AI adoption research, ESMA algorithmic-trading supervision, DORA/EBA third-party risk and Uganda CMA licensing context.

These remain technical foundations only. They do not change the formal module count: 0 production-complete modules, 0 formally in-progress modules and 24 remaining/blocked pending approved requirements, architecture, ownership and acceptance evidence. The in-memory trial balance is not a durable accounting service and does not infer normal account balances.

## 1. Project at a glance

ODEIQurbanOS is an AI-powered quantitative finance, algorithmic trading, market intelligence and portfolio technology platform. It is not simply a trading bot. It separates market data, research, strategy development, simulation, AI intelligence, independent risk authorization, order management, execution, accounting, compliance and commercial services.

The intended platform serves individual and professional traders, quantitative analysts and researchers, developers, institutional investors, asset managers and funds, financial institutions, brokers and exchanges, universities and enterprise clients.

### Current module accounting

| Measure | Current value | Meaning |
|---|---:|---|
| Target modules | 24 | OQ-01 through OQ-24 in the supplied blueprint |
| Verified built | 0 | No application module implementation verified |
| In progress | 0 | No application module implementation verified in progress |
| Remaining | 24 | Target modules not yet verified built |
| Blocked | 24 | Pending approved requirements, architecture and ownership |

A screen, placeholder, route, scaffold or documentation entry is not implementation evidence. A module is Built only when working functionality is merged and its required acceptance criteria pass with evidence.

## 2. Complete platform architecture — all layers and boundaries

The Mermaid diagram below is the primary whole-platform view. It includes users and workspaces, the MAC/MAD administration layer, all 24 OQ modules, cross-cutting controls, ecosystem integrations, engineering delivery and the separately gated live-execution boundary.

```mermaid
flowchart TB
    OWNER["OIPTECH — Product ownership, strategy and organisational oversight"]
    ECO["ODEI Multi-Ecosystem — Shared identity, governance, infrastructure and interoperability"]

    subgraph USERS["USER EXPERIENCE AND WORKSPACES"]
      U1["Personal Trader"]
      U2["Professional Trader"]
      U3["Quant Researcher"]
      U4["Strategy Developer"]
      U5["Institutional / Enterprise"]
      U6["Compliance and Risk Operators"]
      UI["ODEIQurbanOS Web / Mobile Experience<br/>Overview · Markets · AI Quant · Research Lab<br/>Strategy Studio · Trading Bots · Backtesting<br/>Portfolio · Risk Centre · Orders & Execution<br/>Marketplace · Developer Hub · Institutional<br/>Reports · Settings"]
      U1 --> UI
      U2 --> UI
      U3 --> UI
      U4 --> UI
      U5 --> UI
      U6 --> UI
    end

    subgraph ADMIN["VERSION 2.0 — PLATFORM ADMINISTRATION"]
      MAC["MASTER ADMIN CONSOLE (MAC)<br/>Policy-controlled configuration control plane<br/>Privileged access · Policies · Feature flags<br/>Module registry · Environment registry"]
      MAD["MASTER ADMIN DASHBOARD (MAD)<br/>Module counts · Completion · Health<br/>Dependencies · Incidents · Evidence<br/>Environment and demo-data status"]
      ENV["Environment and Secret Governance<br/>Variable catalogue · Secret/KMS references<br/>Vercel Development / Preview mappings<br/>Sync · Drift detection · Recovery · Audit"]
      DEMO["MAC DEMO-DATA MANAGER<br/>Turn ON · Turn OFF · Hide · Show<br/>Seed · Reset · Remove"]
      TEST["AUTONOMOUS TEST ORCHESTRATOR<br/>Seed → Test → Verify → Report → Cleanup"]
      MAC --> ENV
      MAC --> DEMO
      MAC --> MAD
      DEMO --> TEST
      TEST --> MAD
    end

    subgraph D1["DIVISION 1 — CORE, IDENTITY AND GOVERNANCE"]
      OQ1["OQ-01 Quant Core<br/>Tenants · Workspaces · Orchestration · Configuration · Events · Module registry"]
      OQ2["OQ-02 Identity & Access<br/>ODEI ID · MFA · Roles · Permissions · API credentials"]
      OQ3["OQ-03 Quant Administration<br/>Users · Accounts · Providers · Policies · Platform operations"]
      OQ4["OQ-04 Compliance & Governance<br/>KYC/KYB references · AML · Jurisdiction rules · Audit"]
      OQ1 --> OQ2
      OQ1 --> OQ3
      OQ2 --> OQ4
      OQ3 --> OQ4
    end

    subgraph D2["DIVISION 2 — MARKET DATA AND INTELLIGENCE"]
      OQ5["OQ-05 Market Data Engine<br/>Real-time and historical market data"]
      OQ6["OQ-06 Market Intelligence<br/>News · Economic events · Sentiment · Classification"]
      OQ7["OQ-07 Technical Analysis<br/>Indicators · Chart calculations · Technical signals"]
      OQ8["OQ-08 Quant Research Lab<br/>Statistics · Experiments · Mathematical models"]
      OQ9["OQ-09 AI Quant Engine<br/>AI-assisted analysis · Research · Reporting · Monitoring"]
      OQ5 --> OQ6
      OQ5 --> OQ7
      OQ5 --> OQ8
      OQ6 --> OQ9
      OQ7 --> OQ9
      OQ8 --> OQ9
    end

    subgraph D3["DIVISION 3 — STRATEGY AND ALGORITHMIC SYSTEMS"]
      OQ10["OQ-10 Strategy Studio<br/>Visual · Code-based · AI-assisted strategy creation"]
      OQ11["OQ-11 Algorithmic Trading Engine<br/>Signal processing · Strategy execution orchestration"]
      OQ12["OQ-12 Arbitrage Engine<br/>Cross-market price and basis opportunities"]
      OQ10 --> OQ11
      OQ5 --> OQ12
      OQ11 --> OQ12
    end

    subgraph D4["DIVISION 4 — SIMULATION AND EXECUTION LIFECYCLE"]
      OQ13["OQ-13 Backtesting Engine<br/>Historical simulation · Fees · Slippage · Performance"]
      OQ14["OQ-14 Paper Trading<br/>Simulated orders · Virtual portfolios"]
      OQ15["OQ-15 Order Management System<br/>Order lifecycle · Fills · Cancellations · Status"]
      OQ16["OQ-16 Exchange & Broker Gateway<br/>Provider adapters · Execution connectivity"]
      OQ10 --> OQ13
      OQ5 --> OQ13
      OQ13 --> OQ14
      OQ14 --> OQ15
      OQ15 --> OQ16
    end

    subgraph D5["DIVISION 5 — PORTFOLIO, RISK AND FINANCIAL CONTROL"]
      OQ17["OQ-17 Portfolio Management<br/>Allocation · Valuation · Exposure · Attribution"]
      OQ18["OQ-18 Risk Management Engine<br/>Independent pre/post-trade limits · Kill switches · Monitoring"]
      OQ19["OQ-19 Quant Ledger<br/>Double-entry accounting · Positions · Fees · Reconciliation"]
      OQ20["OQ-20 Treasury & Settlement<br/>Cash tracking · Settlement · Approved funding workflows"]
      OQ15 --> OQ17
      OQ15 --> OQ18
      OQ18 --> OQ19
      OQ17 --> OQ19
      OQ19 --> OQ20
    end

    subgraph D6["DIVISION 6 — MARKETPLACE, DEVELOPER AND ENTERPRISE"]
      OQ21["OQ-21 Strategy Marketplace<br/>Approved discovery · Licensing · Distribution"]
      OQ22["OQ-22 Developer Platform<br/>REST · WebSocket · SDKs · Webhooks · Sandbox"]
      OQ23["OQ-23 Subscription & Billing<br/>Plans · Invoices · Metering · Commercial services"]
      OQ24["OQ-24 Institutional & White Label<br/>Enterprise workspaces · Mandates · Partner deployment"]
    end

    subgraph CROSS["CROSS-CUTTING PLATFORM CAPABILITIES"]
      X1["Security and Privacy"]
      X2["Observability and Notifications"]
      X3["Audit and Data Governance"]
      X4["Customer Support"]
      X5["Multilingual and Multi-currency"]
      X6["API Versioning and Integration"]
      X7["Module Registry, Health and Evidence"]
    end

    subgraph EXT["ECOSYSTEM AND EXTERNAL INTEGRATIONS"]
      ID["ODEI ID — Identity, authentication and access"]
      CENT["ODEI CentCom — Cross-ecosystem governance and coordination"]
      PAY["ODELPay HUB — Approved payment, wallet and settlement boundary"]
      DATA["Licensed Market Data Providers"]
      BROKERS["Approved Brokers / Exchanges"]
      KMS["Approved Secret Manager / KMS"]
      VERCEL["Vercel — Reviewed environment mappings"]
      API["External API / Webhook Consumers"]
    end

    subgraph DELIVERY["ENGINEERING, RELEASE AND OPERATIONS"]
      DOCS["Blueprints · Product Requirements · Roadmap<br/>Module Register · Acceptance Criteria · ADRs"]
      CI["Repository CI · Documentation validation<br/>Tests · Workflow and supply-chain controls"]
      GATES["Product · Architecture · Security · Legal<br/>Risk · Operational acceptance gates"]
      RELEASE["Verified Release and Operations"]
      LIVE["LIVE EXECUTION — DISABLED UNTIL SEPARATELY APPROVED"]
      DOCS --> CI --> GATES --> RELEASE --> LIVE
    end

    OWNER --> ECO
    ECO --> UI
    UI --> D1
    MAC -. "administers" .-> D1
    MAC -. "administers" .-> D2
    MAC -. "administers" .-> D3
    MAC -. "administers" .-> D4
    MAC -. "administers" .-> D5
    MAC -. "administers" .-> D6
    MAD -. "monitors all modules" .-> D1
    MAD -. "monitors all modules" .-> D2
    MAD -. "monitors all modules" .-> D3
    MAD -. "monitors all modules" .-> D4
    MAD -. "monitors all modules" .-> D5
    MAD -. "monitors all modules" .-> D6

    DATA --> OQ5
    ID --> OQ2
    CENT --> OQ4
    PAY -. "approved funding boundary only" .-> OQ20
    BROKERS <--> OQ16
    KMS <--> ENV
    ENV <--> VERCEL
    OQ22 <--> API

    OQ18 -. "independent authorization gate" .-> OQ15
    OQ4 -. "compliance gate" .-> OQ15
    OQ18 -. "must authorize" .-> OQ16
    OQ16 -. "later gated capability" .-> LIVE

    X1 -.-> D1
    X1 -.-> D5
    X2 -.-> MAD
    X3 -.-> OQ19
    X4 -.-> UI
    X5 -.-> UI
    X6 -.-> OQ22
    X7 -.-> MAD
    TEST -. "test evidence" .-> X7
    GATES -. "verified acceptance" .-> MAD
```

**Diagram semantics:** Solid arrows show principal flows or dependencies. Dashed arrows show governance, monitoring, controls or gated integrations. The arrows are a target-state conceptual map; detailed interfaces, event contracts, data schemas and deployment topology still require approved architecture decisions.

## 3. Complete 24-module inventory

The six divisions below contain exactly the 24 module IDs in the source blueprint. MAC and MAD are cross-cutting capabilities and do not add OQ module IDs.

### Division 1 — Core, identity and governance

| ID | Module | Scope |
|---|---|---|
| OQ-01 | Quant Core | Tenants, workspaces, orchestration, configuration, events and module registry |
| OQ-02 | Identity & Access | ODEI ID, MFA, roles, permissions and API credentials |
| OQ-03 | Quant Administration | Users, accounts, providers, policies and platform operations |
| OQ-04 | Compliance & Governance | KYC/KYB references, AML controls, jurisdiction rules and audit |

### Division 2 — Market data and intelligence

| ID | Module | Scope |
|---|---|---|
| OQ-05 | Market Data Engine | Real-time and historical market data |
| OQ-06 | Market Intelligence | News, economic events, sentiment and event classification |
| OQ-07 | Technical Analysis | Indicators, chart calculations and technical signals |
| OQ-08 | Quant Research Lab | Statistical analysis, experiments and mathematical models |
| OQ-09 | AI Quant Engine | AI-assisted analysis, research, reporting and monitoring |

### Division 3 — Strategy and algorithmic systems

| ID | Module | Scope |
|---|---|---|
| OQ-10 | Strategy Studio | Visual, code-based and AI-assisted strategy creation |
| OQ-11 | Algorithmic Trading Engine | Signal processing and strategy execution orchestration |
| OQ-12 | Arbitrage Engine | Cross-market price and basis opportunity monitoring |

### Division 4 — Simulation and execution lifecycle

| ID | Module | Scope |
|---|---|---|
| OQ-13 | Backtesting Engine | Historical simulation and performance evaluation |
| OQ-14 | Paper Trading | Simulated orders and virtual portfolios |
| OQ-15 | Order Management System | Order lifecycle, fills, cancellations and status |
| OQ-16 | Exchange & Broker Gateway | Provider adapters and execution connectivity |

### Division 5 — Portfolio, risk and financial control

| ID | Module | Scope |
|---|---|---|
| OQ-17 | Portfolio Management | Allocation, valuation, exposure and attribution |
| OQ-18 | Risk Management Engine | Pre/post-trade limits, kill switches and monitoring |
| OQ-19 | Quant Ledger | Double-entry trading accounting and reconciliation |
| OQ-20 | Treasury & Settlement | Cash tracking, settlement and approved funding workflows |

### Division 6 — Marketplace, developer and enterprise

| ID | Module | Scope |
|---|---|---|
| OQ-21 | Strategy Marketplace | Approved strategy discovery, licensing and distribution |
| OQ-22 | Developer Platform | REST, WebSocket, SDKs, webhooks and sandbox |
| OQ-23 | Subscription & Billing | Plans, invoices, metering and commercial services |
| OQ-24 | Institutional & White Label | Enterprise workspaces, mandates and partner deployment |

## 4. MAC and MAD — mandatory Version 2.0 control layer

These are integrated first-class platform capabilities spanning all six divisions and all 24 modules.

### Master Admin Console (MAC)

MAC is the policy-controlled configuration and administration plane. Its functional domains are:

1. Platform configuration: global settings, tenant policies, feature flags, environment profiles, approved integration settings and configuration versioning.
2. Environment-variable registry: canonical variable names, descriptions, owners, scopes, classifications, required/optional state and target mappings.
3. Secure secret integration: secret manager/KMS references; secret values must not be stored in plaintext in MAC records or logs.
4. Deployment/environment controls: reviewed environment mappings, approval gates, synchronization state, rollback and recovery controls.
5. Module registry administration: identifiers, ownership, dependencies, release state and evidence references.
6. Demo-data lifecycle: seven distinct operations described below, under scoped authorization and audit.
7. Privileged administration: least privilege, strong authentication, approval workflow, session controls and immutable audit trail.

### Master Admin Dashboard (MAD)

MAD is a read-optimised operational view derived from authoritative registry, CI/CD, deployment, observability, test and audit events. It must show:

- Total modules, verified-built modules, remaining modules and completion percentage.
- Full OQ-01 through OQ-24 status, owner, dependencies, health, test evidence and release state.
- Environment synchronization and drift status.
- Demo-data state and dataset evidence.
- Incidents and platform readiness.

All figures must be derived from authoritative records, not manually maintained totals.

## 5. MAC-managed demo-data lifecycle — all seven controls

These operations are distinct and must not be conflated.

| Operation | Required behavior | Safety invariant |
|---|---|---|
| Turn ON | Enable demo-data availability for approved scope | Does not implicitly create or change records |
| Turn OFF | Disable availability while preserving dataset | Does not silently delete or reset data |
| Hide | Suppress demo records from supported product views | Does not alter underlying records |
| Show | Restore visibility of hidden demo records | Does not reseed or duplicate records |
| Seed | Create deterministic, versioned synthetic dataset | Explicit scope; idempotent or duplicate-safe |
| Reset | Restore selected dataset to known versioned baseline | Preview scope/impact, authorization and audit |
| Remove | Remove selected dataset under approved deletion semantics | Explicit scope, retention and recovery behavior |

### Demo-data safety and isolation

- Synthetic data by default; explicit machine-readable demo markers and dataset/version identifiers.
- Enforceable server-side isolation from real users, production records, customer funds, broker-held assets and live execution.
- Preserve separation across reads, writes, exports, analytics, search indexes, events, scheduled jobs and background workers.
- Demo operations must not trigger real orders, payment movement, billing, external notifications or production integrations.
- Authorize every action server-side against actor, action, environment, tenant/workspace scope and target dataset.
- Seed and Reset must be deterministic, versioned and safe to retry.
- Reset and Remove must validate exact target scope, record impact and emit audit events.
- Audit records must include actor, action, target scope, dataset/version, timestamp, outcome and correlation identifier without secrets.
- Deny and test cross-tenant/cross-workspace access.
- Define retention, backup, deletion and recovery semantics before destructive operations are accepted.

## 6. End-to-end research, simulation and trading flow

The initial product delivery principle is research, backtesting and paper trading first. The following is the target business workflow:

```mermaid
flowchart TD
    A["User authentication and workspace"] --> B["Market data ingestion"]
    B --> C["Market intelligence and technical analysis"]
    C --> D["Quant research and AI-assisted analysis"]
    D --> E["Strategy creation and validation"]
    E --> F["Historical backtesting<br/>Fees · Slippage · Performance"]
    F --> G["Paper trading"]
    G --> H["Order Management System"]
    H --> I{"Independent risk authorization"}
    I -->|Rejected| J["Reject / Stop / Alert / Audit"]
    I -->|Approved simulation| K["Simulated order lifecycle"]
    K --> L["Portfolio update"]
    L --> M["Quant Ledger"]
    M --> N["Reconciliation and reports"]
    N --> O["MAD evidence and operational visibility"]
    I -->|Live execution request| P{"Separate release gates"}
    P -->|Not approved| Q["Live execution remains disabled"]
    P -->|All gates passed| R["Approved broker / exchange gateway"]
    R --> S["Order, fill and position reconciliation"]
    S --> L
    J --> O
    Q --> O
```

### Critical risk, compliance and money boundaries

- Independent deterministic risk and compliance controls cannot be overridden by AI or strategy code.
- Risk controls include pre-trade and post-trade checks, limits, monitoring and emergency stop/kill-switch capability.
- The OMS owns order lifecycle, fills, cancellations and status.
- The broker/exchange gateway uses replaceable provider adapters and controlled execution connectivity.
- Portfolio Management covers allocation, valuation, exposure and attribution.
- Quant Ledger provides double-entry trading accounting, positions, fees and reconciliation.
- Treasury & Settlement covers cash tracking, settlement and approved funding workflows.
- Customer payment funds, customer trading assets, broker-held assets and OIPTECH corporate funds must remain distinct.
- ODEIQurbanOS must not duplicate ODELPay HUB's payment or wallet ledger.
- A successful payment is not proof that a broker credited a trading account.
- Live execution is a later gated capability; it is not enabled by default.

## 7. Ecosystem and integration boundaries

| System / party | Intended responsibility and boundary |
|---|---|
| OIPTECH | Product ownership, strategy and organisational oversight |
| ODEI Multi-Ecosystem | Shared identity, governance, infrastructure and interoperability |
| ODEIQurbanOS | Market intelligence, research, strategies, orders, portfolios and trading records |
| ODEI ID | Identity, authentication and access management |
| ODEI CentCom | Cross-ecosystem governance and coordination |
| ODELPay HUB | Authorised payment, wallet, payment execution and settlement orchestration |
| ODEIQurbanOS Ledger | Trading accounting, positions, fees and reconciliation |
| Licensed market-data providers | Approved real-time/historical data and licensed content |
| Brokers and exchanges | Provider-approved connectivity, sandbox and (only after gates) execution |
| Secret manager / KMS | Secret custody; application/MAC stores references and metadata, not plaintext values |
| Vercel | Deployment environment targets only after actual project/environment mappings are verified and approved |
| External developers / consumers | Versioned APIs, WebSockets, SDKs, webhooks and sandbox |

### API and event integration design

The source blueprint calls for versioned APIs beginning at `/api/v1`, authentication, tenant scopes, idempotency, rate limits, schema validation, audit logging and OpenAPI 3.1 documentation.

API domains include markets, market data, indicators, research, strategies, backtests, paper trading, accounts, orders, positions, portfolios, risk, exchanges, ledger, reports, AI and compliance.

Webhook events include market price updates; strategy lifecycle; backtest completion; order submission/acceptance/rejection/fills; position updates; risk limit breaches; emergency stops; and reconciliation completion. Webhooks must be signed, timestamped, retryable and idempotent.

## 8. Environment-variable governance and Vercel synchronization

MAC is the environment-configuration control plane. Every environment variable requires:

- Canonical name and description.
- Owner and classification/sensitivity.
- Required/optional status.
- Environment scope and approved target mapping.
- Validation rule.
- Rotation and retirement policy.

Secret values remain in an approved secret manager/KMS. The source requires secure autonomous synchronization to reviewed Vercel mappings, initially Development and Preview only. The sync worker must support retries, redacted logs, drift detection, deployment verification, failure recovery and auditable status.

Production synchronization requires explicit approvals, least privilege, reviewed mappings, recovery/rollback and independent security review. Do not assume a Vercel project or environment mapping exists until verified and approved.

## 9. Cross-cutting capabilities

These are platform-wide concerns, not additional OQ module IDs:

- Security and privacy.
- Observability and notifications.
- Customer support.
- Audit and data governance.
- Multilingual and multi-currency capabilities.
- Module registry, ownership, dependency, health and evidence publication.
- API versioning and integration.
- Resilience, backup, recovery and operational readiness.
- AI agent governance and orchestration contract (OQ-09); implementation remains blocked pending approved model, identity, data, tool and hosting decisions.

### 9.1 Multi-dimensional conversational AI agent — target-state execution map

The [AI Agent Operational Contract](../AI_AGENT_OPERATIONAL_CONTRACT.md) defines the logical boundaries below. This is a target-state architecture, not a deployed service topology.

```mermaid
flowchart TD
    U[Authenticated user] --> G[Conversation gateway]
    G --> C[Context resolver]
    C --> P[Policy and scope gate]
    P --> O[Task orchestrator]
    O --> R[Research specialist]
    O --> M[Market-analysis specialist]
    O --> S[Strategy-explanation specialist]
    O --> W[Reporting and platform-support specialist]
    R --> V[Model and retrieval gateway]
    M --> V
    S --> V
    W --> V
    V --> T[Typed allowlisted tool registry]
    T --> A[Server-side authorization and approval]
    A --> X[Approved read / reversible simulation tools]
    X --> Q[Result and provenance validation]
    Q --> O
    O --> F[Response composer]
    F --> U
    P --> AU[Audit and telemetry]
    A --> AU
    X --> AU
    Q --> AU
    O --> EV[Evaluation and MAD evidence]
    AU --> EV
    EV --> D[MAD operational visibility]
    R -.-> N[Scoped memory and retrieval]
    M -.-> N
    S -.-> N
    W -.-> N
    N --> V
    L[Independent risk, compliance and identity authorities] --> P
    L --> A
    Z[Live orders, payments, custody and fund movement]:::blocked
    A -. blocked by default .-> Z
    classDef blocked stroke-dasharray: 5 5,fill:#fef2f2,color:#991b1b
```

**Non-negotiable boundary:** specialist agents may analyse and prepare recommendations, but only server-authorized tools can perform permitted actions. The model cannot grant permissions or approve itself. Deterministic risk/compliance authorities remain independent. Live financial/external execution is disabled by default and requires separate approvals outside the agent.

**Operational lifecycle:** receive → authenticate → scope → classify → plan → policy check → approval (when required) → execute bounded tools → validate provenance/results → complete/partial/fail/cancel/deny → audit.

**Implementation status:** logical contract and regression checks are merged; no agent runtime, model gateway, retrieval/memory service, tool executor, identity integration or production data connection is verified. OQ-09 remains Blocked and application-module accounting remains 0/24.
- Autonomous test orchestration and evidence publication.

## 10. User experience and workspace map

The source proposes a professional, modular, responsive interface with dark/light modes, real-time updates, customisable cards, AI assistant, audit visibility, multilingual and multi-currency support.

Proposed navigation areas:

- Overview
- Markets
- AI Quant
- Research Lab
- Strategy Studio
- Trading Bots
- Backtesting
- Portfolio
- Risk Centre
- Orders & Execution
- Strategy Marketplace
- Developer Hub
- Institutional
- Reports
- Settings

Separate workspaces are proposed for Personal Trader, Quant Research, Strategy Developer, Institutional Trading, Platform Administration, and Compliance/Risk. Mobile priorities include monitoring, alerts, approvals, risk status and emergency controls.

## 11. Engineering, testing, release and operations flow

```mermaid
flowchart TB
    REQ["Approved product requirements and architecture decisions"]
    REG["24-module registry and acceptance criteria"]
    DEV["Module implementation"]
    TESTS["Module tests and integration tests"]
    CI["Repository CI and security validation"]
    REVIEW["Required reviews and approval gates"]
    MAIN["Protected main branch"]
    RELEASE["Verified release"]
    OPS["Deployment, monitoring and recovery"]
    MAD["MAD: publish module health and evidence"]
    REQ --> REG --> DEV --> TESTS --> CI --> REVIEW --> MAIN --> RELEASE --> OPS
    TESTS --> MAD
    CI --> MAD
    OPS --> MAD
    subgraph CONFIG["MAC ENVIRONMENT GOVERNANCE"]
      CATALOG["Environment-variable catalogue"]
      SECRET["Secret manager / KMS references"]
      MAP["Reviewed Vercel mappings"]
      SYNC["Non-production sync worker"]
      DRIFT["Drift detection and recovery"]
      CATALOG --> SECRET --> MAP --> SYNC --> DRIFT
    end
    subgraph DEMO["ISOLATED AUTONOMOUS TEST DATA"]
      SEED["Seed deterministic synthetic data"]
      RUN["Run tests"]
      VERIFY["Verify expected outcomes"]
      REPORT["Publish evidence"]
      CLEAN["Prove cleanup"]
      SEED --> RUN --> VERIFY --> REPORT --> CLEAN
    end
    CONFIG --> MAD
    DEMO --> MAD
```

The autonomous test lifecycle is repeatable: **seed → test → verify → report → cleanup**. It must use synthetic fixtures, isolate all test effects, verify expected results, publish evidence to MAD and prove cleanup. Financial simulation tests must not become live execution.

A release requires verified functionality, tests, security review, operational documentation and signed acceptance appropriate to the capability. A green UI or placeholder is not acceptance.

## 12. Security, regulatory and financial safeguards

- Least privilege, strong authentication, tenant isolation and secure credentials.
- Immutable/auditable records for strategies, decisions, orders and financial records.
- Independent risk and compliance authority with ability to stop unsafe activity.
- Environment separation and secret references; never store plaintext secrets in source control, application configuration records or logs.
- Jurisdiction-aware controls and provider/data licensing review.
- Current legal and regulatory analysis by jurisdiction and service, with qualified counsel before regulated services are offered.
- Custody, portfolio management, investment recommendations, payments, crypto/VASP and collective investment activities each require their own legal and authorization assessment.
- No guaranteed-return or risk-free automated trading claims.
- Live execution must remain disabled until all required provider, legal, security, risk and operational gates are satisfied.

## 13. Proposed architecture choices — approval required

The source blueprint proposes a MongoDB-native operational data architecture, with specialised time-series/analytical storage for high-volume market data where justified. It identifies ODEI ID for identity, ODELPay HUB for approved payment integration, a separate Quant Ledger, versioned APIs beginning at `/api/v1`, OpenAPI 3.1 and Vercel for mapped deployment environment synchronization.

These are source-proposed design choices, not a fully approved implementation stack. Detailed architecture decisions, provider rights, infrastructure mapping and implementation acceptance still require review. The repository records an accepted decision not to select an application stack until product requirements and operating constraints are reviewed.

## 14. Delivery roadmap and milestone map

The source proposes an 18-month planning horizon and an approximately 90-day functional MVP target. These are planning targets, not delivery guarantees.

The source milestone themes are:

1. Approved product and regulatory baseline.
2. Core platform and identity.
3. Market data.
4. Strategy Studio.
5. Backtesting.
6. Paper trading.
7. AI intelligence.
8. Risk and ledger.
9. Provider integration.
10. Commercial services.
11. Institutional services.
12. Advanced intelligence and optimisation.

The target MVP acceptance flow is identity/workspace → market data → strategy creation → AI-assisted explanation/test specification → backtest with fees/slippage → simulated execution → independent risk evaluation → portfolio/ledger update → reproducible report → audit trace.

## 15. Current repository implementation truth and blockers

### Verified repository assets

- Product README and project governance documentation.
- Version 1.0 and Version 2.0 blueprint Markdown transcriptions and blueprint index.
- Product requirements baseline.
- 24-module register.
- Draft module acceptance criteria and proposed dependencies.
- Demo-data requirements.
- Roadmap and architecture decision record.
- Documentation validator, regression tests and repository CI/workflow security controls.

### Not yet verified as application implementation

- All 24 application modules.
- MAC and MAD product functionality.
- Environment-variable registry, secret-manager/KMS integration and Vercel sync worker.
- Demo-data manager and its seven controls.
- Autonomous application test orchestration and MAD evidence integration.
- Research/backtesting/paper-trading application vertical slice.
- Risk, portfolio, ledger, treasury, compliance and provider application integrations.
- Application deployment, production monitoring and operational recovery.

### Active governance and repository blockers

- Formal product-owner approval of Version 2.0 and amendments.
- Approved module acceptance criteria, dependencies and owner assignments.
- MAC/MAD architecture, privileged-access model and threat model.
- Environment-variable catalogue, secret-manager/KMS selection and actual Vercel mappings.
- Demo-data tenancy/environment scope, retention, deletion/recovery and external side-effect policy.
- Provider/data licensing and geographic eligibility.
- Current legal/regulatory analysis for intended services and jurisdictions.
- Deployment, resilience, availability, recovery, accessibility and operational targets.
- Repository branch protection and merged-branch cleanup tracked in [Issue #8](https://github.com/helloinnovators3/ODEIQurbanOS/issues/8).
- Original supplied DOCX binaries have recorded hashes but are not yet committed to the repository; the Markdown transcriptions are committed. See [blueprint source provenance](../blueprints/README.md).

## 16. Required approvals and ordered implementation gates

1. Review and formally approve the supplied Version 2.0 product baseline, retaining Version 1.0, and record amendments.
2. Approve module-level acceptance criteria, dependencies and accountable owners for all 24 modules.
3. Approve MAC/MAD architecture, roles, privileged access and threat model.
4. Approve environment-variable catalogue, secret-management approach and actual Vercel project/environment mappings.
5. Approve demo-data scope, lifecycle, retention, deletion/recovery and external side-effect restrictions.
6. Produce detailed architecture decisions and implement the first end-to-end research/backtesting/paper-trading vertical slice.
7. Add application CI, security, financial simulation, resilience and release gates.
8. Keep roadmap, module register and evidence synchronized with merged implementation.

## 17. Source-of-truth links

- [Repository README](../../README.md)
- [Version 1.0 blueprint](../blueprints/ODEIQURBANOS_PLATFORM_BLUEPRINT_V1.md)
- [Version 2.0 mandatory enhancements](../blueprints/ODEIQURBANOS_PLATFORM_BLUEPRINT_V2.md)
- [Blueprint index and original DOCX provenance](../blueprints/README.md)
- [Product requirements baseline](../PRODUCT_REQUIREMENTS.md)
- [24-module register](../MODULE_REGISTER.md)
- [Draft module acceptance criteria](../MODULE_ACCEPTANCE_CRITERIA.md)
- [MAC-managed demo-data requirements](../DEMO_DATA_REQUIREMENTS.md)
- [Execution roadmap](../../ROADMAP.md)
- [Architecture decision 0001 — requirements before stack selection](../decisions/0001-requirements-before-stack.md)
- [Repository administration issue — protect main and clean merged branches](https://github.com/helloinnovators3/ODEIQurbanOS/issues/8)

## 18. Change control and diagram maintenance

This document is a consolidated visual map, not a replacement for the detailed blueprints, product requirements, module register, acceptance criteria, ADRs or roadmap.

When the approved product scope, module dependencies, architecture, integration boundaries or implementation status changes:

1. Update the relevant source-of-truth document.
2. Update this diagram and its explanatory inventories.
3. Update the module register and roadmap together when status changes.
4. Validate every OQ identifier and ensure all 24 modules are represented exactly once in the inventory.
5. Mark a module Built only after merged working functionality and passing acceptance evidence.
6. Record material architecture changes as reviewed ADRs.
7. Never silently convert a proposed dependency or source-proposed technology into an approved decision.

**Status rule:** This document describes the whole currently documented ODEIQurbanOS target architecture. It does not claim that the target system has been implemented, deployed, legally authorised or approved for live trading.
