# ODEIQurbanOS Roadmap

**Last audited:** 2026-12-23 (global ecosystem research and repository baseline review; see [Issue #8](https://github.com/helloinnovators3/ODEIQurbanOS/issues/8) for live repository-administration status)  
**Product baseline:** Supplied Version 1.0 and Version 2.0 blueprints are recorded in `docs/blueprints/`.  
**Current phase:** Frontend information architecture and UX prototype established; global ecosystem research and parallel delivery decomposition documented; production frontend stack and application implementation remain gated by requirements review and separate architecture decisions.  
**Active repository-administration item:** [Issue #8 — protect `main` and clean up merged work branches](https://github.com/helloinnovators3/ODEIQurbanOS/issues/8).

## Status definitions

- **Not started:** No implementation work has been verified.
- **In progress:** Work has a defined scope and active implementation or tracked execution.
- **Built:** Deliverable is merged to the default branch and its required acceptance tests pass.
- **Blocked:** A documented dependency or approval prevents safe progress.
- **Deferred:** Explicitly postponed by an approved product decision.

## Execution status

| Workstream | Status | Evidence / exit criteria |
|---|---|---|
| Repository bootstrap and documentation CI | Built | Repository governance baseline, documentation validator/tests, CI and Dependabot are present. CI is continuously validated by the [repository documentation workflow](https://github.com/helloinnovators3/ODEIQurbanOS/actions/workflows/repository-docs.yml). Consult live run history for latest pull-request and `main` results. |
| ODEIQurbanOS product blueprint | Built (documentation) | Version 1.0 and Version 2.0 source-based platform documents and index are present under [docs/blueprints](docs/blueprints/README.md). Documentation does not mean product implementation is complete. |
| Global ecosystem research and parallel delivery plan | In progress (research baseline drafted) | [Global ecosystem research](docs/architecture/GLOBAL_ECOSYSTEM_RESEARCH_AND_PARALLEL_DELIVERY.md) maps ODEI ecosystem boundaries, global data/research/execution/risk/AI/security/regulatory/commercial domains, all 24 modules, parallel workstreams, provider diligence and decision gates. Research is not legal advice, provider selection, product approval or implementation evidence. |
| Product-owner baseline approval and traceability | Blocked | Source baseline is recovered; formal approval, requirement IDs and module-level acceptance criteria still need review and sign-off. |
| 24-module registry | Built (inventory documentation) | OQ-01 through OQ-24 are registered in [MODULE_REGISTER.md](docs/MODULE_REGISTER.md). Draft acceptance criteria and proposed dependencies for all 24 modules are in [MODULE_ACCEPTANCE_CRITERIA.md](docs/MODULE_ACCEPTANCE_CRITERIA.md); product-owner, architecture and control-owner approval remains pending. |
| Draft module acceptance decomposition | Built (draft documentation) | All 24 modules have draft acceptance criteria, proposed prerequisites and shared acceptance rules; product-owner, architecture and control-owner review, owner assignment and approval remain outstanding. |
| Architecture and technology decisions | Blocked (approval gate) | [ADR 0001](docs/decisions/0001-requirements-before-stack.md) records the accepted decision not to select an application stack until product requirements and operating constraints are reviewed. |
| Frontend UX foundation and visual prototype | Built (prototype only) | [Frontend foundation](docs/frontend/FRONTEND_FOUNDATION.md) and [browser prototype](prototypes/frontend/index.html) provide six workspace perspectives and named drill-down surfaces for all 24 modules, responsive/accessibility behaviors, navigation and synthetic fixtures. No production stack, backend or live service is selected or connected; no OQ module status changes. |
| MAC and MAD | Blocked | Mandatory Version 2.0 capabilities; no application implementation verified. MAC is the configuration control plane; MAD is the evidence-derived operational dashboard. |
| OQ-09 multi-dimensional AI agent operational contract | Built (architecture-neutral contract only) | [AI Agent Operational Contract](docs/AI_AGENT_OPERATIONAL_CONTRACT.md) defines bounded orchestration, policy, autonomy, tools, evaluation and audit. No agent runtime, model provider, identity integration, tool execution service or production capability is implemented; OQ-09 remains Blocked. |
| Environment-variable registry, secret management and Vercel sync | Blocked | Inventory, secret-manager/KMS integration, approved Vercel mappings, non-production sync worker, drift detection, recovery and production approval gates remain unimplemented. |
| Demo-data manager | Blocked | MAC Turn ON, Turn OFF, Hide, Show, Seed, Reset and Remove; scoped authorization, deterministic fixtures, isolation, audit, retention and recovery remain requirements only. |
| Autonomous test orchestration | Blocked | Seed → test → verify → report → cleanup pipeline and MAD evidence integration remain unimplemented. |
| Market data, research, strategy, backtesting and paper trading | Blocked | No application implementation is verified; product baseline, module acceptance, architecture and ownership approvals remain prerequisites. |
| Risk, portfolio, ledger and compliance | Blocked | No application implementation is verified; approved requirements, independent control authority, financial boundaries, legal review and acceptance evidence are prerequisites. |
| Broker/exchange live execution | Blocked / gated | Later capability only. Provider approval, jurisdiction/legal assessment, security review and operational readiness are mandatory; live execution is not enabled. |
| Marketplace, billing, developer and institutional capabilities | Blocked | Target capabilities are documented, but product/commercial scope, architecture, integration and control-owner approvals remain prerequisites; no application implementation is verified. |
| Security, privacy, resilience and regulatory acceptance | Blocked | Product threat model, detailed controls, current jurisdiction-specific legal review, resilience tests and signed acceptance remain outstanding. |
| Repository branch protection and merged-branch cleanup | Blocked | Tracked in [Issue #8](https://github.com/helloinnovators3/ODEIQurbanOS/issues/8). Repository-admin action remains outstanding; no protections were bypassed and no branches were deleted. |
| Release and operations | Not started | Deployment, monitoring, recovery, support and operational targets require approval and implementation. |

## Module accounting

- **Total modules:** 24
- **Built:** 0
- **In progress:** 0
- **Remaining:** 24
- **Blocked:** 24

These counts describe the supplied target inventory and verified repository implementation. The 24 module definitions are documented; no application module is verified as built. The browser prototype's 24 drill-down screens do not change production module counts.

## Parallel delivery strategy

Use the workstream decomposition in the [Global Ecosystem Research and Parallel Delivery Plan](docs/architecture/GLOBAL_ECOSYSTEM_RESEARCH_AND_PARALLEL_DELIVERY.md). Research, contracts, synthetic-fixture tests and independent design work can proceed concurrently. Integration and module acceptance remain dependency- and approval-gated:

1. **Foundation A:** OQ-01 Quant Core, OQ-02 Identity & Access, OQ-03 Quant Administration.
2. **Control B:** OQ-04 Compliance & Governance and OQ-18 Risk Management Engine, with independent control authority.
3. **Data C:** OQ-05 Market Data Engine and OQ-06 Market Intelligence, with licensed-data rights.
4. **Research D:** OQ-07 Technical Analysis, OQ-08 Quant Research Lab, OQ-10 Strategy Studio and OQ-12 Arbitrage Engine.
5. **AI E:** OQ-09 AI Quant Engine, restricted to approved research/support capabilities.
6. **Simulation F:** OQ-13 Backtesting, OQ-14 Paper Trading, OQ-15 OMS and simulated OQ-11 orchestration.
7. **Gated execution G:** OQ-16 broker/exchange gateway and live OQ-11 activation only after all required gates.
8. **Finance H:** OQ-17 Portfolio, OQ-19 Quant Ledger and OQ-20 Treasury/Settlement.
9. **Commercial I:** OQ-21 Strategy Marketplace and OQ-23 Subscription/Billing.
10. **Platform J:** OQ-22 Developer Platform, OQ-24 Institutional/White Label and cross-cutting MAC/MAD.

Parallel decomposition does not mean that all modules can be safely integrated or marked In Progress before their scopes, owners, dependencies and architecture are approved. Synthetic-only, non-production contract and test work may proceed without enabling external side effects.

## Version 2.0 cross-cutting delivery register

1. Approve Version 2.0 requirements while retaining Version 1.0.
2. Define MAC/MAD architecture, roles, approval matrix and threat model.
3. Establish the 24-record OQ module registry and status evidence.
4. Implement MAD overview and module drill-down with derived calculations.
5. Implement MAC identity, privileged access and audit foundations.
6. Inventory environment variables and classify ownership, scope and sensitivity.
7. Integrate secret manager/KMS references and reviewed Vercel mappings.
8. Implement Development/Preview Vercel synchronization, retries, redacted logs, drift detection and recovery.
9. Implement MAC demo-data lifecycle and synthetic dataset catalogue.
10. Implement autonomous test orchestration and MAD evidence integration.
11. Publish module status, health, dependencies, tests and release state to MAD.
12. Complete security, resilience, regulatory and MVP acceptance reviews; live trading remains disabled by default.

## Ordered next gates

1. Review and formally approve the supplied Version 2.0 product baseline and record amendments.
2. Review and approve the draft acceptance criteria, owners and proposed dependencies for all 24 modules.
3. Complete MAC/MAD architecture, privileged access model and threat model.
4. Approve environment-variable catalogue, secret-management approach and actual hosting/project/environment mappings.
5. Define demo-data scope, lifecycle, retention, deletion/recovery and external side-effect restrictions.
6. Produce detailed architecture decisions and implement the first end-to-end research/backtesting/paper-trading vertical slice.
7. Add application CI, security, financial simulation, resilience and release gates.
8. Keep this roadmap synchronized with merged implementation and verifiable acceptance evidence.

## Change control

Update this roadmap and [MODULE_REGISTER.md](docs/MODULE_REGISTER.md) together whenever status changes. A module is Built only when working functionality is merged and its approved acceptance criteria pass with evidence. A proposed blueprint, research document, design, UI or placeholder is not implementation evidence.
