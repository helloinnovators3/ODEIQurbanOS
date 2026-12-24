# ODEIQurbanOS Global Ecosystem Research Addendum — 2026-12-23

**Project:** ODEIQurbanOS  
**Parent ecosystem:** ODEI Multi-Ecosystem  
**Purpose:** Add current jurisdiction, market-data licensing and algorithmic-trading supervisory findings to the standing global research baseline.  
**Status:** Engineering research only. This is not legal advice, a licence determination, provider selection, product-owner approval or implementation evidence.

## 1. Executive update

The existing global research and parallel-delivery plan remains the target-state baseline. This addendum sharpens four design decisions:

1. Treat jurisdiction and regulated-activity classification as a product prerequisite, not a late launch checklist. Uganda is a relevant initial assessment jurisdiction, but the applicable perimeter depends on the legal entity, customer, instrument, service and order flow.
2. Treat market-data licensing as executable policy metadata. Display rights, non-display use, redistribution, derived data, AI/ML use, retention and auditability must be represented per dataset, venue, customer and environment.
3. Treat algorithmic execution governance as a lifecycle control system: pre-trade limits, resilient capacity, testing, monitoring, traceable changes, business continuity, kill/suspend authority and retained records.
4. Keep AI advisory and subordinate to deterministic identity, compliance, risk and order authorization. Model changes and recalibration require evaluation, approval and monitoring.

No provider or regulator has approved ODEIQurbanOS. These findings do not change the module register: 0/24 production modules are verified built.

## 2. Uganda market-entry and regulatory perimeter

The Uganda Capital Markets Authority (CMA) describes its mandate as developing and regulating fair, efficient and orderly capital markets, protecting investors and implementing relevant regional and international standards. The CMA's published licensed-firms information states that regulated securities-business activities require licensing or approval under section 50(1) of the Capital Markets Authority Act, Cap 64.

The Act lists capacities including stock broker, dealer, authorised depository, commodities exchange/broker, stock exchange, transaction adviser, investment adviser, fund manager, representative, custodian, credit-rating agency, underwriter, investment house and market adviser. The precise application to ODEIQurbanOS cannot be inferred from product branding or software functionality alone.

**Required work before Uganda-facing launch:**
- Map each proposed feature to the actual service: software tooling, research information, investment advice, discretionary management, order reception/routing, brokerage, custody, exchange activity, payment/funds handling or other activity.
- Identify the contracting legal entity, customer categories, customer location, instruments, venue, money/asset flow and responsibility for decisions.
- Obtain Uganda-qualified legal advice and, where needed, a formal CMA engagement before offering regulated services or holding out as an approved market participant.
- Maintain a jurisdiction-by-feature matrix with owner, legal source, applicability rationale, licence/partner dependency, customer disclosure and release gate.
- Keep live order submission, custody and client-money handling disabled until all required approvals and operational controls are independently evidenced.

Sources:
- Uganda CMA, “What We Do”: https://cmauganda.co.ug/service/what-we-do/
- Uganda CMA, “Licensed Firms”: https://cmauganda.co.ug/licensed-firms-2/
- Capital Markets Authority Act, Cap 64, section 50 (ULII): https://ulii.org/en/akn/ug/act/statute/1996/1/eng%402023-12-31

## 3. Algorithmic trading governance — EU supervisory signal

ESMA published its supervisory briefing on algorithmic trading on 26 February 2026. It focuses on supervisory convergence for pre-trade controls, governance, testing frameworks, outsourcing and the use of AI in algorithmic trading. The briefing is a nonbinding convergence tool; applicable binding obligations depend on the firm, activity and jurisdiction.

The MiFID II Article 17 framework requires firms engaging in algorithmic trading to maintain effective systems and controls, appropriate thresholds and limits, resilience/capacity, prevention of erroneous orders, business continuity, testing, monitoring and records sufficient for supervisory review. ESMA's briefing also highlights the need to understand and explain AI's effect on algorithmic decision-making and to include AI use in validation and governance.

**Architecture consequences:**
- OQ-18 Risk Management Engine must be an independent authorization service, not a strategy plug-in or AI agent.
- OQ-11/OQ-15/OQ-16 must implement a canonical order state machine, pre-trade authorization, idempotency, throttling, duplicate detection, kill/suspend controls and complete event history.
- Strategy/model versions, configuration changes, recalibration, test results and approvals must be traceable and reproducible.
- Outsourced algorithms and provider services need contracts, audit access, visibility, suspension/termination rights and responsibility allocation.
- Resilience, capacity, failure-mode and recovery tests are release gates, not optional post-launch enhancements.

Sources:
- ESMA, “ESMA issues a supervisory briefing on algorithmic trading” (26 February 2026): https://www.esma.europa.eu/press-news/esma-news/esma-issues-supervisory-briefing-algorithmic-trading
- ESMA, MiFID II Article 17 — Algorithmic trading: https://www.esma.europa.eu/publications-and-data/interactive-single-rulebook/mifid-ii/article-17-algorithmic-trading
- ESMA, Supervisory Briefing on Algorithmic Trading in the EU (2026): https://www.esma.europa.eu/sites/default/files/2026-02/ESMA74-1505669079-10311_Supervisory_Briefing_on_Algorithmic_Trading_in_the_EU.pdf

## 4. Market-data rights, redistribution and AI/ML

The London Stock Exchange's 2026 Market Data Policy Guidelines explicitly address data use in AI tools. The policy explains that existing licensing policies apply regardless of the technology used to process data; derived-data creation, real-time data used in trading/non-trading applications and redistribution are licensable use cases. It also discusses technical entitlement controls, auditability and third-party AI systems.

This is a critical design constraint: a vendor API key or successful data connection is not proof of permission to display, redistribute, derive, train on, or expose the data to a third-party model.

**Required data-governance model:**
- Attach source, venue, product, instrument, event-time, receive-time, entitlement, user/device scope, allowed purpose, retention and redistribution policy to each dataset.
- Separate raw licensed data from derived data and customer-visible outputs.
- Gate AI/ML ingestion on explicit contractual rights and technical controls.
- Record entitlement decisions and usage for audit and billing.
- Fail closed on unknown entitlement, expired licence, stale feed, unsupported venue or prohibited redistribution.
- Keep provider adapters neutral until coverage, quality, latency, historical depth, cost and legal terms have been compared and approved.

Provider categories to evaluate (not selected): institutional multi-asset data; direct exchange feeds; developer-oriented market data; FX/CFD/crypto venue APIs; official macroeconomic sources; licensed news and alternative-data suppliers.

Source:
- London Stock Exchange, Market Data Policy Guidelines 2026: https://docs.londonstockexchange.com/sites/default/files/documents/market-data-policy-guidelines-2026_1.pdf

## 5. Updated ecosystem architecture implications

| Domain | Required platform capability | Primary module/control |
|---|---|---|
| Identity and tenant boundaries | Authentication, least privilege, tenant-scoped authorization, MFA and audit | OQ-02; OQ-01; MAC |
| Market data rights | Dataset provenance, entitlement, freshness, retention and redistribution policy | OQ-05/OQ-06 |
| Research reproducibility | Immutable dataset/code/parameter/engine versions and reproducible runs | OQ-08/OQ-13 |
| AI governance | Model inventory, evaluation, source provenance, human oversight and restricted tools | OQ-09 |
| Strategy lifecycle | Sandboxed code, immutable versions, approval and validation | OQ-10 |
| Independent financial controls | Deterministic limits, fail-closed decisions, kill switches and audit | OQ-18 |
| Order lifecycle | Canonical states, idempotency, reconciliation, event history and simulation-first | OQ-11/OQ-14/OQ-15 |
| External execution | Provider contracts, sandbox, credential references and separate legal gates | OQ-16 |
| Accounting and funds | Double-entry trading ledger separated from payment and corporate funds | OQ-19/OQ-20 |
| Governance and operations | Privileged access, secret references, environment drift, audit and evidence | MAC/MAD |

## 6. Parallel delivery priorities

Work may proceed in parallel where contracts and side effects are independent. This does not bypass product-owner, architecture, security, legal or control-owner approvals.

| Workstream | Parallel deliverables | Integration gate |
|---|---|---|
| A — Product and regulatory perimeter | Requirement IDs, feature/jurisdiction matrix, owner assignments, customer and operating model | Product-owner and qualified legal review |
| B — Identity and platform foundation | Tenant policy, authorization contract, module registry and audit event model | Approved identity and threat model |
| C — Data rights and ingestion | Provider-neutral schema, entitlement metadata, feed quality tests and source catalogue | Provider/data licence approval |
| D — Research and AI governance | Reproducible research metadata, evaluation harness, model registry and restricted tool contracts | Approved data rights and model governance |
| E — Strategy and simulation | Strategy schema, sandbox specification, deterministic backtest and virtual order lifecycle | Architecture and acceptance criteria |
| F — Risk and ledger controls | Independent risk contract, double-entry invariants, reconciliation and fail-closed test vectors | Independent control/accounting approval |
| G — MAC/MAD and operations | Privileged access, demo-data isolation, environment registry, evidence pipeline and operational dashboard contracts | Security, operations and architecture approval |
| H — External providers and commercial services | Broker/data/payment/provider due diligence, marketplace/billing scope and API governance | Separate legal, provider and commercial approval |

**First end-to-end vertical slice:** synthetic historical data → reproducible research → versioned strategy → deterministic backtest → independent risk simulation → paper order lifecycle → balanced virtual ledger → evidence report. No external market-data redistribution, customer funds, broker credentials or live execution are required for this slice.

## 7. Research gaps to close before architecture freeze

1. Confirm launch jurisdictions, contracting entity, customer types and service perimeter.
2. Produce an instrument/venue and data-rights catalogue with actual quotes and contract terms.
3. Compare cloud, database, compute, secrets/KMS, observability and deployment options against data residency, cost, recovery and access requirements.
4. Confirm ODEI ID, ODEI CentCom and ODELPay HUB interface owners, sandbox availability, event contracts and service responsibilities.
5. Define model risk, AI data-use policy, human oversight and model-change approval.
6. Establish quantitative service-level objectives, capacity assumptions, RTO/RPO, incident response and operational ownership.
7. Obtain product-owner and architecture approval for the 24 module scopes, dependencies, accountable owners and acceptance criteria.

## 8. Implementation truth

This document is research, not implementation. The repository's authoritative module accounting remains:
- Target modules: 24
- Verified production modules built: 0
- Modules in progress: 0
- Remaining/blocked: 24

The browser prototype, contracts, fixtures, tests and documentation are useful foundations but do not constitute production modules or an operational financial service. Update module status only when approved functionality is merged and its acceptance evidence passes.


## 9. Global regulatory and market-data research refresh — 2026-12-24

This refresh adds primary-source developments published after the original research baseline. Applicability remains entity-, activity- and jurisdiction-specific; this section is engineering research, not legal advice or an assertion that ODEIQurbanOS is regulated in every cited jurisdiction.

### 9.1 Singapore — AI risk-management guidelines issued

The Monetary Authority of Singapore (MAS) published its *Guidelines on Artificial Intelligence Risk Management for Financial Institutions* on 7 October 2026. MAS states that the guidelines apply to financial institutions and all forms of AI technology, with a risk-proportionate approach, and take effect on 7 October 2027.

Engineering implications for ODEIQurbanOS:
- Maintain an inventory of AI use cases, models, model versions, purposes, data sources, owners, dependencies and lifecycle state.
- Perform documented inherent and residual risk assessments before deployment and after material change.
- Define board/senior-management and operational control ownership, third-party AI oversight and model lifecycle responsibilities.
- Require validation, monitoring, incident handling, change control and human escalation appropriate to risk.
- Keep agent tool permissions least-privilege and segregate research assistance from financial authorization.

Official sources:
- MAS, *Guidelines on Artificial Intelligence Risk Management for Financial Institutions* (published 7 October 2026; effective 7 October 2027): https://www.mas.gov.sg/regulation/guidelines/guidelines-on-artificial-intelligence-risk-management-for-financial-institutions
- MAS, *MAS Sets Out Supervisory Expectations on Responsible AI Adoption by Financial Institutions* (7 October 2026): https://www.mas.gov.sg/news/media-releases/2026/mas-sets-out-supervisory-expectations-on-responsible-ai-adoption-by-financial-institutions
- MAS, *MindForge AI Risk Management Toolkit* announcement (20 March 2026): https://www.mas.gov.sg/news/media-releases/2026/mas-partners-industry-to-develop-ai-risk-management-toolkit-for-the-financial-sector

### 9.2 Australia — automated and AI-enabled trading safeguards

ASIC announced amendments to its Market Integrity Rules for securities and futures markets in 2026. The reforms strengthen participant obligations around testing, monitoring and governance of trading systems and algorithms, including AI/ML-enabled algorithms. ASIC states the changes take effect in 2028; the associated consultation on updated guidance had a stated submission deadline of 5 November 2026.

Engineering implications:
- Treat algorithm and model governance as an end-to-end lifecycle, including code/configuration versions, testing, approval, production monitoring and incident evidence.
- Require pre-deployment conformance and failure-mode tests for all automated order-generation paths.
- Keep anomaly detection, market-integrity surveillance and kill/suspend controls independent from strategy logic.
- Maintain jurisdiction-specific rule profiles and effective dates rather than hard-coding one global compliance interpretation.

Official source:
- ASIC, *26-226MR ASIC strengthens AI trading safeguards and streamlines market integrity rules*: https://www.asic.gov.au/about-asic/news-centre/find-a-media-release/2026-releases/26-226mr-asic-strengthens-ai-trading-safeguards-and-streamlines-market-integrity-rules

### 9.3 Market-data licensing operations are becoming machine-readable

LSEG announced on 8 October 2026 a partnership with DataBP to provide customers programmatic access to licensing and billing information through a REST API and MCP server. The announcement describes authenticated, entitlement-scoped access to licensing inventory, permissions, usage terms and invoice information.

This is a provider-specific commercial offering, not an available ODEIQurbanOS integration or a substitute for negotiating data rights. It reinforces a platform design direction: licensing, entitlements and usage should be represented as structured, queryable records rather than unstructured notes or static PDFs alone.

Engineering implications:
- Define a provider-neutral market-data rights registry with licence owner, agreement/product identifiers, venue, dataset, permitted users/devices, display/non-display use, redistribution, derived-data, AI/ML processing, geography, retention, reporting and expiry.
- Store evidence references and effective dates; require policy evaluation before data access, display, export, model ingestion or redistribution.
- Keep provider-specific licensing adapters isolated; do not assume one exchange's licence taxonomy applies to another.
- Reconcile declared entitlements, observed access and invoices, with exception workflows and audit evidence.
- Fail closed when rights are unknown, expired, outside scope or not technically enforceable.

Official sources:
- LSEG, *Making market data administration simpler with AI-ready licensing intelligence* (8 October 2026): https://www.lseg.com/en/about-us/new-at-lseg/making-market-data-administration-simpler-with-ai-ready-licensing-intelligence
- London Stock Exchange, *Market Data Policy Guidelines 2026*: https://docs.londonstockexchange.com/sites/default/files/documents/market-data-policy-guidelines-2026_1.pdf

### 9.4 Updated research-to-architecture actions

| Action | Affected domains | Required evidence before release |
|---|---|---|
| AI use-case and model inventory | OQ-09, OQ-10, MAC/MAD, OQ-04 | Named owner, use purpose, risk rating, data lineage, validation, approval and monitoring record |
| Algorithm governance and pre-trade safeguards | OQ-11, OQ-15, OQ-18, OQ-16 | Tested limits, order-path authorization, kill/suspend test, monitoring and retained audit evidence |
| Jurisdiction-aware effective-date policy | OQ-04, OQ-02, OQ-03 | Qualified legal assessment, scope rationale, owner, source version, effective date and approval |
| Machine-readable data rights | OQ-05, OQ-06, OQ-08, OQ-09 | Provider agreement, dataset entitlements, technical access enforcement and usage/audit evidence |
| Provider and third-party AI oversight | OQ-09, OQ-16, OQ-22 | Due diligence, contractual rights, data handling, change notice, incident obligations and exit plan |

The first vertical slice remains synthetic-data and paper-only. None of these research findings authorizes production AI deployment, market-data redistribution, regulated financial services or live execution.

## 10. Research status and implementation boundary — 2026-12-24

The global research baseline now includes Uganda market-entry diligence, EU algorithmic-trading supervision, Singapore AI risk-management guidance, Australian automated-trading rule changes and exchange market-data licensing/AI use. These are reference jurisdictions and supervisory signals, not a declaration that all regimes apply to ODEIQurbanOS.

Current repository accounting is unchanged:
- Target modules: 24
- Verified production modules built: 0
- Modules in progress: 0
- Remaining/blocked: 24

The first architecture-neutral market-data entitlement contract, four synthetic decision fixtures and fail-closed conformance tests are now committed under `contracts/` and `tests/test_market_data_entitlement_contract.py`. This is a contract/test deliverable, not an OQ module implementation. Remaining safe work includes AI/model inventory schemas, regulatory-source/effective-date records, synthetic order-control tests and module evidence automation. Runtime integration remains gated by approved requirements, architecture, accountable owners and relevant legal/provider approvals.
