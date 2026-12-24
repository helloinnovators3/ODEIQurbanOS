# ODEIQurbanOS Global Ecosystem Research & Parallel Delivery Plan

**Research baseline:** 2026-12-23  
**Project:** ODEIQurbanOS  
**Parent ecosystem:** ODEI Multi-Ecosystem  
**Product owner in the recovered baseline:** Open Innovations Platforms and Technologies (OIPTECH)  
**Status:** Engineering research and planning; not product-owner approval, legal advice, provider selection, or proof of implementation.

## 1. Executive synthesis

ODEIQurbanOS is a proposed multi-asset quantitative-finance, market-intelligence, research, simulation, portfolio and controlled-execution platform. Its competitive and operating environment is a connected ecosystem rather than a single trading application. The platform must coordinate market-data rights, research reproducibility, strategy governance, independent risk authorization, order lifecycle, accounting, compliance, identity, payments boundaries, infrastructure and commercial distribution.

The first delivery objective should be a safe, reproducible research-to-paper-trading vertical slice. Live-money execution, custody, investment advice/portfolio management, payments, and regulated services remain separately gated by jurisdiction, licensing, provider, security and operational approvals.

**Verified repository baseline at research time:** 24 target modules are documented; the browser prototype contains 24 module screens; 0/24 production modules are verified built; 0 modules are recorded in progress; 24 remain and are marked blocked pending approved scope, architecture and ownership. MAC/MAD and demo-data lifecycle are requirements, not functioning backend capabilities.

## 2. Ecosystem map

### 2.1 ODEI internal ecosystem boundaries

| Ecosystem participant | Intended responsibility | ODEIQurbanOS integration boundary |
|---|---|---|
| OIPTECH | Product ownership, strategy and organisational oversight | Product decisions, approvals, accountable owners and commercial scope |
| ODEI Multi-Ecosystem | Shared ecosystem context, governance and interoperability | Cross-platform identity, coordination and shared standards |
| ODEI ID | Identity and authentication | Trusted authentication/session contract; authorization remains server-side |
| ODEI CentCom | Cross-ecosystem governance and coordination | Approved governance events and coordination interfaces |
| ODELPay HUB | Payment/wallet/payment execution and settlement orchestration | Approved payment references and status only; do not duplicate wallet/payment ledger |
| ODEIQurbanOS | Research, market data, strategies, simulated/live order lifecycle, portfolios and trading records | Owns domain logic and trading records subject to approvals |
| ODEIQurbanOS Quant Ledger | Trading accounting, positions, fees and reconciliation | Separate double-entry trading ledger; no substitution for payment ledger |

**Boundary invariants:** customer payment funds, customer trading assets, broker-held assets and corporate funds must remain distinct. A payment success response is not proof of broker-account credit. Each cross-system call requires an explicit contract, actor/scope, idempotency, correlation ID, timeout/retry behavior, reconciliation and audit trail.

### 2.2 External global ecosystem domains

1. **Market infrastructure:** exchanges, ATS/MTFs/OTFs, brokers, clearing and settlement providers, custodians and execution venues.
2. **Data supply chain:** real-time and delayed feeds, historical ticks/bars, reference data, corporate actions, fundamentals, rates, macroeconomic releases, news, alternative data and derived analytics.
3. **Research ecosystem:** statistical computing, notebooks, experiment tracking, model registries, feature pipelines, backtesting, simulation and independent validation.
4. **AI ecosystem:** model providers, retrieval sources, evaluation harnesses, tool gateways, policy engines, model-risk governance and human oversight.
5. **Technology ecosystem:** cloud/runtime, managed databases, object storage, secrets/KMS, CI/CD, observability, security operations, backup and disaster recovery.
6. **Regulatory ecosystem:** securities/derivatives regulators, central banks, data-protection authorities, AML/CFT supervisors, tax authorities, market operators and licensing bodies.
7. **Commercial ecosystem:** individual/professional traders, researchers, developers, institutions, brokers, universities, strategy publishers and enterprise partners.

## 3. Global landscape and research findings

### 3.1 Market data and licensing

Global data is not one interchangeable commodity. Coverage, venue entitlements, latency, redistribution, derived-data rights, historical depth, corporate-action treatment, symbology, retention and permitted AI/ML use vary by contract and dataset. A feed that is licensed for internal display may not be licensed for downstream customer display, redistribution, model training or derived client-facing outputs.

Representative provider categories for discovery—not recommendations or selections:

| Category | Examples to evaluate | Required diligence |
|---|---|---|
| Multi-asset institutional data | LSEG, Bloomberg, FactSet, ICE Data Services, SIX | Asset/venue coverage, reference data, historical depth, entitlements, redistribution and total cost |
| Exchange/venue direct feeds | Relevant exchange data services and approved distributors | Direct vs consolidated feed, depth, timestamp precision, non-display use and device/user reporting |
| Developer-oriented market data | Databento, Polygon, Tiingo and other regional providers | Exact venue coverage, latency, data quality, historical availability, license and production terms |
| FX/CFD/crypto venue APIs | Each candidate broker/exchange and approved aggregator | Instrument semantics, rate limits, timestamping, sandbox parity, geographic restrictions and data rights |
| News and macro data | Licensed newswires, economic calendars and official statistical agencies | Redistribution, text-mining/AI rights, embargo handling, corrections and source provenance |

**Design implications:** implement provider-neutral adapters only after a provider is approved; preserve source, venue, instrument identifier, event time, receive time, sequence, timezone, currency, unit, entitlement and quality flags. Detect stale, missing, duplicated, corrected and out-of-order events. Keep raw licensed data and derived outputs under separate policy labels. Do not select a vendor or assume an API grants redistribution rights.

### 3.2 Quant research, backtesting and simulation

Mature quant ecosystems combine data provenance, deterministic experiment configuration, versioned strategy code, transaction-cost models, slippage/market-impact assumptions, corporate actions, survivorship-bias controls, look-ahead prevention, point-in-time datasets, reproducible seeds and immutable run metadata.

Representative platform categories include open-source research/backtesting frameworks, cloud quant research environments, institutional portfolio/risk suites and broker-provided simulators. QuantConnect is an example of a cloud research/backtesting ecosystem; it is a landscape reference, not a dependency decision.

**Design implications:** research and backtesting must be reproducible from a captured dataset version, code revision, parameter set, engine version, calendar, fees, financing, borrow costs, slippage, latency and random seed. Report limitations and confidence intervals; avoid presenting backtest performance as expected or guaranteed future returns. Paper trading must use an isolated virtual ledger and simulated broker adapter.

### 3.3 Execution, OMS and venue connectivity

Execution connectivity is not merely an API key. Each broker/venue differs in supported asset classes, order types, time-in-force, precision, market hours, partial fills, cancel/replace semantics, idempotency, rate limits, throttling, reject codes, corporate actions, margin and sandbox fidelity.

**Design implications:** build an internal canonical order state machine, then provider-specific adapters. Preserve the full order/fill/reject/cancel/replace event history. Treat provider responses as untrusted until validated and reconciled. Keep live execution disabled until legal, provider, risk, compliance, security and operations gates are signed off.

### 3.4 Risk, market integrity and controls

Risk must be an independent authorization boundary, not a strategy plug-in or an AI-generated recommendation. Required controls include account/tenant limits, instrument/venue eligibility, price collars, order size/notional, credit/capital exposure, position and concentration limits, duplicate-order detection, rate limits, stale-data blocks, kill switches, pre-trade rejection and post-trade surveillance.

The US SEC Rule 15c3-5 material describes broker-dealer market-access controls designed to limit financial exposure and prevent erroneous or non-compliant orders. EU MiFID II Article 17 and ESMA's 2026 supervisory briefing emphasize resilient systems, thresholds/limits, testing, monitoring, governance and oversight. UK FCA MAR 7A similarly requires appropriate resilience, capacity, thresholds, controls and business continuity. Applicability depends on the actual regulated entity, activity, venue and jurisdiction; the platform must not assume these rules apply identically everywhere.

### 3.5 AI in capital markets

AI may support research, summarisation, anomaly detection, coding assistance, explanations and workflow orchestration. It must not be the authority for identity, eligibility, compliance decisions, risk overrides, order approval, custody or money movement.

The IOSCO October 2026 supervisory toolkit addresses risk-based supervision of AI in capital markets. ESMA announced a 2027 common supervisory action examining firms' AI use in investment services, governance/oversight and safeguards. MAS FEAT principles remain a useful governance reference for fairness, ethics, accountability and transparency.

**Design implications:** maintain model/provider/version metadata, source provenance, evaluation datasets, bias/robustness tests, human oversight, output uncertainty, prompt/tool injection defenses, least-privilege tools, independent policy checks, redacted audit and a kill/disable mechanism. Treat AI outputs as advisory and fallible.

### 3.6 Platform security, resilience and cloud operations

Financial-services architecture must explicitly address identity boundaries, privileged access, key management, tenant isolation, encryption, immutable audit, vulnerability management, secure software supply chain, backup/restore, incident response, capacity, third-party concentration and tested recovery objectives.

**Design implications:** do not put secret values in Git, logs, prompts or MAC configuration records. MAC should store secret references and metadata only. Vercel or any hosting provider must not be assumed approved; environment/project mappings, residency, access, secret injection, preview isolation, production approvals and rollback must be reviewed before integration.

### 3.7 Jurisdiction and legal perimeter

A global product cannot use one generic compliance switch. Before onboarding customers or enabling a service, classify the actual activities and legal entity by customer location, service, asset class, order flow, custody, advice/discretion, marketing, payment flow and data processing.

Research/assessment must include, as applicable:
- Securities, derivatives and investment-services licensing.
- Broker-dealer/market-access obligations and venue membership rules.
- Investment advice, portfolio management and marketing restrictions.
- AML/CFT, sanctions, KYC/KYB and travel-rule obligations where applicable.
- Payment services, e-money, custody and client-asset segregation.
- Privacy, data localization/transfer, retention and breach notification.
- Tax, reporting, recordkeeping and outsourcing/cloud requirements.

Initial jurisdictions to map with qualified local counsel and accountable compliance owners: Uganda/East Africa (including CMA Uganda, Bank of Uganda and relevant regional rules), United States, United Kingdom, European Union/EEA, Singapore, and any additional target market approved by OIPTECH. This is a research worklist, not a statement that the product is licensed or that every regime applies.

## 4. Module-to-ecosystem map (24 modules)

| ID | Module | External/internal ecosystem dependencies | Parallel delivery track |
|---|---|---|---|
| OQ-01 | Quant Core | ODEI ecosystem contracts, tenant/workspace model, event and module registry | Foundation A |
| OQ-02 | Identity & Access | ODEI ID, session/MFA, authorization and privileged access | Foundation A |
| OQ-03 | Quant Administration | OQ-01/02, governance, approval and audit | Foundation A |
| OQ-04 | Compliance & Governance | Jurisdiction rules, KYC/KYB/AML providers, policy and audit | Control B |
| OQ-05 | Market Data Engine | Exchanges, licensed distributors, data storage and entitlement | Data C |
| OQ-06 | Market Intelligence | Licensed news, macro sources, event and sentiment data | Data C |
| OQ-07 | Technical Analysis | OQ-05, deterministic indicators and calendars | Research D |
| OQ-08 | Quant Research Lab | OQ-05/07, compute, experiment tracking and datasets | Research D |
| OQ-09 | AI Quant Engine | Model gateway, retrieval, evaluations, policy and audit | AI E |
| OQ-10 | Strategy Studio | OQ-07/08/09, strategy DSL/runtime and validation | Research D |
| OQ-11 | Algorithmic Trading Engine | Strategy orchestration, risk authorization, order gateway | Simulation F |
| OQ-12 | Arbitrage Engine | Multi-venue data, fees, latency, basis and risk | Research D |
| OQ-13 | Backtesting Engine | OQ-05/08/10, point-in-time data and cost models | Simulation F |
| OQ-14 | Paper Trading | OQ-11/13, simulated OMS, virtual ledger and scenarios | Simulation F |
| OQ-15 | Order Management System | Canonical order state machine, simulated/provider adapters | Simulation F |
| OQ-16 | Exchange & Broker Gateway | Approved providers, licensing, sandbox, credentials and certification | Gated execution G |
| OQ-17 | Portfolio Management | Positions, valuations, pricing, risk and Quant Ledger | Finance H |
| OQ-18 | Risk Management Engine | Independent policy, market data, positions, order/portfolio state | Control B |
| OQ-19 | Quant Ledger | Double-entry accounting, fills, fees, reversals and reconciliation | Finance H |
| OQ-20 | Treasury & Settlement | ODELPay HUB boundary, settlement partners and financial controls | Finance H |
| OQ-21 | Strategy Marketplace | Strategy governance, licensing, commercial/legal controls | Commercial I |
| OQ-22 | Developer Platform | Versioned APIs, scopes, SDKs, webhooks and sandbox | Platform J |
| OQ-23 | Subscription & Billing | Commercial entitlements and approved payment boundary | Commercial I |
| OQ-24 | Institutional & White Label | Tenant isolation, mandates, delegated approvals and partner operations | Platform J |

MAC/MAD, demo-data management, environment/secret governance, test orchestration, observability and security are cross-cutting capabilities, not extra OQ module IDs.

## 5. Parallel delivery strategy

Parallel work is appropriate only where contracts and trust boundaries are stable. Workstreams below can proceed concurrently as discovery, interface design, tests and isolated implementation; integration is sequenced by dependency and acceptance evidence.

| Track | Scope | Can start in parallel? | Integration gate |
|---|---|---|---|
| A — Platform foundation | OQ-01, OQ-02, OQ-03; tenant, identity, permissions, audit and module registry | Yes; shared contract work first | Approved ODEI ID contract, tenant model and privileged roles |
| B — Independent controls | OQ-04, OQ-18; policy model, risk decision contract and jurisdiction matrix | Yes, in parallel with A | Legal/control owner approval; risk authority must be independent |
| C — Data supply | OQ-05, OQ-06; canonical instruments/events, provider adapters and entitlements | Yes, in parallel with A/B using synthetic fixtures | Licensed provider and data rights; approved storage design |
| D — Research and strategy | OQ-07, OQ-08, OQ-10, OQ-12 | Yes, against versioned synthetic datasets and stable data contracts | Reproducibility, leakage and cost-model acceptance |
| E — AI research assistant | OQ-09 | Yes, in bounded research-only mode | Model governance, identity scopes, retrieval rights and evaluation gates |
| F — Simulation | OQ-13, OQ-14, OQ-15 | Parallel design; integrate after data/strategy contracts | Deterministic backtest, isolated paper OMS and virtual ledger |
| G — Live gateway | OQ-11, OQ-16 | Discovery/sandbox contract only; no live activation | Licensing, venue/provider approval, independent risk, security and operational sign-off |
| H — Finance records | OQ-17, OQ-19, OQ-20 | Ledger and portfolio contracts can be designed in parallel | Reconciliation, segregation, accounting policy and ODELPay boundary |
| I — Commercial | OQ-21, OQ-23 | Discovery and UX can proceed | Approved business model, licensing, payments and entitlement rules |
| J — Platform extension | OQ-22, OQ-24 plus MAC/MAD | Contract and UX design can proceed | Security, tenant isolation, owner roles, operational readiness |

### Recommended first vertical slice

1. Synthetic, deterministic market-data fixture with explicit timestamps and provenance.
2. Approved local/test identity boundary and tenant/workspace isolation.
3. One transparent baseline strategy with versioned parameters.
4. Backtest with point-in-time data, fees, slippage and reproducible run metadata.
5. Independent deterministic risk decision.
6. Paper order lifecycle with partial fill/reject/cancel scenarios.
7. Virtual portfolio and double-entry paper ledger postings.
8. Reproducible report and complete audit/correlation trace.
9. Automated seed → test → verify → report → cleanup with proof that no real external side effect occurred.

This slice is the first production-module candidate only after requirements, owners, architecture and acceptance are approved. Synthetic-only engineering work may proceed earlier without claiming module acceptance.

## 6. Cross-cutting operational requirements

- **MAC:** privileged configuration control plane; least privilege, separation of duties, approval workflow and immutable audit.
- **MAD:** evidence-derived status, health, module dependencies, test runs, incidents and release readiness. Never manually invent completion percentages.
- **Demo data:** seven distinct MAC operations — Turn ON, Turn OFF, Hide, Show, Seed, Reset, Remove. Deterministic versioned synthetic fixtures; environment/tenant isolation; no production writes, real orders, payment movement, billing or external notifications.
- **Secrets:** secret manager/KMS holds values; repository/MAC hold references and metadata only.
- **Testing:** unit, integration, negative authorization, tenant isolation, security, deterministic simulation, performance/resilience and browser acceptance as appropriate.
- **Observability:** structured redacted logs, metrics, traces, correlation IDs, alerting and audit evidence.
- **Release:** reproducible builds, pinned dependencies/actions, SBOM and vulnerability checks, signed provenance where available, rollback and recovery exercises.
- **Data governance:** source rights, entitlement, retention, deletion, residency, lineage and model-training restrictions recorded per dataset.
- **Financial safety:** live execution disabled by default; no AI override of risk/compliance; segregated financial ledgers and independent reconciliations.

## 7. Provider evaluation scorecard

No provider should be selected from brand recognition alone. Score each candidate on:
1. Coverage and data correctness for the target instruments/venues.
2. Licensing for internal use, non-display, redistribution, derived data and AI/ML.
3. Latency, timestamp quality, uptime, rate limits and historical depth.
4. Sandbox fidelity, certification and production support.
5. Security, data residency, subprocessors, audit and incident notification.
6. Contractual rights, jurisdiction restrictions, exit/export and portability.
7. Total cost: subscriptions, per-user/device/venue fees, redistribution, egress, storage and support.
8. Operational resilience, failover, reconciliation and vendor concentration risk.

Record decision owner, evidence, contract reference, review date and expiry. Keep adapters provider-neutral where practical.

## 8. Prioritized research and decision register

| Priority | Decision/research item | Owner required | Exit evidence |
|---|---|---|---|
| P0 | Approve product scope, target users, initial asset classes and launch jurisdictions | Product owner | Signed baseline or amendment |
| P0 | Approve module scopes, dependencies, accountable owners and acceptance criteria | Product/architecture/control owners | Approved 24-module register |
| P0 | ODEI ID, tenant, MAC/MAD roles and privileged access contracts | Identity/security owners | Approved trust-boundary and role matrix |
| P0 | Independent risk authority and live-execution prohibition gates | Risk/compliance owner | Risk decision contract and policy approval |
| P0 | Demo-data scope, isolation, destructive-action authority and recovery | Product/security/operations | Approved seven-action lifecycle model |
| P1 | Initial target markets, legal entity and service-perimeter assessment | Qualified local counsel/compliance | Jurisdiction-by-activity matrix |
| P1 | Market-data and news vendor RFI and licensing | Data owner/procurement/legal | Rights matrix and approved vendor shortlist |
| P1 | Research/backtest reproducibility standard | Quant research owner | Benchmark dataset and acceptance suite |
| P1 | Broker/venue sandbox shortlist | Execution owner/legal/risk | Provider capability and certification matrix |
| P1 | Quant Ledger accounting policy and ODELPay interface | Finance/control owners | Ledger specification and reconciliation examples |
| P1 | Cloud, secrets/KMS, hosting, residency and recovery architecture | Security/architecture/operations | Approved ADRs and threat model |
| P2 | Marketplace, subscription and institutional commercial scope | Product/commercial/legal | Approved business model and terms |
| P2 | API/SDK/webhook versioning and developer terms | Platform owner | OpenAPI contract and security model |

## 9. Research source register

The following sources informed this landscape review. They are primary/regulatory or provider materials where available; they are not endorsements. Recheck publication status, current rules, contracts and applicability before design approval.

### Regulatory and supervisory sources
- ESMA, *ESMA issues a supervisory briefing on algorithmic trading* (26 February 2026): https://www.esma.europa.eu/press-news/esma-news/esma-issues-supervisory-briefing-algorithmic-trading
- ESMA, *ESMA and national authorities to examine the use of AI in investment services* (1 December 2026; 2027 supervisory action): https://www.esma.europa.eu/press-news/esma-news/esma-and-national-authorities-examine-use-ai-investment-services
- ESMA, MiFID II Article 17 — Algorithmic trading: https://www.esma.europa.eu/publications-and-data/interactive-single-rulebook/mifid-ii/article-17-algorithmic-trading
- US SEC, Rule 15c3-5 market-access controls and FAQs: https://www.sec.gov/rules-regulations/staff-guidance/trading-markets-frequently-asked-questions/divisionsmarketregfaq-0
- UK FCA Handbook, MAR 7A — Algorithmic trading: https://handbook.fca.org.uk/handbook/mar7a
- IOSCO, *Supervisory Toolkit for AI Use in Capital Markets* (October 2026): https://www.iosco.org/library/pubdocs/pdf/IOSCOPD823.pdf
- Monetary Authority of Singapore, FEAT principles for AI and data analytics: https://www.mas.gov.sg/~/media/MAS/%20News%20and%20Publications/Monographs%20and%20Information%20Papers/FEAT%20Principles%20Final.pdf
- FATF, *Updated Guidance: A Risk-Based Approach to Virtual Assets and VASPs*: https://www.fatf-gafi.org/en/publications/Fatfrecommendations/Guidance-rba-virtual-assets-2021.html

### Data, research and infrastructure sources
- LSEG, market-data redistribution and entitlements: https://www.lseg.com/en/data-analytics/market-data/data-redistribution
- Databento, live data plans and venue licensing: https://www.databento.tech/docs/portal/live-data
- QuantConnect, platform and data-library overview: https://www.quantconnect.com/docs/
- Google Cloud, Well-Architected Framework financial-services perspective (reviewed 28 October 2026): https://docs.cloud.google.com/architecture/framework/perspectives/fsi

## 10. Limitations and non-claims

- This research is a global landscape and architecture-planning baseline, not a complete legal opinion or a comprehensive inventory of every global regulator, venue, provider or market.
- Provider examples are candidates for due diligence, not approved integrations, contracts or endorsements.
- The jurisdiction list is a prioritization worklist. Qualified local counsel and accountable compliance owners must determine licensing, registration, conduct, custody, payments, tax and privacy obligations for each actual service.
- No production provider, technology stack, cloud region, broker, exchange, custodian, payment route or legal entity is selected by this document.
- No module changes to Built or In Progress solely because this research or a prototype exists.
- Live trading, custody and money movement remain disabled until all required independent approvals and acceptance evidence exist.

## 11. Repository synchronization checklist

When this research is accepted and merged:
- Link it from the README and architecture index.
- Keep ROADMAP.md and MODULE_REGISTER.md evidence-based.
- Open or update issues for each approved workstream and owner.
- Create separate ADRs for technology/provider choices only after requirements and constraints are approved.
- Update the research register with source review dates and decision outcomes.
- Change module status only after merged implementation and its acceptance evidence pass.


## 12. Research refresh — 24 December 2026

The latest update adds the Bank of England AI Consortium report, FSB final responsible-AI practices, RBI December AI guidance, FCA agentic-finance direction, LSE/Cboe AI and non-display data licensing, LSEG licensing-intelligence developments, ESMA algorithmic-trading supervision, DORA operational resilience and Uganda CMA/BoU perimeter considerations.

Implementation priorities arising from this research:
- Agent identity, delegated authority, action-level autonomy tiers, tool allowlists, continuous assurance and revocation.
- Data-use entitlement across display, non-display, research, backtest, AI inference/training, derived data and redistribution.
- Pre-trade controls, deterministic testing, change evidence, incident response, continuity and supplier exit plans.
- Jurisdiction- and activity-specific licensing assessment before any regulated live service.

Detailed sources and requirements are in [Global Ecosystem Research Addendum — 2026-12-24 refresh](../research/GLOBAL_ECOSYSTEM_RESEARCH_ADDENDUM_2026-12-23.md). These sources do not imply that a provider has been selected or that ODEIQurbanOS has obtained regulatory authorization.
