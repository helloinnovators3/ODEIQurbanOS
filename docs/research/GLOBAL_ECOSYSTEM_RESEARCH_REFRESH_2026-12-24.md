# ODEIQurbanOS Global Ecosystem Research Refresh — 2026-12-24

**Project:** ODEIQurbanOS  
**Parent ecosystem:** ODEI Multi-Ecosystem  
**Research cut-off:** 2026-12-24  
**Purpose:** Record newly verified late-2026 global supervisory, AI-agent, market-data licensing and Uganda regulatory evidence, then translate it into requirements for the complete ODEIQurbanOS ecosystem.  
**Status:** Research and engineering input only. Not legal advice, product approval, a licence determination, provider selection or evidence of production readiness.

## 1. Executive findings

This refresh reinforces five architecture decisions:

1. **Govern the whole AI model system, not only the model.** Planning logic, tool connectors, agent-to-agent messaging, retrieval, memory, credentials, delegated scopes, logs, monitoring and fallback paths all contribute to the system's authority and risk.
2. **Treat agent autonomy as an explicit permission level.** The Bank of England/FCA 2026 survey reports widespread AI-agent use among respondents, but only 2% report broad autonomy. The survey is not a global census and its percentages must not be generalized to all firms or markets.
3. **Make market-data licensing machine-readable and purpose-specific.** Exchange policy examples expressly include automated trading, risk management, order management, portfolio valuation, LLM access and model training as potential non-display uses. Contractual rights must be evaluated per venue, dataset, recipient, use and environment.
4. **Keep financial authority deterministic and segregated.** AI, strategies, research and frontends may propose or prepare actions; identity, compliance, risk and execution boundaries must independently authorize them.
5. **Do not confuse regulatory sandboxes.** Uganda's CMA capital-markets sandbox and Bank of Uganda's National Payment System sandbox address different regulatory perimeters. Access to one does not grant permission for activities governed by the other.

## 2. AI adoption, agent autonomy and governance

### 2.1 Bank of England and FCA 2026 survey

The Bank of England's 26 October 2026 report states that 86% of survey respondents reported using AI, 80% reported AI agents deployed, and 94% reported plans or deployment. Most reported agent use remained decision-support oriented; only 2% reported broad autonomy. The report also identifies weaker post-deployment monitoring and periodic review compared with pre-deployment controls.

**Interpretation:** high adoption does not imply broad delegated authority. ODEIQurbanOS should not infer that a market-wide norm or supervisory expectation permits autonomous trading, payment or account actions.

**Engineering requirements:**
- Maintain an inventory of models, agent versions, use cases, owners, materiality and deployment environments.
- Define autonomy levels and per-tool permissions; default financial capabilities to advisory or preparation-only.
- Bind every delegated action to an authenticated actor, tenant, workspace, purpose, expiry and policy version.
- Apply approval gates to sensitive or irreversible actions.
- Monitor production behavior, tool-call chains, data leakage, drift and policy violations after deployment.
- Provide revocation, containment, fallback and incident reconstruction.

### 2.2 Bank of England AI Consortium report

The Bank's December 2026 AI Consortium report treats autonomous agentic AI as a system-level edge case. Agents can plan multi-step tasks, select tools, access connected systems and act faster than conventional oversight can intervene. Its assurance framing includes planning, tools, inter-agent communications, memory, credentials, permissions and security controls.

**Engineering requirements for OQ-09 and cross-cutting MAC/MAD:**
- Typed tool registry with allowlists and deny-by-default behavior.
- Short-lived delegated credentials; no unrestricted shared service credentials.
- Bounded step, time, token, cost and concurrency budgets.
- Provenance for memory and retrieval, with tenant-boundary checks.
- Per-action authorization, not merely approval of the initial goal.
- Immutable agent run and tool-call audit records.
- Human stop, revoke and rollback procedures.
- Red-team tests for prompt injection, confused-deputy behavior, cross-agent escalation and tool misuse.

### 2.3 Financial Stability Board sound practices

The FSB's final October 2026 sound practices organize responsible AI around organization-wide governance and lifecycle risk management: materiality, technology selection, data governance, explainability, performance evaluation, human oversight, cyber/ICT risk and third-party dependencies.

**Engineering requirements:** AI risk belongs in the enterprise risk framework, vendor risk, data governance, security and change-management processes. A model card alone is insufficient evidence.

## 3. Market-data rights and AI/ML use

### 3.1 Exchange policy evidence

Cboe's published market-data policy examples expressly identify algorithmic trading, automated order generation/routing, risk management, order management, investment analysis, portfolio valuation and facilitating transmission of exchange data into LLMs or training/operating LLMs as non-display usage examples. LSE's 2026 Market Data Policy Guidelines similarly address AI-enabled uses, licensing and auditability. LSEG's October 2026 announcement with DataBP describes programmatic access to licensing and billing information as a market-data administration direction.

These are provider/exchange policy and commercial licensing materials, not universal legislation. The governing agreement and product-specific policy must be checked for each intended use.

### 3.2 OQ-05/OQ-06 data-rights requirements

The entitlement model should distinguish at least:
- display and controlled display redistribution;
- internal non-display;
- research and analytics;
- backtesting and historical storage;
- automated trading and order routing;
- risk, portfolio valuation and surveillance;
- derived-data creation and onward distribution;
- AI inference, retrieval augmentation and prompt/context transmission;
- model training, fine-tuning and evaluation;
- retention, caching, export and deletion.

Each entitlement record should bind provider, exchange/venue, product/dataset, agreement/version, legal entity, tenant/workspace, recipient/device or service identity, purpose, geography, environment, effective period, retention, redistribution and audit obligations.

**Required controls:**
- Separate raw licensed data from derived outputs and customer-visible results.
- Do not infer rights from API access or possession of an API key.
- Fail closed on unknown, expired, revoked or scope-mismatched rights.
- Record decisions and usage for audit and provider billing.
- Propagate revocation to caches, research jobs, AI contexts and downstream consumers.
- Preserve data lineage through event ingestion, features, models, backtests and reports.
- Evaluate historical-data rights independently from real-time rights.

## 4. Algorithmic trading, risk and operational resilience

ESMA's February 2026 supervisory briefing and MiFID II Article 17 remain important EU reference points for firms in scope. They emphasize governance, pre-trade controls, testing, capacity/resilience, monitoring, outsourcing and retained records. Applicability is firm/activity/jurisdiction-specific.

**ODEIQurbanOS engineering requirements:**
- Independent pre-trade risk authorization for every order intent.
- Hard limits, stale-data rejection, duplicate suppression, throttling and kill/suspend controls.
- Versioned strategies, models, parameters and configuration with approval evidence.
- Deterministic simulation and test vectors before any live capability.
- Canonical order lifecycle and idempotent provider adapters.
- Reconciliation for accepted, rejected, partially filled, cancelled, expired and late-confirmed orders.
- Resilience, recovery, capacity and provider-failure tests.
- Live execution disabled until legal, provider, identity, risk, security and operations gates are independently satisfied.

## 5. Uganda regulatory perimeter and sandbox distinction

The Uganda Capital Markets Authority (CMA) operates the capital-markets regulatory perimeter. CMA launched its Regulatory Sandbox Rules in October 2025 for supervised capital-markets experimentation. Its official licensed-firms page states that persons engaging in activities regulated under the CMA Act must be duly licensed or approved; the published list is dated May 2026. The CMA sandbox is therefore relevant to capital-markets innovation, not a substitute for payment-system authorization.

The Bank of Uganda (BoU) operates a separate National Payment System sandbox under sections 16–18 of the National Payment Systems Act. The Act establishes limited access to the payment-system ecosystem, an application and approval process, and BoU inspection/revocation powers. BoU describes the facility as controlled testing for eligible payment innovations. It does not confer capital-markets permissions.

**Required pre-launch work:**
- Map each product feature to its actual activity, customer, instrument, legal entity, decision-maker, order/funds flow and custody role.
- Distinguish software tooling/research from investment advice, discretionary management, order reception/routing, brokerage, exchange, custody and payment services.
- Obtain Uganda-qualified legal advice and regulator engagement where appropriate.
- Maintain a feature-by-jurisdiction matrix with legal basis, applicability rationale, accountable owner and release gate.
- Keep live orders, custody and client-money handling disabled until applicable permissions, partners and operational controls are documented.

A sandbox is not a general licence and the CMA and BoU sandboxes are not interchangeable.

## 6. Whole-ecosystem architecture mapping

| Domain | OQ modules / cross-cutting capability | Required research-to-engineering output |
|---|---|---|
| Tenancy and orchestration | OQ-01, MAC/MAD | Durable tenant/workspace lifecycle, config versioning, event traceability |
| Identity and authorization | OQ-02, OQ-03 | ODEI ID boundary, MFA, RBAC/ABAC, workload identity, revocation and audit |
| Compliance and governance | OQ-04 | Feature/jurisdiction matrix, evidence, screening references, policy lifecycle |
| Market data | OQ-05 | Provider adapters, entitlement service, point-in-time history, lineage and quality |
| Market intelligence | OQ-06 | Licensed news/macro/event ingestion, provenance, deduplication and retention |
| Technical analysis | OQ-07 | Deterministic indicators, data-quality gates, formula versioning |
| Research | OQ-08 | Reproducible manifests, durable experiment registry, isolated compute and artifact retention |
| AI quant | OQ-09 | Model inventory, evaluation, agent permissions, tool registry and lifecycle governance |
| Strategy studio | OQ-10 | Immutable strategy versions, sandbox, resource/network limits and approval |
| Algorithmic trading | OQ-11 | Signal orchestration, independent risk authorization and kill controls |
| Arbitrage | OQ-12 | Synchronized venues, executable costs, fees, latency, liquidity and uncertainty |
| Backtesting | OQ-13 | Point-in-time datasets, corporate actions, survivorship/look-ahead controls and realistic costs |
| Paper trading | OQ-14 | Synthetic matching/fills, balances, positions, lifecycle and resettable fixtures |
| OMS | OQ-15 | Durable order events, idempotency, partial fills, cancel/replace and reconciliation |
| Broker/exchange gateway | OQ-16 | Contracted adapters, secret manager, sandbox, rate limits and failure isolation |
| Portfolio | OQ-17 | Authoritative positions, valuations, exposures, attribution and reconciliation |
| Risk | OQ-18 | Independent pre/post-trade controls, reservations, stress, liquidity and audit |
| Quant ledger | OQ-19 | Durable immutable double-entry journals, reversals and reconciliations |
| Treasury/settlement | OQ-20 | Settlement references and strict separation from ODELPay/payment and corporate funds |
| Marketplace | OQ-21 | Strategy review, licences, disclosures, revocation and distribution entitlements |
| Developer platform | OQ-22 | Versioned APIs, auth scopes, webhooks, durable inbox/queues and SSRF controls |
| Billing | OQ-23 | Subscription history, usage metering, atomic quotas, invoices and reconciliation |
| Institutional | OQ-24 | Enterprise tenancy, mandates, reporting, delegated administration and white-label isolation |
| Cross-cutting operations | MAC/MAD | Secrets, environment drift, audit, incidents, observability, backup/restore and release evidence |

## 7. Internal ODEI ecosystem boundaries

The platform remains within the wider ODEI Multi-Ecosystem and should preserve explicit service ownership:
- OIPTECH: product/platform ownership and governance boundaries.
- ODEI Multi-Ecosystem: shared ecosystem interoperability and common governance.
- ODEI ID: identity/authentication authority.
- ODEI CentCom: cross-ecosystem coordination where defined by approved contracts.
- ODELPay HUB: payment/wallet authority; it is not the trading ledger or broker balance authority.
- ODEIQurbanOS: quantitative research, strategy, simulation, trading orchestration and portfolio capabilities.
- Quant Ledger: trading-domain accounting boundary, distinct from payment, custody and corporate ledgers.

Cross-system references and status events do not transfer authority. A payment success event does not prove broker funding or trade settlement.

## 8. Global provider and market research diligence

Candidate categories, not approved vendors:
- Institutional multi-asset data: Bloomberg, LSEG, FactSet, ICE Data Services, SIX.
- Direct exchange data: exchange-operated feeds and licensing services.
- Developer-oriented data: Databento, Polygon and Tiingo.
- Brokers/venues: sandbox-first evaluation of API coverage, order semantics, idempotency, rate limits, callbacks and jurisdictional availability.
- News/macro: licensed newswires, official statistical agencies and central-bank sources.
- Infrastructure: cloud, databases, secrets/KMS, observability, model hosting and secure compute.

Vendor selection requires coverage, quality, historical depth, latency, corporate-action handling, contractual rights, data residency, security, audit, resilience, exit rights and total cost review. No candidate is approved by this research note.

## 9. Parallel implementation and acceptance priorities

Parallel work is appropriate for independent contracts, validators, tests and documentation. Integration remains dependency- and approval-gated.

1. **OQ-18:** SQLite paper-exposure reservations are merged, with transactional cross-connection reservations, scoped idempotency, expiry and release. Remaining work: authoritative exposure snapshot versioning, durable audit integration, stress/liquidity controls and backup/recovery evidence.
2. **OQ-19:** SQLite paper-ledger persistence is merged, with transactional journal posting, scoped uniqueness, exact idempotent replay, reversal validation and restart-safe trial-balance projection. Remaining work: schema migration strategy, tamper-evident audit/export, backup/restore drills and reconciliation integration.
3. **OQ-08:** reproducible experiment manifests and a SQLite registry are merged. Remaining work: registry migrations, retention, access audit, artifact storage, isolated experiment execution and reproducibility verification.
4. **OQ-14:** SQLite paper-order acceptance is merged in PR #154, with restart persistence, scoped uniqueness, exact replay protection and concurrent acceptance tests. It remains paper-only; no matching engine, authenticated external fills or live execution exists.
5. **OQ-01/OQ-02:** authenticated identity boundary and durable tenant/workspace provisioning.
6. **OQ-05/OQ-06:** rights-authority integration, licensed ingestion lineage, usage accounting and revocation.
7. **OQ-15:** append-only SQLite lifecycle event persistence is merged in PR #156, including versioning, scoped idempotency and restart-safe projections. Remaining work includes synthetic matching/fill generation, cancel/replace semantics, authenticated provider evidence and full event reconciliation.
8. **OQ-09/OQ-10/OQ-13:** sandboxed strategy execution, AI evaluation and realistic backtesting.
9. **MAC/MAD/frontend:** durable SQLite demo-data namespace metadata and idempotency persistence merged in PR #179. Remaining work includes authenticated service integration, role-aware MAC/MAD workflows, actual synthetic fixture loading/verified cleanup workers, operational evidence and full frontend-to-service integration.
10. **OQ-22/OQ-23/OQ-24:** durable webhook infrastructure, subscription metering and institutional controls.


## 9A. Late-2026 supervisory and licensing developments

### MAS AI risk-management guidelines (7 October 2026)

MAS issued AI Risk Management Guidelines covering financial institutions and all forms of AI. Expectations include board/senior-management accountability, AI inventories and materiality assessment, lifecycle controls, human oversight, cybersecurity, monitoring, change management and third-party AI assurance. The Guidelines take effect on 7 October 2027, with specified sections phased to 7 October 2028. They are a Singapore supervisory framework and should not be represented as Ugandan law.

**ODEIQurbanOS implication:** OQ-09 should maintain an AI-system inventory and use-case materiality record; capture model/vendor versions, data provenance, testing, human oversight, monitoring and rollback evidence; and assess third-party model/API concentration and exit arrangements.

### ESMA's 2027 AI-in-investment-services Common Supervisory Action

On 1 December 2026 ESMA announced a 2027 Common Supervisory Action with national competent authorities to examine AI use in investment services, governance and oversight, third-party tools, investor risks, bias, inaccurate outputs and safeguards.

**ODEIQurbanOS implication:** any future investment-service-facing AI features need documented use-case approval, accountable owners, output testing, human oversight and controls for third-party AI. This is a supervisory examination plan, not blanket permission or standalone legislation.

### EBA third-party risk guidelines and DORA

The EBA published final third-party risk guidelines on 18 September 2026, focusing on arrangements supporting critical or important functions and lifecycle due diligence, contracting, subcontracting, monitoring, documentation and exit strategies. DORA Article 28 keeps regulated financial entities responsible for their obligations when using ICT providers. Applicability depends on entity type and jurisdiction.

**ODEIQurbanOS implication:** build a provider register, criticality assessment, subcontractor map, concentration analysis, service-level and incident clauses, audit/access rights, data-location controls, tested exit plans and recovery evidence across cloud, data, model, identity and execution providers.

### Exchange licensing and AI data flows

The 2026 LSE Market Data Policy Guidelines state that existing data policies apply to AI uses and identify derived-data creation, real-time data in trading/non-trading applications and redistribution as licensable use cases. Cboe policy materials explicitly include LLM transmission/training/operation among non-display-use examples. These are contractual policy/licensing controls, not universal legislation.

**ODEIQurbanOS implication:** OQ-05 entitlements must explicitly classify display, internal non-display, trading, risk, OMS, valuation, derived outputs, AI inference, RAG/context transmission, training, evaluation, caching, retention and redistribution. Enforce permissions at the data access path and record usage/audit evidence; do not infer rights from API credentials.

### Uganda regulatory perimeter

The CMA capital-markets sandbox and BoU National Payment System sandbox are separate regimes. CMA's October 2025 sandbox rules concern supervised capital-markets innovation; CMA's official licensing page states that regulated securities activities require a CMA licence or approval. NPS Act sections 16–18 establish the distinct BoU payment-system sandbox with application, approval, inspection and revocation conditions. Neither sandbox is blanket authorization for brokerage, investment advice, custody, portfolio management or payment activity outside its terms.

**ODEIQurbanOS implication:** maintain a feature-by-jurisdiction matrix and obtain Uganda-qualified legal review before enabling regulated services. Keep software/research/paper simulation separated from advice, discretionary management, brokerage, order routing, custody and payments.

## 10. Sources and evidence

### Primary supervisory and regulator sources
- Bank of England, *Artificial intelligence in UK financial services — 2026* (26 October 2026): https://www.bankofengland.co.uk/report/2026/artificial-intelligence-in-uk-financial-services-2026
- Bank of England, *Artificial Intelligence Consortium Report 2026* (3 December 2026): https://www.bankofengland.co.uk/report/2026/artificial-intelligence-consortium-report-2026
- Bank of England, *Financial Stability Report — November 2026*: https://www.bankofengland.co.uk/financial-stability-report/2026/november-2026
- Financial Stability Board, *Sound Practices for Responsible Adoption of Artificial Intelligence* (15 October 2026): https://www.fsb.org/2026/10/fsb-finalises-sound-practices-for-the-responsible-adoption-of-artificial-intelligence-ai/\n- MAS, *Guidelines on Artificial Intelligence Risk Management for Financial Institutions* (7 October 2026): https://www.mas.gov.sg/regulation/guidelines/guidelines-on-artificial-intelligence-risk-management-for-financial-institutions\n- MAS, responsible AI adoption media release (7 October 2026): https://www.mas.gov.sg/news/media-releases/2026/mas-sets-out-supervisory-expectations-on-responsible-ai-adoption-by-financial-institutions\n- ESMA, 2027 Common Supervisory Action on AI in investment services (1 December 2026): https://www.esma.europa.eu/press-news/esma-news/esma-and-national-authorities-examine-use-ai-investment-services\n- EBA, final Guidelines on the management of third-party risk (18 September 2026): https://www.eba.europa.eu/publications-and-media/press-releases/eba-publishes-its-final-guidelines-management-third-party-risk-delivering-more-proportionate-and\n- EU Digital Operational Resilience Act, Article 28: https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A32022R2554
- ESMA, *Supervisory Briefing on Algorithmic Trading in the EU* (26 February 2026): https://www.esma.europa.eu/press-news/esma-news/esma-issues-supervisory-briefing-algorithmic-trading
- MiFID II Article 17: https://www.esma.europa.eu/publications-and-data/interactive-single-rulebook/mifid-ii/article-17-algorithmic-trading
- Uganda CMA, licensed firms (official list published May 2026; regulated securities activity requires licence/approval): https://cmauganda.co.ug/licensed-firms-2/
- Uganda CMA, Regulatory Sandbox announcement (8 October 2025): https://cmauganda.co.ug/2025/10/08/cma-launches-regulatory-sandbox-to-accelerate-fintech-innovation/
- Uganda CMA, Guidelines page (includes CMA Regulatory Sandbox Guidelines 2025): https://cmauganda.co.ug/guidelines/
- Uganda CMA, 3Q 2026 Capital Markets Quarterly Bulletin: https://cmauganda.co.ug/wp-content/uploads/2026/08/Capital-Markets-Quarterly-Bulletin-3Q-2026.pdf
- Uganda CMA, Regulatory Sandbox announcement (8 October 2025): https://cmauganda.co.ug/2025/10/08/cma-launches-regulatory-sandbox-to-accelerate-fintech-innovation/
- Bank of Uganda, National Payment System Regulatory Sandbox FAQs: https://bou.or.ug/uploads/FREQUENTLY_ASKED_QUESTIONS_fintech_ad7788c131.pdf

### Market-data provider and exchange policies
- London Stock Exchange, Market Data Policy Guidelines 2026: https://docs.londonstockexchange.com/sites/default/files/documents/market-data-policy-guidelines-2026_1.pdf
- Cboe, Market Data Policies: https://cdn.cboe.com/resources/membership/Market_Data_Policies.pdf
- Cboe Europe, Data Policy (August 2026): https://cdn.cboe.com/resources/participant_resources/Cboe_Europe_Data_Policy_August_2026.pdf
- LSEG, AI-ready market-data licensing intelligence (8 October 2026): https://www.lseg.com/en/about-us/new-at-lseg/making-market-data-administration-simpler-with-ai-ready-licensing-intelligence

**Source classification:** legislation and binding rules must be distinguished from supervisory briefings, regulator speeches, survey findings, voluntary sound practices and contractual exchange/provider licensing policies. Applicability must be assessed for the actual legal entity, activity, customer and jurisdiction.

## 11. Non-goals and status integrity

This research does not:
- approve a vendor, data licence, broker or exchange;
- authorize live trading, custody, investment advice or payment services;
- replace product-owner, architecture, security, accounting or legal approval;
- establish production readiness or module acceptance.

The formal OQ-01–OQ-24 register remains **0 production-complete / 0 formally in progress / 24 remaining and blocked** until each module meets its approved acceptance criteria with verifiable evidence. Technical foundations and synthetic prototypes must remain separately reported.
