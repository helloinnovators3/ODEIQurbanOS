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


## Global research refresh — 24 December 2026

This update adds evidence published or verified after the prior addendum. It is engineering research, not jurisdiction-specific legal advice or a determination that ODEIQurbanOS is licensed or regulated.

### AI adoption, governance and agentic systems

The Cambridge Centre for Alternative Finance's 2026 Global AI in Financial Services Report, produced with BIS, IMF, WEF, IDB, CGAP, AMF and other partners, reports broad AI adoption but a material gap between deployment and organisational transformation. It highlights privacy, unreliable outputs, operational resilience, opacity, human oversight, adversarial threats and third-party dependency as major concerns. It also identifies data quality, skills and legacy systems as scaling constraints. These findings support prioritising internal research, software-assistance and controlled operations use cases before autonomous financial decisions. Source: https://www.jbs.cam.ac.uk/faculty-research/centres/alternative-finance/publications/2026-global-ai-in-financial-services-report/ .

MAS issued its AI Risk Management Guidelines on 7 October 2026. They apply to financial institutions and all AI technologies, take effect 7 October 2027, and are phased through 7 October 2028. Core expectations include board/senior-management oversight, use-case inventories and risk materiality, lifecycle controls, data governance, testing, human oversight, cybersecurity, monitoring, change management and third-party AI assurance. Source: https://www.mas.gov.sg/regulation/guidelines/guidelines-on-artificial-intelligence-risk-management-for-financial-institutions .

The Bank of England's July 2026 Financial Stability Report notes that trading firms currently use autonomous AI primarily for research, coding support and surveillance rather than fully autonomous trading, and highlights the difficulty of validating and bounding systems as market conditions change. This reinforces a simulation-first, human-supervised AI posture. Source: https://www.bankofengland.co.uk/financial-stability-report/2026/july-2026/ .

### Algorithmic trading and market connectivity

ESMA's 26 February 2026 supervisory briefing focuses on pre-trade controls, governance, testing frameworks, outsourcing and AI-related risks in algorithmic trading under MiFID II. ODEIQurbanOS should implement independent pre-trade limits, deterministic kill-switches, algorithm versioning, test evidence, production release approval and provider oversight before any live routing. Source: https://www.esma.europa.eu/press-news/esma-news/esma-issues-supervisory-briefing-algorithmic-trading .

The FIX Trading Community describes FIX as a reusable application-layer business messaging standard spanning market data, order/execution and post-trade workflows, while remaining transport-independent. ODEIQurbanOS should model canonical order/execution events and isolate FIX and proprietary REST/WebSocket adapters behind provider-specific gateways. Source: https://fixtrading.org/standards/fix-protocol/ .

### Market-data rights and licensing automation

The London Stock Exchange's 2026 policy states that its data licensing terms apply regardless of delivery technology; derived data, real-time use in trading and non-trading applications, redistribution and AI/non-display uses may be licensable. Technical entitlements, unique user/device controls, monitoring and auditability are important operational requirements. Source: https://docs.londonstockexchange.com/sites/default/files/documents/market-data-policy-guidelines-2026_1.pdf .

LSEG's 8 October 2026 announcement describes authenticated, entitlement-scoped REST API and MCP access to licensing inventory, permissions, usage terms and invoice line items. This is a provider-specific capability and potential integration pattern, not a universal market-data entitlement. Source: https://www.lseg.com/en/about-us/new-at-lseg/making-market-data-administration-simpler-with-ai-ready-licensing-intelligence .

### Third-party risk and operational resilience

The European Banking Authority's 18 September 2026 final third-party-risk guidelines address critical or important functions and lifecycle controls including due diligence, contracting, subcontracting, monitoring, documentation and exit strategies, aligned with DORA. The BIS operational resilience principles also stress business continuity, third-party dependency management and resilient ICT/cybersecurity. ODEIQurbanOS needs a provider/service inventory, criticality tier, nth-party mapping, incident notification, tested exit/portability and recovery plans. Sources: https://www.eba.europa.eu/publications-and-media/press-releases/eba-publishes-its-final-guidelines-management-third-party-risk-delivering-more-proportionate-and and https://www.bis.org/committees/bcbs/basel-consolidated-guidelines/module/orr/20 .

### Uganda capital-markets context

The Uganda Capital Markets Authority's third-quarter 2026 bulletin lists approved and licensed persons and categories of capital-markets services. This supports a product boundary that distinguishes technology tooling from regulated dealing, investment advice, fund management, custody and exchange activities. Before offering such services in Uganda, obtain current local legal analysis and verify the exact activity and entity licensing position with CMA. Sources: https://cmauganda.co.ug/wp-content/uploads/2026/08/Capital-Markets-Quarterly-Bulletin-3Q-2026.pdf .

### Architecture consequences and parallel priorities

1. **OQ-01/OQ-02/OQ-03:** trusted identity context, tenant/workspace isolation, policy decision binding, step-up MFA, separation of duties, audit and privileged-access control.
2. **OQ-04/OQ-18:** independent governance/risk authority, pre-trade controls, deterministic limits, kill-switches and evidence retention.
3. **OQ-05/OQ-06:** provider-specific licensing, dataset-purpose entitlements, usage metering, AI/non-display permissions and invoice reconciliation.
4. **OQ-07/OQ-08/OQ-09/OQ-10/OQ-12:** reproducible research, data provenance, model inventory, independent evaluation/approval, monitoring and human review.
5. **OQ-11/OQ-13/OQ-14/OQ-15/OQ-16:** simulation-first event-driven trading, replay-safe order lifecycles, adapter isolation, pre-trade controls and explicit live-trading gates.
6. **OQ-17/OQ-19/OQ-20:** double-entry ledger, idempotent posting, reconciliation, custody/client-money segregation and settlement exception handling.
7. **OQ-21/OQ-22/OQ-23/OQ-24:** marketplace due diligence, developer API governance, transparent billing, tenant isolation and institution-specific assurance.
8. **Cross-cutting:** third-party criticality, supply-chain inventory, recovery/exit plans, cyber resilience, privacy, audit and tested incident response.

The 2026 AI-model governance and identity-policy runtime foundations committed to the repository are limited non-production slices; they do not establish regulatory compliance or production readiness.


## 11. Primary-source verification refresh — 2026-12-24

This section records additional primary-source facts verified during the current repository audit. It refines architecture and compliance research; it does not establish legal applicability, licensing or provider approval.

### 11.1 Global AI adoption signal

The Cambridge Centre for Alternative Finance's 2026 Global AI in Financial Services Report reports that classical machine learning is used by 75% of surveyed industry respondents, generative AI by 71%, and agentic AI is at some stage of adoption among 52%. It reports agentic AI adoption at 57% for fintechs and 45% for traditional financial institutions, with 23% of industry respondents scaling or transforming and 29% piloting. The report also indicates that current deployment is concentrated in internal operations, including process automation, data visualisation, software engineering and data/knowledge management.

**ODEIQurbanOS implication:** prioritise controlled internal productivity, research assistance and operational workflows with explicit tool permissions, audit and human review. Do not infer that broad industry adoption validates autonomous portfolio or trading decisions. Source: Cambridge Judge Business School / CCAF, [2026 Global AI in Financial Services Report](https://www.jbs.cam.ac.uk/faculty-research/centres/alternative-finance/publications/2026-global-ai-in-financial-services-report/).

### 11.2 Algorithmic trading supervisory focus

ESMA's 26 February 2026 briefing identifies supervisory convergence topics under MiFID II including pre-trade controls, governance arrangements, testing frameworks, outsourcing and AI-related developments. MiFID II Article 17 describes controls for system resilience/capacity, thresholds and limits, erroneous-order prevention, market-integrity safeguards, business continuity, testing and monitoring.

**ODEIQurbanOS implication:** make pre-trade authorization independent of strategies and AI; record algorithm/configuration versions; test order paths and failure modes; implement kill/suspend authority and resilient recovery before any live gateway is considered. Sources: [ESMA supervisory briefing (26 February 2026)](https://www.esma.europa.eu/press-news/esma-news/esma-issues-supervisory-briefing-algorithmic-trading) and [MiFID II Article 17](https://www.esma.europa.eu/publications-and-data/interactive-single-rulebook/mifid-ii/article-17-algorithmic-trading).

### 11.3 Market-data licensing applies to AI and derived use

The London Stock Exchange's 2026 Market Data Policy Guidelines state that licensing policy applies regardless of the technology used to process data. The guidance identifies derived-data creation, real-time data use in trading and non-trading applications, redistribution and AI-related use as licensable use cases. It discusses technical entitlement controls, unique user/device scope, monitoring and audit, and restrictions relevant to third-party AI systems. CME Group's derived-data programme similarly requires customers to scope data sources, datasets, derived works and distribution and to execute the appropriate agreement.

**ODEIQurbanOS implication:** implement purpose-specific rights for display, non-display, derived analytics, redistribution, model training/inference and third-party processing. Store agreement/product identifiers, permitted users/devices, geography, effective dates, retention, evidence and usage metering. Never infer AI/ML or redistribution permission from ordinary API access. Sources: [LSE Market Data Policy Guidelines 2026](https://docs.londonstockexchange.com/sites/default/files/documents/market-data-policy-guidelines-2026_1.pdf) and [CME Group Derived Data](https://www.cmegroup.com/market-data/browse-data/derived-data.html).

### 11.4 Uganda regulated-activity perimeter

Section 50 of Uganda's Capital Markets Authority Act lists capacities requiring approval under the Act, including stock broker, dealer, commodities exchange/broker, investment adviser, fund manager, custodian, underwriter and market adviser. Whether any ODEIQurbanOS feature falls within a regulated activity depends on the actual entity, service, customer, instrument, funds/assets flow and operating model; a software platform label does not resolve that question.

**ODEIQurbanOS implication:** maintain a feature-by-feature Uganda legal-perimeter assessment and obtain qualified local advice and CMA engagement where appropriate before offering regulated services. Keep dealing, investment advice, fund management, custody and live order routing disabled until their specific legal and operational gates are satisfied. Source: [Capital Markets Authority Act, section 50 (ULII)](https://ulii.org/en/akn/ug/act/statute/1996/1/eng%402023-12-31).

### 11.5 Research conclusions translated into engineering controls

| Research evidence | Engineering requirement | Verification artifact |
|---|---|---|
| Agentic AI adoption is rising, but governance and operational risks remain | Least-privilege tools, human approval boundaries, model inventory and audit | AI governance tests, tool-policy tests, incident records |
| Algorithmic trading oversight emphasises controls, testing and resilience | Independent pre-trade risk, order thresholds, kill/suspend, versioned release and recovery | Risk decision contract, order-state tests, resilience evidence |
| Market-data rights depend on use and distribution | Dataset-purpose entitlements including AI, derived data and redistribution | Licence registry, entitlement decisions, access/usage audit |
| Uganda Act specifies approved market activities | Jurisdiction-by-feature release gate | Qualified legal assessment, CMA correspondence/approval where applicable |

The global research baseline remains a research and architecture input. No provider, exchange, broker, legal entity, cloud stack or regulated operating model is selected or approved by this research refresh.


## 12. Global research refresh — 24 December 2026

This refresh adds current cross-market evidence and translates it into platform requirements. It does not replace jurisdiction-specific legal advice, provider agreements or approved product requirements.

### 12.1 AI adoption: operational productivity first, governed autonomy later

The Cambridge Centre for Alternative Finance's 2026 Global AI in Financial Services Report, produced with BIS, IMF, WEF, IDB, CGAP and other partners, reports that current deployments concentrate on internal operations: process automation (79%), data visualisation (75%), software engineering (75%) and data/knowledge management (69%). Data quality, completeness, talent, legacy architecture and data-sharing restrictions remain major barriers. The report also highlights privacy, accountability and human oversight as areas of broad agreement.

The September 2026 IIF-EY survey of 65 financial institutions across eight regions identifies GenAI and agentic AI adoption, ROI and cost pressures, formal risk management, third-party model validation and layered governance as key themes.

**ODEIQurbanOS implication:** prioritise AI for engineering, research workflows, reporting and operational support first. Require model inventory, evaluation, purpose limitation, scoped tools, data-rights checks, independent authorization for consequential actions, human oversight, audit and rollback. Do not grant an agent direct access to credentials, payment/custody functions, policy overrides or live order submission.

Sources: [CCAF 2026 Global AI in Financial Services Report](https://www.jbs.cam.ac.uk/faculty-research/centres/alternative-finance/publications/2026-global-ai-in-financial-services-report/); [IIF-EY 2026 Global Annual Survey](https://www.iif.com/Publications/ID/6722/2026-IIF-EY-Global-Annual-Survey-Report-on-AI-Use-in-Financial-Services).

### 12.2 Algorithmic trading: AI changes require controlled validation

ESMA's February 2026 supervisory briefing explicitly addresses AI in algorithmic trading, including the risk that repeated small model recalibrations can accumulate into material output changes without adequate testing. It points to annual self-assessment and validation, governance/accountability, business continuity and explainability expectations under the existing RTS 6 framework.

**ODEIQurbanOS implication:** version models, prompts, strategies, parameters, datasets and execution configurations; bind every approval to exact artifact digests; require regression and stress testing after changes; maintain independent kill/suspend authority and a full decision trail. Strategy/AI output remains a proposal until an independent control boundary authorizes it.

Source: [ESMA Supervisory Briefing on Algorithmic Trading in the EU (February 2026)](https://www.esma.europa.eu/sites/default/files/2026-02/ESMA74-1505669079-10311_Supervisory_Briefing_on_Algorithmic_Trading_in_the_EU.pdf).

### 12.3 ICT third-party concentration and operational resilience

DORA requires financial entities within its scope to remain responsible for compliance when relying on ICT providers, manage third-party ICT risk proportionately, and maintain records of contractual ICT arrangements. EBA's 2026 risk assessment also connects AI deployment with DORA oversight, incident reporting and resilience testing, and flags risks from highly capable models in cybersecurity.

**ODEIQurbanOS implication:** maintain a provider/service inventory, criticality classification, data-location and subprocessor map, contractual rights, incident escalation, concentration analysis, exit strategy and tested recovery. Treat cloud, model, data, identity, broker and payment dependencies as distinct critical-service relationships. Confirm DORA applicability to each entity and service rather than assuming it applies universally.

Sources: [DORA, Article 28 and Chapter V](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A32022R2554); [EBA Risk Assessment Report, June 2026](https://www.eba.europa.eu/publications-and-media/publications/risk-assessment-report-june-2026).

### 12.4 Market-data and AI rights

The 2026 LSE Market Data Policy Guidelines clarify that licensable uses are technology-agnostic and include derived-data creation, real-time use in trading/non-trading applications, redistribution and AI/ML use. The guidance calls for technical entitlement controls, monitoring and audit, and addresses third-party AI processing where customers lack control over the data.

**ODEIQurbanOS implication:** the OQ-05 entitlement model must separate display, non-display, derived analytics, redistribution, model training, inference and third-party processing rights. Each entitlement needs source/product, contract, purpose, user/device, territory, term, retention, downstream distribution and audit evidence. Provider/API access alone is not evidence of permission.

Source: [London Stock Exchange Market Data Policy Guidelines 2026](https://docs.londonstockexchange.com/sites/default/files/documents/market-data-policy-guidelines-2026_1.pdf).

### 12.5 Uganda market-entry and regulated-activity gate

The Uganda CMA's published list of licensed firms states that section 50(1) prohibits engaging in listed regulated capacities without the relevant licence or approval. The CMA identifies itself as the statutory authority for a fair, efficient and orderly capital markets industry.

**ODEIQurbanOS implication:** complete a Uganda feature-by-feature perimeter assessment covering advice, dealing, order routing, fund/portfolio management, custody, marketplace distribution and customer asset flows. Obtain qualified local legal advice and engage the CMA where appropriate before launch. Software development and synthetic paper simulation can proceed separately; regulated services and real-money operations remain disabled until their specific approvals and operating controls are evidenced.

Sources: [Uganda Capital Markets Authority — Licensed Firms](https://cmauganda.co.ug/licensed-firms-2/); [Capital Markets Authority Act, section 50 (ULII)](https://ulii.org/en/akn/ug/act/statute/1996/1/eng%402023-12-31).

### 12.6 Updated cross-ecosystem delivery implications

| Ecosystem capability | Research-driven requirement | Current repository evidence / next gap |
|---|---|---|
| AI Quant and agents | Layered governance, tool scopes, evaluation, human oversight and third-party model controls | Governance contract exists; runtime, model registry and monitoring remain absent |
| Market data and intelligence | Purpose-based licensing, lineage, quality, entitlements and AI-use restrictions | Entitlement contract exists; licensed provider agreements and enforcement remain absent |
| Research and strategy | Reproducible data/model/parameter versions and change validation | Research/strategy contracts and synthetic backtesting exist; production experiment platform remains absent |
| Algorithmic execution | Independent pre-trade authorization, versioned algorithms, kill/suspend and validation | Paper risk and OMS foundations exist; live gateway remains disabled |
| Portfolio and ledger | Immutable source lineage, balanced journals, scope-isolated trial balance and reconciliation | Synthetic position/valuation and journal/trial-balance foundations exist; durable accounting and reconciliation remain absent |
| Treasury and settlement | Separate financial domains, independent confirmations and settlement-break workflows | Architecture contract only; no payment, custody or settlement execution |
| Security and resilience | Provider inventory, least privilege, incident response, recovery and exit testing | Partial identity/audit foundation; production controls and exercises remain outstanding |
| Uganda and global regulatory scope | Entity/service/jurisdiction mapping and release gates | Research baseline only; legal assessment and approvals remain outstanding |

No research finding constitutes approval to launch a regulated activity, use a provider's data, deploy an AI model with customer data, or connect live trading.


## 13. EU ICT and broader third-party risk — EBA final guidelines, 18 September 2026

The European Banking Authority published final Guidelines on the management of third-party risk on 18 September 2026. The guidelines focus on third-party arrangements supporting critical or important functions and cover the lifecycle of third-party arrangements: risk assessment and due diligence, contracting, subcontracting, ongoing monitoring, documentation and exit strategies. The EBA describes the framework as aligned with DORA and notes a two-year transitional period.

**ODEIQurbanOS implications:**
- Maintain a service-level register for every ICT and non-ICT provider, including service owner, legal entity, function supported, criticality, data classification, processing locations, subcontractors and concentration dependencies.
- Distinguish a provider from each service it supplies; assess criticality and impact at the service/function level rather than relying only on vendor-wide labels.
- Require due diligence and documented risk acceptance before onboarding, with contract clauses for security, access/audit, incident notification, subcontracting, continuity, data return/deletion and termination.
- Track material subcontractor changes, concentration and substitutability; maintain tested exit and portability plans for critical services.
- Monitor service performance, incidents, control evidence and unresolved remediation throughout the contract lifecycle.
- Map applicability by legal entity and regulated activity. The EBA guidelines are not a blanket declaration that every ODEIQurbanOS entity or service is within scope.

**Affected platform areas:** OQ-01/OQ-03 provider registry and governance; OQ-04 compliance evidence; OQ-09 model and AI service providers; OQ-16 broker/exchange connectivity; OQ-22 developer/cloud services; MAC/MAD provider inventory, approval and incident dashboard; cross-cutting security, resilience and procurement controls.

**Acceptance evidence:** approved provider/service inventory; criticality and concentration assessments; completed due diligence; executed contracts and subprocessor register; incident and performance monitoring; tested continuity/exit evidence; accountable owner and periodic reassessment.

Official source:
- European Banking Authority, [Final Guidelines on the management of third-party risk (18 September 2026)](https://www.eba.europa.eu/publications-and-media/press-releases/eba-publishes-its-final-guidelines-management-third-party-risk-delivering-more-proportionate-and)

This research update does not establish legal applicability, compliance or provider approval. It does not change the module register or production module count.


## 14. ESMA 2027 Common Supervisory Action on AI in investment services — announced 1 December 2026

On 1 December 2026, ESMA announced that it and national competent authorities will conduct a Common Supervisory Action during 2027 examining firms' use of AI and other innovative technologies when providing investment services. The announced scope covers (1) AI use in investment services, including chatbots, virtual assistants and tools supporting investment or portfolio decisions; (2) governance and oversight, including accountability, approval, monitoring, staff training and oversight of third-party/public AI tools; and (3) risks and safeguards, including inaccurate or misleading outputs, bias and appropriate human oversight.

**ODEIQurbanOS implications:**
- Maintain a use-case inventory for each AI feature, recording whether it is internal support, customer-facing, research assistance, decision support or capable of influencing investment/portfolio decisions.
- Bind each use case to an accountable business owner, model/provider, approved purpose, data classification, user population, jurisdiction and risk tier.
- Require pre-deployment approval, testing, output monitoring, incident escalation, periodic reassessment and documented retirement/change control.
- For customer-facing assistants, test misleading statements, unsupported performance claims, hallucinations, inappropriate personalization and escalation to qualified human staff.
- For AI decision-support, preserve input/output provenance, model/version, retrieved evidence, user overrides and the independent control decisions that constrain downstream actions.
- Maintain provider due diligence and controls for public or third-party AI tools; prohibit unauthorized disclosure of confidential, personal or licensed market data.
- Define meaningful human oversight and intervention routes for use cases that may affect investment or portfolio decisions; an advisory label alone is not a control.
- Ensure OQ-18 risk decisions, OQ-04 compliance controls and identity/permission checks remain independent of AI output.

**Affected platform areas:** OQ-04 Compliance & Governance; OQ-09 AI Quant; OQ-17 Portfolio; OQ-18 Risk; OQ-22 Developer Platform; MAC/MAD model inventory, use-case approvals, incident evidence and monitoring; cross-cutting identity, privacy, third-party risk and audit.

**Acceptance evidence:** AI use-case register; approved model/provider inventory; risk-tier and jurisdiction mapping; pre-deployment evaluation; accountable owner and human-oversight design; monitored production metrics; incident and complaint records; third-party due diligence; retrievable decision and change history.

**Scope qualification:** ESMA's announcement describes a supervisory action planned for 2027. It is not itself a new standalone technical standard and does not establish that every ODEIQurbanOS use case or legal entity is subject to MiFID II. Applicability must be determined by actual services, entity status and jurisdiction.

Official source:
- European Securities and Markets Authority, [ESMA and national authorities examine the use of AI in investment services (1 December 2026)](https://www.esma.europa.eu/press-news/esma-news/esma-and-national-authorities-examine-use-ai-investment-services)

Related global evidence:
- The 2026 IIF-EY survey of 65 institutions across eight regions reports measurable AI benefits and describes more formal, layered governance accompanying adoption. See [IIF-EY, Financial Firms Accelerate AI Adoption as Experience Compounds (18 September 2026)](https://www.iif.com/About-Us/Press/View/ID/6724/Financial-Firms-Accelerate-AI-Adoption-as-Experience-Compounds).


## 15. Cross-jurisdiction AI governance developments — October–December 2026

The late-2026 supervisory picture is converging on lifecycle governance, bounded agent autonomy, accountability, third-party dependencies, customer protection, testing, incident response and operational resilience. These are separate jurisdictional instruments and should not be collapsed into one global legal obligation.

### Singapore — MAS AI Risk Management Guidelines (7 October 2026)

MAS issued its *Guidelines on Artificial Intelligence Risk Management for Financial Institutions* on 7 October 2026. The official publication states that the Guidelines apply to all financial institutions within its stated perimeter and all forms of AI, with risk-proportionate implementation; they take effect on 7 October 2027. MAS describes expectations for AI risk management across different institutional profiles and use scales.

**ODEIQurbanOS implications:** maintain a jurisdiction-specific applicability assessment; AI inventory and materiality assessment; board/senior-management accountability; lifecycle risk controls; third-party AI oversight; incident monitoring; and evidence of the institution's capability to manage the systems it deploys. Treat the published effective date as a planning milestone, not as evidence that ODEIQurbanOS itself is within scope.

Official sources:
- [MAS Guidelines on Artificial Intelligence Risk Management for Financial Institutions (7 October 2026)](https://www.mas.gov.sg/regulation/guidelines/guidelines-on-artificial-intelligence-risk-management-for-financial-institutions)
- [MAS media release on responsible AI adoption (7 October 2026)](https://www.mas.gov.sg/news/media-releases/2026/mas-sets-out-supervisory-expectations-on-responsible-ai-adoption-by-financial-institutions)

### India — RBI Guidance on Responsible Adoption of AI (10 December 2026)

The Reserve Bank of India published its *Guidance on Responsible Adoption of Artificial Intelligence in the Financial Sector, 2026* on 10 December 2026. The RBI describes a principle-based framework addressing institutional AI strategy and policy, experimentation, AI lifecycle management, third-party AI and dependencies, evolving capabilities, customer protection, security and resilience, monitoring and independent oversight. It is guidance for entities in the Indian financial-sector AI value chain; it does not replace their existing legal obligations.

**ODEIQurbanOS implications:** include AI suppliers and other value-chain participants in provider risk mapping; explicitly define agent autonomy and allowed tools/actions; implement human approval thresholds for consequential actions; test customer harm and security scenarios; and maintain independent monitoring and intervention. These are useful design controls, but legal applicability is limited by the RBI guidance's scope and relevant Indian entity/service relationships.

Official sources:
- [RBI press release — Guidance on Responsible Adoption of AI (10 December 2026)](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64170)
- [RBI Notification RBI/2026-27/327 — RAAI Guidance (10 December 2026)](https://rbi.org.in/Scripts/NotificationUser.aspx?Id=13782&Mode=0)

### United Kingdom — Bank of England/FCA AI survey and financial stability analysis (November 2026)

The Bank of England's November 2026 Financial Stability Report summarizes the 2026 BoE/FCA survey: 86% of respondent firms reported using AI, 80% had deployed AI agents, and 94% expected to do so within 12 months. The report stresses that most reported AI systems were assessed as not high materiality and that agent autonomy remained limited in the surveyed population. It also warns that increased autonomous commercial or trading decisions could increase the speed and scale of market impacts. The report discusses risks from common providers, agent boundary violations, cyber vulnerabilities and multi-agent interactions.

**ODEIQurbanOS implications:** treat agent permissions as enforceable runtime controls rather than prompt instructions; use narrowly scoped credentials and tool allowlists; require approval for high-impact actions; log tool calls and delegated actions; apply rate/transaction limits; monitor agent-to-agent handoffs; test unauthorized-action and prompt-injection scenarios; and maintain suspend/rollback and provider-exit capabilities. Shared cloud/AI providers should be assessed for concentration and correlated outage risk.

Official source:
- [Bank of England — Financial Stability Report, November 2026](https://www.bankofengland.co.uk/financial-stability-report/2026/november-2026)

### Global market-data rights — AI-ready licensing and non-display use

LSEG announced on 8 October 2026 a partnership to expose structured licensing inventory, permissions and billing history through programmatic interfaces, including an MCP interface for AI assistants. This is a signal that licensing records themselves are becoming machine-readable operational data. The LSE 2026 Market Data Policy Guidelines state that licensing applies technology-neutrally to AI use and discuss derived data, non-display use, redistribution and technical entitlement controls. Cboe's market-data policy describes enterprise-derived uses that include AI/ML/LLM systems and non-display use cases such as risk, OMS, portfolio valuation and AI access to data.

**ODEIQurbanOS implications:**
- Extend provider agreements and entitlements into a machine-readable rights registry: provider, agreement, dataset, venue, geography, permitted purpose, subject/device, display/non-display, AI inference, AI training, derived-data and redistribution rights.
- Do not assume that a right to display data grants rights to train, fine-tune, ground or expose data to third-party models.
- Evaluate each data flow into AI tools, including retrieval and embeddings, against the governing provider agreement.
- Enforce permissions at the service/device/user boundary, record usage and preserve audit evidence.
- Distinguish licensed source data from derived outputs and downstream redistributed data.
- Support provider-specific restrictions and expiry/revocation, rather than encoding one universal licensing assumption.

Official sources:
- [LSEG — AI-ready market-data licensing intelligence (8 October 2026)](https://www.lseg.com/en/about-us/new-at-lseg/making-market-data-administration-simpler-with-ai-ready-licensing-intelligence)
- [London Stock Exchange — Market Data Policy Guidelines 2026](https://docs.londonstockexchange.com/sites/default/files/documents/market-data-policy-guidelines-2026_1.pdf)
- [Cboe — Market Data Policies](https://cdn.cboe.com/resources/membership/Market_Data_Policies.pdf)

### Research conclusions for the ODEIQurbanOS architecture

1. AI governance needs a lifecycle inventory and jurisdiction-aware applicability record, not only model-level metadata.
2. Agent permissions must be bounded by identity, tenant, workspace, purpose, tool and action, with independently enforced approval for consequential operations.
3. Human oversight requires real intervention mechanisms: pause, revoke, suspend, rollback and escalation.
4. Provider concentration and third-party AI dependencies belong in operational resilience and exit planning.
5. Market-data rights must be checked for the precise use (display, non-display, research, inference, training, derived data or redistribution) at the point of access.
6. Logs and evidence should connect model/version, data provenance, tool call, actor, approval, decision and outcome without exposing secrets or licensed data unnecessarily.

**Scope qualification:** the MAS guidelines, RBI guidance, BoE/FCA survey and exchange policies have different legal effects, entity perimeters and effective dates. They inform product controls and jurisdiction-specific assessment; none establishes that all obligations apply to every ODEIQurbanOS deployment.


## 16. UK 2026 AI supervisory evidence — deployment autonomy, monitoring and concentration

The Bank of England and FCA published their 2026 survey of AI in UK financial services on 26 October 2026. The survey reports that 86% of responding firms currently use AI. It reports AI agents deployed at 80% of respondent firms, with another 14% planning deployment over the following 12 months. These are survey respondent figures, not estimates for all financial institutions or all global firms.

The survey's autonomy breakdown is more important for architecture than the headline adoption rate: respondents reported broad autonomy in only 2% of deployed agent use, while decision-support use was reported by 80%. The report also identifies unevenness in post-deployment controls: ongoing monitoring, leakage testing and periodic review/recertification were each reported by around half of respondents. Third-party AI oversight and vendor model risk management were among the most commonly reported governance challenges.

The Bank/FCA AI Consortium's 2026 report further warns that agentic systems can chain planning, tool selection, memory, credentials and actions faster than conventional human oversight can intervene. It recommends assurance across the wider AI model system, not merely the underlying model. Deployment should be restricted, redesigned or deferred where testing, monitoring, intervention and fallback cannot be demonstrated.

The FCA's updated good-practice publication (19 October 2026; updated 1 December 2026) reinforces that existing regulatory expectations continue to apply to firms' AI use and highlights safety/security/robustness, fairness/transparency, accountability/governance, and contestability/redress.

### Engineering implications

- Record autonomy level explicitly for each agent and each permitted action; do not infer authority from the model or tool name.
- Keep default ODEIQurbanOS agent behavior in research/decision-support mode. Any constrained execution requires a separately approved policy, authenticated identity, scoped tool, independent risk decision and auditable approval.
- Monitor the entire deployed system: model version, prompts/instructions, planning, tool catalogue, inter-agent messages, memory, credentials, permissions, data sources and external service dependencies.
- Require pre-deployment and material-change testing, canary/rollback controls, live monitoring, leakage testing, periodic recertification and incident playbooks.
- Maintain provider concentration, substitutability, outage, exit and fallback evidence for hosted models, cloud and critical data suppliers.
- Provide an immediate stop/revoke path for agent credentials and tool permissions. A human-approval label is not sufficient if intervention cannot stop chained actions.

### Official sources

- Bank of England and FCA, [Artificial intelligence in UK financial services — 2026](https://www.bankofengland.co.uk/report/2026/artificial-intelligence-in-uk-financial-services-2026), published 26 October 2026.
- Bank of England, [Artificial Intelligence Consortium Report 2026](https://www.bankofengland.co.uk/report/2026/artificial-intelligence-consortium-report-2026), published December 2026.
- FCA, [AI in financial services: good practice and areas for improvement](https://www.fca.org.uk/publications/good-poor-practice/ai-financial-services), published 19 October 2026; updated 1 December 2026.

**Scope qualification:** these are UK supervisory and industry evidence sources. The survey describes responding firms and is not a global market census. Legal obligations must be mapped to the regulated entity, actual activity and applicable jurisdiction.


---

## 2026-12-24 research refresh — agentic AI, market-data rights and operational resilience

**Review date:** 24 December 2026. This section adds official supervisory, regulator and exchange-policy evidence to the global research baseline. It does not replace jurisdiction-specific legal analysis.

### 1. Agentic AI governance is moving from model controls to whole-system controls

The Bank of England's December 2026 AI Consortium report says agentic systems can plan, select tools, access data and act across connected systems without human approval at every step. It recommends deployment only where testing, monitoring, intervention and fallback are demonstrably effective; otherwise firms should restrict, redesign or defer the use case. The Bank's November 2026 Financial Stability Report also highlights multi-agent interaction, misalignment, observability and responsibility risks.

The Financial Stability Board's final October 2026 sound-practices report sets out 12 practices spanning board oversight, governance, lifecycle risk assessment, data management, explainability, performance evaluation, human oversight, cyber/ICT and third-party AI dependencies. RBI's 10 December 2026 responsible-AI guidance is voluntary and non-prescriptive, but recommends defining agent autonomy, limiting tool/data/system permissions and specifying actions that require human approval. The FCA has also emphasized continuous assurance, agent identity, delegated authority and accountability for agentic finance.

**ODEIQurbanOS design consequences**
- Model an agent as a principal with a distinct identity, delegated authority, policy scope and revocation path.
- Record each action's autonomy tier, reversibility, materiality and independent approval requirement.
- Govern planning, tool connections, inter-agent communication, memory, credentials, data and runtime configuration as one AI system.
- Test for chained tool misuse, prompt injection, privilege escalation, data leakage, stale context and correlated multi-agent failure.
- Require continuous monitoring, kill/revoke, rollback, incident evidence and a safe fallback.

### 2. Market-data licensing must be enforced at the use-case boundary

The London Stock Exchange's 2026 Market Data Policy Guidelines state that existing licensing policies apply regardless of the technology or delivery mechanism; AI/ML use may fall under licensable non-display or derived-data activities. Its policy describes technical entitlement controls and auditability for data used in AI tools, and calls out third-party hosted AI where the customer lacks technical control.

Cboe's market-data policies expressly identify algorithmic trading, order routing, risk analytics, portfolio valuation, LLM/MCP ingestion and model training as possible non-display uses. LSEG's October 2026 licensing-intelligence initiative shows a market direction toward structured, API-accessible licensing and invoice data.

**ODEIQurbanOS design consequences**
- Extend entitlement checks beyond screen display to research, backtest, non-display trading, AI inference, AI training, derived data, export and redistribution.
- Bind entitlement to provider, agreement, dataset, venue, geography, subject/device/service, use case and effective period.
- Track source lineage and derived-data lineage, usage metering, permitted model retention and redistribution restrictions.
- Treat MCP/agent access as a controlled data-use pathway, not an exemption from licensing.
- Never infer rights from a provider API key or from technical ability to retrieve data.

### 3. Algorithmic trading and operational resilience

ESMA's 26 February 2026 supervisory briefing focuses on pre-trade controls, governance, testing and outsourcing in algorithmic trading, including AI considerations. MiFID II Article 17 requires effective systems and risk controls, trading thresholds and limits, resilience, monitoring, testing and business continuity for firms engaging in algorithmic trading.

DORA requires covered financial entities to maintain a documented ICT-risk management framework, governance, detection, incident management, continuity, recovery and third-party ICT risk controls. Applicability depends on the legal entity and regulated activity; ODEIQurbanOS must support control evidence without claiming every deployment is in DORA scope.

**ODEIQurbanOS design consequences**
- Separate pre-trade risk authorization from strategy logic, model output and OMS state transitions.
- Require order/quote throttles, fat-finger controls, duplicate suppression, price/size/notional bands, kill switches and deterministic recovery.
- Make test evidence, deployment version, change approval, incident records and recovery drills traceable.
- Inventory critical suppliers and service dependencies; maintain exit, portability and fallback plans.

### 4. Uganda and regional entry-point research

Uganda CMA public material emphasizes that investment advisers, securities brokers, fund managers and other capital-markets operators must hold the relevant licence or approval for regulated activities. The Bank of Uganda's National Payment Systems regulatory sandbox is specifically a payments-space mechanism under the National Payment Systems Act 2020; it is not a blanket exemption for securities or investment services.

**ODEIQurbanOS design consequences**
- Define the legal entity, service perimeter, client type, instrument, custody model and execution role before offering regulated functionality in Uganda.
- Keep payments functionality separate from securities dealing, investment advice, fund management and custody.
- Use sandbox pathways only for the relevant authority and activity; do not assume a payment sandbox authorizes capital-markets activity.
- Obtain local legal/compliance review before onboarding clients, routing live orders, providing advice, managing assets or holding client funds.

### 5. Official source register

- Bank of England, [Artificial Intelligence Consortium Report 2026](https://www.bankofengland.co.uk/report/2026/artificial-intelligence-consortium-report-2026), December 2026.
- Bank of England, [Financial Stability Report — November 2026](https://www.bankofengland.co.uk/financial-stability-report/2026/november-2026), November 2026.
- Financial Stability Board, [Sound Practices for the Responsible Adoption of AI](https://www.fsb.org/2026/10/fsb-finalises-sound-practices-for-the-responsible-adoption-of-artificial-intelligence-ai/), 15 October 2026.
- Reserve Bank of India, [Guidance on Responsible Adoption of Artificial Intelligence in the Financial Sector](https://rbi.org.in/Scripts/NotificationUser.aspx?Id=13782&Mode=0), 10 December 2026.
- FCA, [Building the future of finance in the age of AI](https://www.fca.org.uk/news/speeches/building-future-finance-age-ai), 2026.
- London Stock Exchange, [Market Data Policy Guidelines 2026](https://docs.londonstockexchange.com/sites/default/files/documents/market-data-policy-guidelines-2026_1.pdf), effective 1 January 2026.
- Cboe, [Market Data Policies](https://cdn.cboe.com/resources/membership/Market_Data_Policies.pdf), current policy document.
- LSEG, [AI-ready market data licensing intelligence](https://www.lseg.com/en/about-us/new-at-lseg/making-market-data-administration-simpler-with-ai-ready-licensing-intelligence), 8 October 2026.
- ESMA, [Supervisory briefing on algorithmic trading](https://www.esma.europa.eu/press-news/esma-news/esma-issues-supervisory-briefing-algorithmic-trading), 26 February 2026.
- EUR-Lex, [Digital Operational Resilience Act — Regulation (EU) 2022/2554](https://eur-lex.europa.eu/eli/reg/2022/2554/oj).
- Uganda CMA, [Warning against fraudulent and unlicensed financial schemes and operators](https://cmauganda.co.ug/2020/09/28/warning-against-fraudulent-and-unlicensed-financial-schemes-and-operators/).
- Bank of Uganda, [Financial Infrastructure and Innovation — Regulatory Sandbox](https://bou.or.ug/financial_infrastructure_innovation).

**Source classification:** legislation/regulatory rules (e.g. DORA and MiFID II) must be distinguished from supervisory briefings, voluntary guidance, regulator speeches, survey findings and exchange/provider contract policies. Exchange licensing terms are contractual conditions, not generally applicable legislation. All conclusions require activity- and entity-specific legal review.


## 10. Global research refresh — 24 December 2026 (additional primary-source review)

This supplemental review adds late-2026 official materials relevant to AI governance, market-data licensing, autonomous financial operations and Uganda's regulatory landscape. These materials are research inputs, not evidence of ODEIQurbanOS authorization or provider approval.

### 10.1 Financial Stability Board — responsible AI practices

The Financial Stability Board's final report of 15 October 2026 sets out 12 sound practices grouped around enterprise governance and lifecycle risk management. The themes include clear board/senior-management accountability, defined roles, AI risk integration, use-case materiality assessment, data governance, explainability, performance evaluation, human oversight, cyber/ICT risk and third-party dependencies.

**Engineering consequences:** OQ-09 should maintain an inventory of AI use cases and model/system dependencies; attach risk classification, accountable owner, permitted purpose and evaluation evidence; enforce change approvals and monitoring; and provide a reversible disable/suspend path for agent tools and models. These controls must apply to the complete AI model system, including data pipelines, prompts, retrieval, tools, memory, providers and downstream actions.

Source: FSB, *Finalises sound practices for the responsible adoption of AI* (15 October 2026): https://www.fsb.org/2026/10/fsb-finalises-sound-practices-for-the-responsible-adoption-of-artificial-intelligence-ai/

### 10.2 Bank of England — AI systems with autonomy and edge-case risks

The Bank of England's 2026 AI Consortium Report describes cases where conventional governance may not produce sufficient evidence, monitoring or control for systems whose behaviour changes dynamically or whose actions can occur faster than conventional oversight. It supports deployment only where testing and proportionate controls can be demonstrated; otherwise use should be restricted, redesigned or deferred.

**Engineering consequences:** agent autonomy must be a separately governed permission, not an incidental property of model choice. Require pre-deployment scenario testing, tool-call traceability, bounded action budgets, live intervention, kill/suspend controls, fallback procedures and evidence that controls work under failure and adversarial conditions.

Source: Bank of England, *Artificial Intelligence Consortium Report 2026*: https://www.bankofengland.co.uk/report/2026/artificial-intelligence-consortium-report-2026

### 10.3 Singapore MAS — AI risk management across use cases

MAS issued its Guidelines on AI Risk Management for Financial Institutions on 7 October 2026. The official announcement describes an approach covering AI inventories, use-case materiality, data governance, testing, human oversight, cybersecurity, monitoring, change management and third-party AI. MAS states the guidelines take effect on 7 October 2027.

**Engineering consequences:** maintain both an enterprise AI inventory and per-use-case records; document materiality and residual risk; test model and system performance; record human oversight and escalation; and assess third-party model suitability and assurance. The guidelines are applicable to institutions within MAS' remit, not automatically to every software provider or jurisdiction.

Source: MAS, *MAS Sets Out Supervisory Expectations on Responsible AI Adoption by Financial Institutions* (7 October 2026): https://www.mas.gov.sg/news/media-releases/2026/mas-sets-out-supervisory-expectations-on-responsible-ai-adoption-by-financial-institutions

### 10.4 Exchange data policies — AI and non-display use

The LSE's 2026 Market Data Policy Guidelines state that existing policies apply regardless of the technology used to process data and identify AI use, derived-data creation, real-time trading/non-trading applications and redistribution as licensable use cases. They also describe technical entitlement controls and auditability for AI environments.

Cboe's 2026 market-data policy materials identify AI/ML/LLM training and operation, facilitating data transmission to LLMs, automated trading, order routing, risk analytics and portfolio valuation as potential non-display use cases, subject to the applicable policy and product terms.

**Engineering consequences:** OQ-05/OQ-06 need purpose-specific entitlement decisions and auditable usage evidence. A data connection or API credential must never be treated as proof of permission for a specific use. Separate display, research, backtest, inference, training, automated execution, derived-data and redistribution rights. The actual contract, venue, product, customer and use case determine the permission.

Sources:
- London Stock Exchange, *Market Data Policy Guidelines 2026*: https://docs.londonstockexchange.com/sites/default/files/documents/market-data-policy-guidelines-2026_1.pdf
- Cboe, *Market Data Policies*: https://cdn.cboe.com/resources/membership/Market_Data_Policies.pdf
- LSE Market Data Licensing: https://www.londonstockexchange.com/en/markets-products/market-data/market-data-licensing

### 10.5 Uganda — distinguish capital-markets and national-payment-system sandboxes

Uganda CMA announced its capital-markets Regulatory Sandbox Rules in October 2025. Bank of Uganda separately describes its Regulatory Sandbox under section 16 of the National Payment Systems Act, 2020, for limited-scale supervised testing of eligible payment-system innovations.

**Engineering consequences:** OQ-04 must maintain separate legal-perimeter assessments for capital-markets services and payment-system services. A sandbox framework in one remit is not blanket authorization for brokerage, investment advice, custody, exchange activity or payment services outside its scope. Any sandbox participation requires its own eligibility assessment, regulator engagement and conditions.

Sources:
- Uganda CMA, *CMA Launches Regulatory Sandbox to Accelerate Fintech Innovation* (8 October 2025): https://cmauganda.co.ug/2025/10/08/cma-launches-regulatory-sandbox-to-accelerate-fintech-innovation/
- Bank of Uganda, *Financial Infrastructure and Innovation — Regulatory Sandbox*: https://bou.or.ug/financial_infrastructure_innovation

### 10.6 DFSA — agentic AI in regulatory workflows

The DFSA announced on 11 December 2026 that it is deploying purpose-built agents across regulatory functions, including rulebook navigation, screening support and structured risk assessment. Its announcement describes controlled-source operation, references to supporting regulatory material and augmentation rather than replacement of human expertise.

**Engineering consequences:** retrieval-grounded research agents should cite the exact authoritative source and passage; screening and risk-support agents should present evidence and uncertainty rather than make final regulated decisions; and the workflow must retain accountable human review.

Source: DFSA, *Advances AI-enabled regulation with deployment of Agentic AI across regulatory functions* (11 December 2026): https://dfsaen.thomsonreuters.com/rulebook/11-december-2026-dfsa-advances-ai-enabled-regulation-deployment-agentic-ai-across

### 10.7 Updated research-to-engineering priorities

| Research finding | Engineering response | Modules |
|---|---|---|
| AI model-system governance and third-party dependencies | AI inventory, risk classification, evaluation evidence, change approval, tool revocation | OQ-09, OQ-02, MAC |
| Autonomous actions can outpace oversight | Explicit autonomy grants, action budgets, live intervention, fallback and kill controls | OQ-09, OQ-18, OQ-11 |
| AI and non-display use can require specific exchange licences | Purpose-specific entitlements, lineage, technical usage audit and fail-closed access | OQ-05, OQ-06, OQ-08 |
| Market-data rights vary by venue/product/use/customer | Provider-neutral rights catalogue and contract-backed policy decisions | OQ-05, OQ-06 |
| Uganda sandbox remits are distinct | Separate capital-markets and payment-system jurisdiction gates | OQ-04, OQ-20, OQ-23 |
| Regulatory agents must ground output in controlled sources | Citation-backed retrieval and human-reviewed decisions | OQ-09, OQ-04 |

The overall research baseline continues to cover all 24 modules and the ODEI ecosystem boundaries. These findings refine requirements; they do not change formal module status or grant any regulatory permission.
