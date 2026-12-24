# ODEIQurbanOS Roadmap

**Last audited:** 2026-12-24 (global ecosystem research refresh, OQ-18 replay/release integrity, OQ-15/14/19 and MAC SQLite timeout hardening, paper OMS lifecycle and synthetic paper-ledger foundations; see [Issue #8](https://github.com/helloinnovators3/ODEIQurbanOS/issues/8) and [Issue #35](https://github.com/helloinnovators3/ODEIQurbanOS/issues/35))  
**Product baseline:** Supplied Version 1.0 and Version 2.0 blueprints are now recorded in `docs/blueprints/`.  
**Current phase:** Frontend information architecture and UX prototype established; global ecosystem research and parallel delivery decomposition documented; production frontend stack and application implementation remain gated by requirements review and a separate architecture decision.  
**Active repository-administration item:** [Issue #8 — protect `main` and clean up merged work branches](https://github.com/helloinnovators3/ODEIQurbanOS/issues/8).

## Status definitions

- **Not started:** No implementation work has been verified.
- **In progress:** Work has a defined scope and active implementation or tracked execution.
- **Built:** Deliverable is merged to the default branch and its required acceptance tests pass.
- **Blocked:** A documented dependency or approval prevents progress.
- **Deferred:** Explicitly postponed by an approved product decision.

## Execution status

### 2026-12-24 delivery reconciliation

- **Merged PR #157:** OQ-08 SQLite experiment-registry read-connection cleanup and strict finite timeout validation; Python runtime and documentation checks passed.

- **Merged PR #153:** file-backed SQLite paper-ledger persistence, transactional posting, restart-safe exact replay and deterministic trial-balance projection.
- **Merged PR #154:** file-backed SQLite synthetic paper-order acceptance, scoped uniqueness, exact replay and concurrent serialization.
- **Merged PR #155:** deterministic SQLite connection cleanup in paper-ledger posting, trial-balance and count operations, with regression coverage.
- **Merged PR #156:** append-only SQLite paper OMS lifecycle events, optimistic version checks, scoped idempotency, restart-safe state projection and concurrency regression tests.

- **Merged PR #158:** OQ-06 file-backed market-intelligence metadata registry with tenant/workspace-scoped identity, exact replay, changed-payload conflict detection, restart-safe reads and bounded listing. Metadata only; it does not ingest article bodies, verify data rights or grant licences.
- **Merged PR #160:** OQ-20 paper-only settlement instruction lifecycle with independent approval, evidence-reference requirements, version checks and terminal-state controls. It records synthetic workflow state only; it does not transfer funds/assets or connect to payment infrastructure.

These remain non-production technical foundations. PR #197 is merged with exact-head Python runtime, documentation and frontend E2E checks passing. The current OQ-02 review branch adds a revocation check directly to audited authorization before policy evaluation, with fail-closed and audit regression tests; it is not merged or counted as module acceptance. The formal 24-module register remains 0/24 production-complete, 0 formally in progress and 24 remaining/blocked.

| Workstream | Status | Evidence / exit criteria |
|---|---|---|
| Repository bootstrap and documentation CI | Built | Repository governance baseline, documentation validator/tests, CI and Dependabot are present. CI is continuously validated by the [repository documentation workflow](https://github.com/helloinnovators3/ODEIQurbanOS/actions/workflows/repository-docs.yml). Consult its live run history for the latest pull-request and `main` results; a fixed run number or commit SHA is intentionally not duplicated here because it becomes stale after the next merge. The workflow runs the validator unit tests and full project-documentation validation on pull requests and pushes to `main`. |
| ODEIQurbanOS product blueprint | Built (documentation) | Version 1.0 and Version 2.0 source-based platform documents and index are present under [docs/blueprints](docs/blueprints/README.md). Documentation does not mean product implementation is complete. |
| Market-intelligence event contract and validator | In-progress technical foundation (not module progress) | [OQ-06 foundation](docs/architecture/MARKET_INTELLIGENCE_EVENT_CONTRACT_FOUNDATION.md) adds source-rights references, source-record provenance, content digest, normalized event category, publication/observation timestamps, impact/sentiment labels, instrument/geographic scope, permitted-use metadata and retention. It validates metadata only; it does not ingest full news content, verify legal rights or provide investment recommendations. |
| Reproducible research experiment manifest and SQLite registry foundations | In-progress technical foundation (not module progress) | [Manifest foundation](docs/architecture/REPRODUCIBLE_EXPERIMENT_MANIFEST_FOUNDATION.md) validates dataset/strategy provenance and emits a deterministic research-only reproducibility key. [SQLite registry foundation](docs/architecture/SQLITE_EXPERIMENT_REGISTRY_FOUNDATION.md) adds file-backed atomic persistence, tenant/workspace-scoped uniqueness, exact-replay idempotency, conflict detection and scope-bound reads. It does not execute experiments, authenticate callers, verify provider licences or authorize orders; SQLite deployment durability and operational controls remain to be engineered. |
| Technical-indicator runtime foundation | In-progress technical foundation (not module progress) | [OQ-07 foundation](docs/architecture/TECHNICAL_INDICATORS_RUNTIME_FOUNDATION.md) implements deterministic SMA, EMA and Wilder RSI over complete, strictly ordered Decimal bars, with warm-up handling and decision-cutoff enforcement to prevent future-bar leakage. It does not fetch data, verify entitlements, or produce executable signals. |
| Market-data entitlement evaluator foundation | In-progress technical foundation (not module progress) | [Evaluator foundation](docs/architecture/MARKET_DATA_ENTITLEMENT_EVALUATOR_FOUNDATION.md) consumes trusted versioned rights decisions and binds use, provider, agreement, dataset, venue, subject, geography, tenant/workspace and effective period. It does not validate provider contracts, grant licences or meter data use. |
| Global ecosystem research and parallel delivery plan | In progress (research baseline refreshed; data-rights contract drafted) | [Global ecosystem research](docs/architecture/GLOBAL_ECOSYSTEM_RESEARCH_AND_PARALLEL_DELIVERY.md) maps ODEI ecosystem boundaries, global data/research/execution/risk/AI/security/regulatory/commercial domains, all 24 modules, parallel workstreams, provider diligence and decision gates. The [research addendum](docs/research/GLOBAL_ECOSYSTEM_RESEARCH_ADDENDUM_2026-12-23.md) includes Uganda, EU, Singapore and Australia regulatory signals, market-data licensing/AI use, EBA 2026 third-party-risk guidance and ESMA's December 2026 announcement of a 2027 AI-in-investment-services supervisory action, MAS' October 2026 AI risk-management guidelines, RBI's December 2026 responsible-AI guidance, BoE/FCA 2026 AI survey findings, and machine-readable exchange licensing/AI-use controls. The architecture-neutral [market-data entitlement v1 contract](contracts/README.md#market-data-entitlement-v1), four synthetic fixtures and fail-closed tests are committed; this is not a production service or OQ module. Legal applicability, provider rights, product approval and implementation evidence remain separate gates. |
| Tenant/workspace registry runtime foundation | In-progress technical foundation (not module progress) | [Runtime foundation](docs/architecture/TENANT_WORKSPACE_REGISTRY_RUNTIME_FOUNDATION.md) applies the OQ-01 lifecycle contract to a process-local registry with scoped idempotency, optimistic versions, independent-approval callbacks, active-parent checks, closure safeguards and audit-before-mutation. It is non-production and in-memory; durable transactions, identity/approval verification, provisioning and multi-process coordination remain outstanding. |
| Identity policy runtime foundation | Built (deterministic non-production evaluator) | [Runtime foundation](docs/architecture/IDENTITY_POLICY_RUNTIME_FOUNDATION.md) and unit tests validate trusted actor scope, tenant/workspace isolation, session/audience expiry, high-risk MFA, exact request/decision binding, fail-closed outcomes and nonce replay. An audited authorization boundary records permit/deny evidence before returning permission; its in-memory sink remains test-only. This is not authentication, durable replay protection, production policy administration or a complete OQ module; OQ-01/OQ-02/OQ-03 remain unbuilt and blocked pending provider, architecture and security approvals. |
| MAC demo-data runtime foundation | In-progress technical foundation (not module progress) | Seven lifecycle actions, tenant/workspace scope, policy/approval callbacks, canonical-command-digest-bound idempotency and optimistic state versions. PR #179 merged durable SQLite metadata persistence with WAL/FULL, BEGIN IMMEDIATE, restart-safe idempotency and cross-connection serialization; it still does not seed/delete application records or provide MAC/MAD UI. See [in-memory runtime](docs/architecture/MAC_DEMO_DATA_RUNTIME_FOUNDATION.md) and [SQLite foundation](docs/architecture/SQLITE_MAC_DEMO_DATA_FOUNDATION.md). |
| Subscription entitlement evaluator foundation | In-progress technical foundation (not module progress) | [Evaluator foundation](docs/architecture/SUBSCRIPTION_ENTITLEMENT_EVALUATOR_FOUNDATION.md) checks trusted tenant/workspace scope, explicit allow/deny, feature and geography permissions, effective windows and caller-supplied quota usage. It is a pure evaluator; it does not persist subscriptions, process payments, meter usage or reserve quotas atomically. |
| Paper risk policy runtime foundation | In-progress technical foundation (not module progress) | [Risk policy foundation](docs/architecture/PAPER_RISK_POLICY_RUNTIME_FOUNDATION.md) evaluates synthetic paper intents with fail-closed tenant/workspace, provenance, instrument allowlist, quantity and notional controls; returns a bounded independent risk decision with explicit reason codes. Aggregate synthetic exposure checks and a process-local reservation book cover gross/per-instrument limits, scoped idempotency, expiry, release and concurrency. A file-backed SQLite adapter now adds transactional cross-connection reservations, persistent scoped idempotency, expiry and release. See [SQLite reservation foundation](docs/architecture/SQLITE_PAPER_EXPOSURE_RESERVATIONS.md). This remains non-production: authoritative portfolio context, authenticated identity, tamper-evident audit, stress/liquidity controls, distributed HA and live controls remain outstanding. |
| Paper simulation runtime foundation | In-progress technical foundation (not module progress) | Isolated paper order acceptance with exact risk-intent binding, risk decision validity window, synthetic provenance, tenant scope and idempotency. No matching engine, ledger or broker connection. See [runtime foundation](docs/architecture/PAPER_SIMULATION_RUNTIME_FOUNDATION.md). |
| SQLite paper-order persistence foundation | In-progress technical foundation (not module progress) | [OQ-14 SQLite paper-order persistence](docs/architecture/SQLITE_PAPER_ORDER_PERSISTENCE_FOUNDATION.md) adds file-backed transactional acceptance, exact replay protection, changed-payload rejection, tenant/workspace scope isolation, restart recovery and concurrent idempotency tests. It remains paper-only and does not provide fills, matching, settlement or broker connectivity. |
| Paper OMS lifecycle foundation | In-progress technical foundation (not module progress) | [Lifecycle state machine](docs/architecture/PAPER_ORDER_LIFECYCLE_FOUNDATION.md) validates allowed synthetic order transitions, terminal states, cumulative fill monotonicity, partial/full quantity bounds and cancellation sequencing. SQLite-backed append-only lifecycle event persistence is merged in PR #156, with optimistic versioning, scoped idempotency and restart-safe projections. PR #183 (merged) adds bounded, tenant/workspace-scoped chronological event-history pages with exclusive version cursors (maximum 500 events). It remains paper-only and does not include a matching engine, broker fill authentication, live execution or distributed OMS operations. |
| Synthetic paper portfolio projection and valuation foundations | In-progress technical foundation (not module progress) | [Paper portfolio projection](docs/architecture/PAPER_PORTFOLIO_PROJECTION_FOUNDATION.md) calculates scoped long-only synthetic positions, weighted average cost and realized P&L, then values them from explicit scope-bound, fresh caller-supplied marks with market value and unrealized P&L by currency. Duplicate fills/events, stale/future/missing/duplicate marks and cross-scope inputs are rejected; valuation now also enforces canonical signed-decimal realized P&L and valid instrument/currency identity. No FX or market-data fetching is performed. Durable event/mark provenance, persistence, fees, corporate actions and ledger reconciliation remain outstanding. |
| OQ-20 paper settlement instruction lifecycle | In-progress technical foundation (not module progress) | [Lifecycle foundation](docs/architecture/PAPER_SETTLEMENT_INSTRUCTION_LIFECYCLE_FOUNDATION.md) models draft, validation, independent approval, submission, confirmation, failure and cancellation for synthetic settlement instructions. It does not move funds, connect payment rails/custody/brokers, authenticate external evidence or provide durable settlement operations. PR #160 pending validation. |
| Synthetic paper-ledger runtime foundation | In-progress technical foundation (not module progress) | [Paper ledger runtime](docs/architecture/PAPER_LEDGER_RUNTIME_FOUNDATION.md) validates single-currency double-entry journals, trusted paper tenant scope, currency precision, idempotency/source-event conflicts and exact reversal lineage. Adds a read-only, single-account/single-currency trial-balance projection with gross debits/credits and per-account debit-minus-credit totals, verifying canonical message consistency across journal, idempotency and source-event indexes before projection. In-memory only; no durable accounting, chart-of-accounts normal-balance semantics, portfolio reconciliation or real-money capability. |
| Product-owner baseline approval and traceability | Blocked | Source baseline is recovered; formal approval, requirement IDs and module-level acceptance criteria still need review and sign-off. |
| 24-module registry | Built (inventory documentation) | OQ-01 through OQ-24 are registered in [MODULE_REGISTER.md](docs/MODULE_REGISTER.md). Draft acceptance criteria and proposed dependencies for all 24 modules are in [MODULE_ACCEPTANCE_CRITERIA.md](docs/MODULE_ACCEPTANCE_CRITERIA.md); product-owner, architecture and control-owner approval remains pending. |
| Draft module acceptance decomposition | Built (draft documentation) | All 24 modules have draft acceptance criteria, proposed prerequisites and shared acceptance rules in [MODULE_ACCEPTANCE_CRITERIA.md](docs/MODULE_ACCEPTANCE_CRITERIA.md); product-owner, architecture and control-owner review, owner assignment and approval remain outstanding. |
| Architecture and technology decisions | Blocked (approval gate) | [ADR 0001](docs/decisions/0001-requirements-before-stack.md) records the accepted decision not to select an application stack until product requirements and operating constraints are reviewed. Source-proposed MongoDB, specialised market-data storage, ODEI ID, Quant Ledger, versioned APIs and Vercel mappings remain subject to detailed ADRs and approval. |
| Frontend UX foundation and visual prototype | Built (prototype only) | [Frontend foundation](docs/frontend/FRONTEND_FOUNDATION.md) defines six workspace perspectives, domain-specific experiences and named drill-down surfaces for all 24 modules, MAC/MAD, responsive/accessibility requirements (including skip navigation, current-page semantics, a deduplicated mobile drawer focus sequence with focus trapping/backdrop dismissal/focus restoration, combobox/listbox active-descendant search with keyboard and pointer selection, system-synchronized color themes with explicit user override, theme-aware primary-action contrast with a measured WCAG AA regression test, explicit interactive-control types, and validated ARIA/label references and document anchors) and safety boundaries. [Browser prototype](prototypes/frontend/index.html) is self-contained, uses synthetic fixtures only, and its inline JavaScript is syntax-checked in CI. No application stack, backend or live service is selected or connected; no OQ module status changes. |
| MAC and MAD | Blocked | Mandatory Version 2.0 capabilities; no application implementation verified. MAC is the configuration control plane; MAD is the evidence-derived operational dashboard. |
| OQ-09 multi-dimensional AI agent operational contract | Built (architecture-neutral contract only) | [AI Agent Operational Contract](docs/AI_AGENT_OPERATIONAL_CONTRACT.md) defines conversation lifecycle, scoped orchestration, specialist delegation, autonomy levels, typed tools, retrieval/memory, financial safety invariants, resilience, audit and verification. No agent runtime, model provider, identity integration, tool execution service or production capability is implemented; OQ-09 remains Blocked. |
| Environment-variable registry, secret management and Vercel sync | Blocked | Inventory, secret-manager/KMS integration, approved Vercel mappings, non-production sync worker, drift detection, recovery and production approval gates remain unimplemented. |
| Demo-data manager | In-progress technical foundation (not module progress) | Runtime supports all seven MAC lifecycle transitions and PR #179 merged durable SQLite metadata persistence, transactional namespace/version changes and restart-safe idempotency. The system still does not load/delete application records; verified identity/approval, retention, immutable audit, cleanup worker, MAD and UI remain outstanding. |
| Autonomous test orchestration | Blocked | Seed → test → verify → report → cleanup pipeline and MAD evidence integration remain unimplemented. |
| Backtesting runtime foundation | In-progress technical foundation (not module progress) | Deterministic synthetic OHLC backtest with next-bar-open execution, explicit fee/slippage assumptions, Decimal arithmetic, equity/return/drawdown metrics and causal history windows. See [runtime foundation](docs/architecture/BACKTESTING_RUNTIME_FOUNDATION.md). Not a complete OQ-13 module; point-in-time datasets, corporate actions, liquidity, richer execution, experiment persistence and full acceptance remain outstanding. |
| Market data, research, strategy, backtesting and paper trading | Blocked | No production application implementation is verified; product baseline, module acceptance, architecture and ownership approvals remain prerequisites. OQ-13/OQ-14 have limited synthetic runtime foundations only, not complete modules. |
| Risk, portfolio, ledger and compliance | Blocked | No application implementation is verified; approved requirements, independent control authority, financial boundaries, legal review and acceptance evidence are prerequisites. |
| Broker/exchange live execution | Blocked / gated | Later capability only. Provider approval, jurisdiction/legal assessment, security review and operational readiness are mandatory; live execution is not enabled. |
| Marketplace, billing, developer and institutional capabilities | Blocked | Target capabilities are documented, but product/commercial scope, architecture, integration and control-owner approvals remain prerequisites; no application implementation is verified. |
| Security, privacy, resilience and regulatory acceptance | Blocked | Product threat model, detailed controls, current jurisdiction-specific legal review, resilience tests and signed acceptance remain outstanding. |
| Repository branch protection and merged-branch cleanup | Blocked | Tracked in [Issue #8](https://github.com/helloinnovators3/ODEIQurbanOS/issues/8). Repository-admin action remains outstanding; no protections were bypassed and no branches were deleted. |
| Release and operations | Not started | Deployment, monitoring, recovery, support and operational targets require approval and implementation. |

- [x] Add the architecture-neutral OQ-09 AI model governance lifecycle contract, synthetic fixtures and conformance tests for model inventory, evaluation, independent approval, monitoring and incident response. Production model registry, evaluation runtime, policy enforcement, monitoring and incident services remain unimplemented.

## Module accounting

- **Total modules:** 24
- **Built:** 0
- **In progress:** 0
- **Remaining:** 24
- **Blocked:** 24

These counts describe approved target-module delivery, not the existence of isolated technical foundations. The 24 module definitions are documented, but all 24 remain blocked pending approved scope, architecture and accountable ownership; none meets complete module acceptance. Separate non-production foundations exist for identity, MAC demo-data lifecycle, paper-order acceptance, deterministic paper risk policy evaluation and synthetic backtesting. Those foundations are explicitly tracked as technical work and do not qualify an entire OQ module as In Progress or Built. The browser prototype's 24 drill-down screens do not change production module counts.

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
4. Approve environment-variable catalogue, secret-management approach and actual Vercel project/environment mappings.
5. Define demo-data scope, lifecycle, retention, deletion/recovery and external side-effect restrictions.
6. Produce detailed architecture decisions and implement the first end-to-end research/backtesting/paper-trading vertical slice.
7. Add application CI, security, financial simulation, resilience and release gates.
8. Keep this roadmap synchronized with merged implementation and verifiable acceptance evidence.

## Change control

Update this roadmap and module register together whenever status changes. A module is Built only when working functionality is merged and its acceptance criteria pass with evidence. A proposed blueprint, design, UI or placeholder is not implementation evidence.


- [x] Add structural regression checks for accessible names on prototype buttons and input controls; production accessibility conformance and assistive-technology validation remain outstanding.

- [x] Add URL-addressable prototype screens and browser Back/Forward restoration; production routing and authorization-aware route guards remain outstanding.

- [x] Restore the Overview screen in place during browser Back/Forward navigation and make dynamically rendered workspace headings focusable.


- [x] Harden the mobile navigation drawer with explicit close/backdrop controls, keyboard focus trapping, Escape dismissal, focus restoration and background-scroll locking. Production assistive-technology validation remains outstanding.


- [x] Improve prototype global search with combobox/listbox semantics, announced empty results, tracked option focus, Arrow/Home/End keyboard navigation and focus-leave dismissal. Backend search and production accessibility validation remain outstanding.


## Frontend audit addendum — 2026-12-11

- Merged [PR #81](https://github.com/helloinnovators3/ODEIQurbanOS/pull/81): mobile navigation drawer close/backdrop controls, focus trapping, Escape dismissal, focus restoration and background-scroll locking. PR CI [run #203](https://github.com/helloinnovators3/ODEIQurbanOS/actions/runs/48736491955) passed; post-merge main CI [run #204](https://github.com/helloinnovators3/ODEIQurbanOS/actions/runs/48736537852) passed.
- Merged [PR #82](https://github.com/helloinnovators3/ODEIQurbanOS/pull/82): accessible combobox/listbox global search, keyboard navigation, announced empty results and focus-leave dismissal. PR CI [run #207](https://github.com/helloinnovators3/ODEIQurbanOS/actions/runs/48736706241) passed; post-merge main CI [run #208](https://github.com/helloinnovators3/ODEIQurbanOS/actions/runs/48736770812) passed.
- Corrected the accessibility test expressions so ARIA ID-reference validation checks actual HTML attributes instead of silently matching escaped backslashes.
- Merged [PR #83](https://github.com/helloinnovators3/ODEIQurbanOS/pull/83) to refresh roadmap audit metadata. PR CI [run #209](https://github.com/helloinnovators3/ODEIQurbanOS/actions/runs/48736891414) and post-merge main CI [run #210](https://github.com/helloinnovators3/ODEIQurbanOS/actions/runs/48736941330) passed.
- Current verified module accounting remains **0 built / 0 in progress / 24 remaining / 24 blocked**. The browser-only prototype is not a production frontend.
- Repository administration audit refreshed in [Issue #8](https://github.com/helloinnovators3/ODEIQurbanOS/issues/8) after PR #83; consult that live issue for current branch, pull-request, protection and ruleset counts. Branch protection and merged-branch cleanup remain blocked by missing connected-tool administrative write operations.


- [x] Fix deep-link startup ordering so valid initial `#page=` routes cannot invoke mobile-drawer cleanup before its controls are initialized; add regression coverage. Browser-driven end-to-end testing remains a separate validation layer.


- [x] Respect the browser's system color-scheme preference and expose the light/dark theme toggle state and next action to assistive technology; add regression coverage. Theme selection remains in-session and is not account-persisted.


- [x] Validate programmatic and URL-based navigation against the registered page/module allowlist; reject unknown route values before rendering and add regression coverage. Production authorization remains a server-side responsibility.


- [x] Keep the prototype theme synchronized with live operating-system color-scheme changes until the user explicitly toggles it; manual choice wins for the current page session. Add regression coverage; no preference is stored.


- [x] Correct global search to the combobox/listbox active-descendant interaction pattern: keep DOM focus in the input, announce the active option, support Arrow/Home/End/Enter/Escape, and retain pointer selection. Add regression coverage.


- [x] Remove duplicate inclusion of the mobile drawer close button in the focus-trap sequence and add a regression assertion for unique focus order.

- [x] Use theme-specific foreground contrast tokens for primary actions and skip navigation so light-theme accent buttons remain readable; add regression coverage.


- [x] Add a measured WCAG AA contrast regression test for primary action foreground/background tokens in both color themes (minimum 4.5:1).


- [x] Preserve a visible focus indicator on the page heading when focus is moved to the content root by skip navigation/history restoration or directly to a destination heading; add regression coverage.


- [x] Strengthen MAC demo-data regression coverage to verify both MAC demo-data surfaces independently, requiring all seven lifecycle actions to use the exact disabled, unavailable-backend button template.


- [x] Add automated documentation-integrity tests ensuring all 24 module IDs occur exactly once, module names match the architecture inventory, every acceptance row has draft dependencies and substantive criteria, and shared MAC/MAD acceptance gates remain documented. This validates document consistency only; product approval and module implementation status are unchanged.


- [x] Validate non-empty `title` fallback values and require `aria-labelledby` references to resolve to elements with text; add structural regression coverage. Browser and assistive-technology validation remain outstanding.


- [x] Correct the frontend HTML test parser's treatment of void elements and add a focused regression test, preventing following page text from being misattributed to empty element IDs during `aria-labelledby` checks. This is structural test hardening, not browser conformance evidence.


- [x] Extend canonical project-identity regression coverage to frontend source formats (HTML, CSS, JavaScript, SVG and XML), so legacy naming cannot silently re-enter application-facing assets. Original source filenames remain exempt; project-facing text must use ODEIQurbanOS.

- [x] Expand canonical identity validation to TypeScript/TSX/JSX, Vue/Svelte, SQL, shell, PowerShell, INI/CFG/properties and Terraform/HCL source/configuration files, with per-format regression coverage.

- [x] Extend canonical project-identity scanning to Python, Java/Kotlin, Go, Rust, Ruby, PHP, C/C++, C#, Swift, Dart, Scala/Groovy, Elixir/Erlang, Clojure, Lua, Perl, R, Objective-C, Astro and Dockerfile sources/configuration, with regression coverage and self-test fixtures constructed without embedding the retired name literally.

- [x] Include extensionless Dockerfile, Containerfile and Makefile sources in canonical-identity checks, and skip symlinks so repository validation cannot unexpectedly read files outside the checkout; regression tests cover both behaviors.

- [x] Harden required-document, project-identity and Markdown scanning against symlinked source files; add regression tests to ensure validators never trust external content through required-file or Markdown symlinks.

- [x] Reject required-document paths whose resolved parent-directory chain escapes the repository root through a symlink; add a regression test for a symlinked `docs/` directory.


## AI agent operationalisation — 2026-12-12

- Added an architecture-neutral OQ-09 operational contract for the multi-dimensional conversational agent: lifecycle state machine, policy-gated autonomy levels, tool registry, specialist-agent orchestration, retrieval and memory boundaries, financial safety invariants, resilience budgets, audit evidence and release gates.
- Added automated contract regression tests covering state transitions, autonomy boundaries, tool restrictions, multi-agent safety, financial controls, privacy and OQ-09 blocked status.
- Linked the contract from the repository entry point and OQ-09 acceptance criteria.
- This is a verified design/contract deliverable, **not an implemented agent runtime**. OQ-09 remains Blocked; verified application-module count remains 0/24.


## Frontend operationalisation — 2026-12-13

- Added accessible, functional Settings controls for system/light/dark theme, default workspace perspective, compact information density and reduced motion.
- Persisted only non-sensitive display preferences in guarded, namespaced browser-local storage; no credentials, account data or financial information are stored.
- Restored Overview and normalized invalid URL fragments when browser Back/Forward encounters an unknown route.
- Added regression checks for local preference persistence, input allowlists and invalid-history recovery.
- This advances the browser-only frontend prototype. It does not provide account-synced settings, authentication, backend authorization or production application integration; module accounting remains unchanged at 0/24.

- [x] Route all delegated overview and module-card navigation through the shared history-aware router; add a regression check so page clicks cannot bypass URL history and focus/state normalization.


## Browser-level frontend verification — 2026-12-13

- Added a dedicated Chromium end-to-end suite for primary navigation/history, overview actions, module-card drill-down, global search, workspace perspectives, persistent display preferences, invalid-route recovery, mobile drawer focus/Escape behavior and disabled MAC demo-data controls.
- Integrated a dedicated Chromium job into the repository's existing required GitHub Actions workflow, with pinned Playwright tooling and an isolated static server.
- These tests validate real browser interactions in the current prototype. Production frontend implementation, authenticated API integration and full assistive-technology certification remain outstanding; module accounting remains 0/24.

- [x] Add real-browser responsive regression coverage for all 24 module screens at 320px and Overview at 390px, 768px, 1024px and 1440px; assert page-level overflow remains contained.

- [x] Normalize unknown initial deep links to Overview during startup and add structural plus Chromium regression coverage; invalid browser-history routes already recover to the same safe default.

- [x] Apply the saved default workspace as the clean-start landing screen while giving valid deep links precedence; add Chromium coverage for both paths.

- [x] Extend quantitative WCAG AA regression coverage from primary-action text to all semantic text/status color tokens against the main and card surfaces in both themes.


## Global ecosystem research and parallel delivery — 2026-12-23

- Added a global ecosystem research baseline covering ODEI internal boundaries, market/data supply chains, research/simulation, execution, risk, AI governance, infrastructure, jurisdiction diligence and commercial distribution.
- Mapped OQ-01 through OQ-24 to external/internal ecosystem dependencies and ten parallel workstreams, with a research-to-paper-trading vertical slice.
- Linked the research from README and documented provider evaluation criteria, jurisdiction-specific approval gates and explicit non-claims.
- This is research and delivery planning only. No provider, jurisdiction, legal entity, hosting stack or production technology was selected; no production module status changed.


## Research-to-paper-trading contract decomposition — 2026-12-23

- Added [Research-to-Paper-Trading Integration Contracts](docs/architecture/RESEARCH_TO_PAPER_TRADING_CONTRACTS.md), an architecture-neutral contract for trusted tenant context, market-data provenance, immutable research datasets, strategy versions, reproducible backtests, independent risk decisions, paper-only OMS state transitions, simulated fills, portfolio projections, balanced paper-ledger postings, idempotency, error handling and negative acceptance scenarios.
- Linked the contract from README and mapped its evidence requirements to all related OQ module acceptance rows.
- This enables parallel contract review, synthetic-fixture design and test planning across foundation, controls, data, research, AI, simulation and finance lanes. It does not choose an application stack or provider and does not implement production services.
- Required approvals remain outstanding. Live execution, real funds, custody, settlement and external provider calls remain out of scope. Verified module accounting remains **0 built / 0 in progress / 24 remaining / 24 blocked**.


## MAC/MAD, demo-data and environment-control decomposition — 2026-12-23

- Added [MAC, MAD, Demo-Data and Environment Operations Contract](docs/architecture/MAC_MAD_DEMO_DATA_OPERATIONS_CONTRACT.md) with server-authorized privileged actions, dual-control approval, seven distinct demo-data lifecycle operations, environment-variable metadata, secret-manager/KMS boundaries, conditional Vercel synchronization, evidence-derived MAD accounting and isolated autonomous test orchestration.
- Added negative acceptance scenarios for cross-tenant/environment access, approval replay, secret leakage, production-target denial, demo cleanup, deployment drift and stale/unsupported module evidence.
- Linked the contract from README, product requirements, demo-data requirements and module acceptance criteria.
- This enables parallel design and synthetic test planning; it does not implement MAC/MAD or any backend capability, select providers/hosting/technology, or change module counts. Approvals remain outstanding.


## Machine-readable research-to-paper-trading contracts — 2026-12-24

- Added a versioned JSON Schema for seven cross-module message families: synthetic market-data observation, immutable research dataset, paper order intent, independent risk decision, paper-order lifecycle, simulated fill and paper-ledger posting.
- Added seven deterministic synthetic fixtures and a standard-library conformance suite covering authenticated tenant/workspace scope, paper-only operation, synthetic provenance, idempotency, exact-intent risk authorization, expiry and nonce replay, overfill prevention and balanced ledger entries.
- Added contract package documentation and linked schema/fixture/test evidence from README, integration contract and module acceptance criteria.
- This is executable contract conformance work that supports parallel OQ-05/08/13/14/15/17/18/19 development. It is not a production OMS, risk service, data engine or ledger. Module counts remain 0 built / 0 in progress / 24 remaining pending approved implementation and acceptance.


## Identity, tenant and policy contract decomposition — 2026-12-24

- Added an architecture-neutral OQ-01/02/03/04/18 and MAC/MAD trust contract for authenticated actor context, server-resolved tenant/workspace scope, role/attribute policy, high-risk MFA, exact-action decisions, independent approvals, delegated-agent boundaries and redacted append-only audit evidence.
- Added a versioned JSON Schema and five deterministic synthetic message fixtures for actor context, authorization request, policy decision, approval and security audit.
- Added standard-library conformance tests for audience/session expiry/revocation, tenant spoofing, high-risk MFA, exact decision binding, deny/expiry/replay, self-approval and secret-free audit events.
- Linked the contract package from README, contract index and module acceptance criteria. This is executable contract conformance work, not an ODEI ID integration or production policy service. Module accounting remains 0 built / 0 in progress / 24 remaining pending approved implementation and acceptance.


## Portfolio, Quant Ledger and treasury control decomposition — 2026-12-24

- Added the OQ-17/OQ-19/OQ-20 financial-separation contract covering synthetic paper balances, derived portfolio projections, immutable double-entry journals, per-currency balancing, idempotency, linked reversals, reconciliation breaks, decimal/FX/valuation provenance and settlement confirmation.
- Added a versioned machine-readable schema and four synthetic fixtures for portfolio, ledger journal, reconciliation break and settlement reference.
- Added standard-library conformance tests for tenant/domain isolation, ledger idempotency and balancing, decimal precision, stale valuation, material-break evidence and independent settlement confirmation.
- Explicitly prohibited cross-domain writes to ODELPay HUB, customer payment/wallet funds, broker-held assets and OIPTECH corporate treasury. No real-money movement or settlement integration is enabled.
- Linked the contract package from README, contract index and module acceptance criteria. This is executable contract conformance, not a production portfolio/ledger/treasury implementation. Module counts remain 0 built / 0 in progress / 24 remaining pending approved implementation and acceptance.


## Research, strategy and backtest contract decomposition — 2026-12-24

- Added an architecture-neutral OQ-07/08/09/10/12/13 contract for versioned indicators, immutable strategy artifacts and parameters, no-lookahead signal provenance, AI-assisted research boundaries, deterministic backtest inputs and non-executable arbitrage opportunity calculations.
- Added a versioned JSON Schema and five synthetic fixtures for indicator definitions, strategy versions, research signals, backtest runs and arbitrage opportunities.
- Added standard-library conformance tests for warm-up/completed-bar semantics, future-event leakage, sandbox network/filesystem/secret/broker denial, AI provenance, immutable cost-model/seed inputs, quote freshness, entitlement and net-edge after costs.
- No strategy runtime, AI execution, broker connectivity or live trading capability is enabled. This is executable contract conformance, not a production quant engine. Module accounting remains 0 built / 0 in progress / 24 remaining pending approved implementation and acceptance.


## Post-merge verification — 2026-12-24

- Merged PR #117 (MAC/MAD/demo-data/environment operations contract), #118 (machine-readable research-to-paper contract and fixtures), #119 (identity/tenant/policy contract and fixtures), #120 (portfolio/ledger/treasury separation contract and fixtures), and #121 (research/strategy/backtest reproducibility contract and fixtures). Dependabot PR #113 also upgraded the pinned `actions/setup-node` action to v7.2.0.
- Main CI run [#308](https://github.com/helloinnovators3/ODEIQurbanOS/actions/runs/51531958326) passed after the merges: **169 Python unit tests**, documentation validation, and **12 Chromium/Playwright browser tests**.
- Frontend browser coverage still tests the prototype and its 24 screens; it does not mark the 24 production modules Built.
- Verified module accounting remains **0 built / 0 in progress / 24 remaining / 24 blocked** pending approved requirements, architecture, accountable owners and production acceptance evidence.
- Repository administration remains outstanding: `main` is unprotected and the repository has no rulesets. The connected integration cannot apply branch protection/rulesets or delete refs; the repository owner must complete those administrative actions.


## MAC demo-data lifecycle contract foundation — 2026-12-24

- Added a versioned command schema, four synthetic fixtures, standard-library fail-closed conformance tests and human-readable lifecycle contract for MAC actions TURN_ON, TURN_OFF, HIDE, SHOW, SEED, RESET and REMOVE.
- Safety boundaries: development/test only; trusted tenant/workspace scope; synthetic-only data; no external side effects; SEED requires a dataset reference; RESET/REMOVE require independent approval; all commands require policy decision, state version, idempotency key and auditable reason.
- This is contract/test foundation work only. MAC runtime, persistent state machine, authorization adapter, seed/reset/removal workers, retention/legal-hold enforcement, audit storage and MAD evidence projection are not implemented.
- Module accounting remains **0 built / 0 in progress / 24 remaining / 24 blocked**. Do not count a contract package as a completed application module.
- CI verification: [run #324](https://github.com/helloinnovators3/ODEIQurbanOS/actions/runs/51568262665) passed after the entitlement test-message fix. New lifecycle-contract CI [run #329](https://github.com/helloinnovators3/ODEIQurbanOS/actions/runs/51569259687) was queued at the time of this update; verify its final result before treating these tests as passing.


## Synthetic paper portfolio valuation — 2026-12-24

- Added `src/odeiqurbanos/portfolio/paper_valuation.py` and exported `value_paper_positions`.
- Valuation accepts only a projected paper portfolio and explicitly scoped paper marks for exact instrument/currency pairs. It rejects cross-tenant/account marks, duplicate or missing marks, future timestamps, stale marks, invalid decimals and mismatched mark sets.
- Calculates per-position market value and unrealized P&L plus market value totals by currency. It does not fetch market data, infer marks, convert FX or post to the ledger.
- Added regression tests for valuation arithmetic, tenant/account isolation, freshness, future timestamps, missing/duplicate marks, timezone requirements and non-paper data.
- This extends the OQ-17 technical foundation only. It does not change the formal module count: 0 production-complete / 0 formally in progress / 24 remaining and blocked.


- [x] Preserve ordered fill and source-event references on each synthetic paper position so sequence-sensitive weighted-average-cost projections remain traceable; add regression tests for provenance ordering and input immutability. This does not authenticate fills or post accounting journals.


## Paper portfolio-to-ledger reconciliation foundation — 2026-12-24

- [x] Add a read-only synthetic reconciliation runtime for explicitly mapped portfolio and ledger balances, with caller-supplied sign conventions, per-currency tolerances, exact as-of matching, tenant/workspace/account isolation and canonical decimal validation.
- [x] Add regression tests for matched and broken balances, tolerance boundaries, scope isolation, non-paper rejection, timestamp cut-off mismatch, mapping uniqueness, currency consistency, malformed amounts and input immutability.
- [ ] Productionize only after finance/control approves chart-of-accounts mappings, normal-balance signs, tolerances, source provenance, durable run storage, concurrency, break ownership and independent closure approvals.

This is a non-production technical foundation for OQ-17/OQ-19/OQ-20. It does not change the formal module accounting (0 production-complete / 0 formally in progress / 24 remaining and blocked) and cannot post, adjust, reverse or settle financial entries.


## Paper reconciliation tolerance validation — 2026-12-24

- [x] Reject negative per-currency reconciliation tolerances; permit zero for exact-match policies.
- [x] Add regression tests and document the non-negative tolerance contract.
- [ ] Keep finance/control owners responsible for approving tolerance values before use beyond synthetic tests.

This is a fail-closed OQ-17/OQ-19/OQ-20 reconciliation foundation improvement, not a production reconciliation service.


## Paper reconciliation break disposition foundation — 2026-12-24

- [x] Add explicit creation of synthetic paper break records from reconciliation `BREAK` comparisons, with exact caller-supplied one-to-one break references.
- [x] Add versioned append-only disposition transitions: acknowledge, resolve with evidence and independent approval reference, and reopen with new evidence.
- [x] Reject stale versions, duplicate event/evidence references, invalid transitions, malformed timestamps and cross-scope reconciliation results.
- [ ] Productionize with durable append-only storage, authenticated actor/approver identities, verified approval workflow, transaction/concurrency guarantees, evidence retention and MAC/MAD operator interfaces.
- [ ] Keep financial break closure separate from any journal adjustment, reversal or settlement workflow.

This extends the OQ-17/OQ-19 reconciliation foundation only. It does not mutate source balances or automatically clear breaks and does not change formal module accounting (0 production-complete / 0 formally in progress / 24 remaining and blocked).


## OQ-21 paper strategy marketplace listing foundation — 2026-12-24

- [x] Add workspace-only paper listing manifest validation with immutable strategy version/digest, owner scope, explicit licence and evidence references, geography and risk disclosure.
- [x] Restrict the initial listing foundation to synthetic paper-only, workspace-only distribution with no execution authority.
- [x] Add versioned review transitions: submit, independently approve with evidence, suspend, independently reinstate with evidence, and retire.
- [x] Add regression tests for scope, digest, prohibited live/public execution, approval independence, evidence, stale versions, duplicate events and timestamps.
- [ ] Productionize only after product/legal approval of marketplace scope, seller rights, distribution licences, jurisdictions, moderation, commercial terms, billing/tax/refunds, appeals, durable storage, identity and audit.

This is a non-production OQ-21 governance foundation, not a functioning commercial marketplace. It does not distribute or execute strategy artifacts and does not change formal module accounting (0 production-complete / 0 formally in progress / 24 remaining and blocked).


## OQ-22 developer webhook security foundation — 2026-12-24

- [x] Add a versioned, closed JSON Schema for webhook delivery envelopes with separate event and delivery identifiers, API major version, event type, tenant/workspace references and HMAC signature metadata.
- [x] Add a synthetic delivery fixture and standard-library conformance tests for schema references, scope binding, exact-body HMAC verification, malformed signatures and timestamp tolerance.
- [x] Add a bounded HMAC-SHA256 verifier that authenticates exact raw request bytes, enforces timezone-aware timestamps and uses constant-time comparison.
- [ ] Productionize endpoint registration, identity-bound tenant authorization, secret-manager key resolution/rotation, durable replay prevention, transactional inbox, retry/dead-letter queue, SSRF controls, rate limits, delivery observability, SDKs, OpenAPI docs and security/operational acceptance.

This is an OQ-22 technical foundation only. It does not implement an HTTP server, outbound delivery worker, durable deduplication, credential lifecycle or production API gateway. Formal module accounting remains 0 production-complete / 0 formally in progress / 24 remaining and blocked.


## OQ-22 authenticated webhook replay guard foundation — 2026-12-24
- [x] Verify the exact raw-body HMAC signature before delivery-ID claim.
- [x] Atomically claim delivery IDs scoped to tenant/workspace/endpoint within one process.
- [x] Reject duplicates, fail closed on capacity exhaustion, prune expired replay entries and test concurrent duplicate submissions.
- [ ] Replace the process-local replay index with a durable shared transactional store; integrate endpoint authorization, secret rotation, durable inbox/queue, SSRF-safe dispatch and audit.
- Evidence: [webhook delivery lifecycle and replay guard foundation](docs/architecture/DEVELOPER_PLATFORM_WEBHOOK_DELIVERY_LIFECYCLE.md).

## OQ-22 webhook delivery lifecycle foundation — 2026-12-24

- [x] Add a pure delivery lifecycle state machine: pending, in-flight, retry scheduled, delivered and dead-letter.
- [x] Enforce bounded attempt counts, monotonic transition timestamps, future retry due times and explicit state transitions.
- [x] Require operator reference and independent literal-true approval for dead-letter replay.
- [x] Add regression tests and document at-least-once delivery and production infrastructure gaps.
- [ ] Productionize durable transactional delivery/inbox storage, atomic claims, endpoint authorization, replay deduplication, retry scheduling/backoff/jitter, HTTP dispatch, TLS/SSRF controls, secret rotation, audit, monitoring and operational acceptance.

This is a pure OQ-22 lifecycle foundation only. It does not dispatch webhooks, persist state or guarantee delivery. Formal module accounting remains 0 production-complete / 0 formally in progress / 24 remaining and blocked.


## OQ-18 aggregate paper exposure foundation — 2026-12-24

- [x] Add deterministic gross and per-instrument exposure evaluation for a single-currency synthetic paper snapshot.
- [x] Enforce trusted tenant/workspace/account scope, paper-only environment, synthetic provenance and explicit currency allowlists.
- [x] Reject stale/future snapshots, malformed marks/quantities, duplicate instruments and invalid policy limits.
- [x] Add regression tests and document integration and production-acceptance gaps.
- [ ] Productionize independent mark provenance, cross-account aggregation, FX/netting policy, margin/VaR/stress/liquidity, atomic exposure reservations, durable policy/audit, concurrency controls and OMS/portfolio integration.

This is an OQ-18 paper-only policy foundation, not a production risk engine and not live-trading authorization. Formal module accounting remains 0 production-complete / 0 formally in progress / 24 remaining and blocked.


## OQ-23 subscription entitlement contract — 2026-12-24

- [x] Define versioned tenant/workspace-scoped subscription entitlement decision schema.
- [x] Add synthetic active and past-due decision fixtures.
- [x] Add fail-closed conformance checks for feature allowlists, subscription state, effective windows, grace-window consistency, quotas, evidence and authenticated scope.
- [ ] Implement trusted billing-provider/ledger event ingestion, immutable subscription history, atomic quota enforcement, invoice/tax/dunning/reconciliation workflows and production authorization integration.

This contract does not process payments or establish that a subscription is paid. OQ-23 remains a target module, not production complete.


## OQ-01 tenant/workspace lifecycle contract — 2026-12-24

- [x] Define a versioned lifecycle event for tenant and workspace activation, suspension, reactivation, closure and archival.
- [x] Require trusted scope binding, explicit state transition, optimistic state version, idempotency, policy decision, reason and evidence.
- [x] Require independent approval for suspension, closure and archival.
- [x] Add synthetic fixtures and fail-closed conformance tests.
- [ ] Implement durable tenant/workspace registry, provisioning workflows, transactional state transitions, authorization middleware, audit persistence, quotas and administrative UX.

This is a contract foundation only. OQ-01 remains a target module, not production complete.


## OQ-18 SQLite paper exposure reservation foundation — 2026-12-24

- [x] Add a file-backed SQLite reservation adapter with WAL, full synchronous commits, bounded busy timeout and `BEGIN IMMEDIATE` write serialization across independent connections.
- [x] Persist tenant/workspace/account-scoped reservation references and idempotency keys; exact command replay returns the original result and changed commands conflict.
- [x] Include active unexpired reservations in gross and per-instrument exposure checks alongside the caller-supplied baseline snapshot.
- [x] Persist expiry and release state; enforce scope-bound reads/releases and idempotent release.
- [x] Add regression tests for reopen persistence, scope isolation, idempotency, limits, expiry, release and concurrent connections.
- [ ] Productionize authoritative exposure snapshot/versioning, authenticated service identity, tamper-evident audit, policy version persistence, deployment backup/recovery, distributed HA, stress/margin/liquidity controls and end-to-end OMS integration.

This is an OQ-18 synthetic paper-risk foundation only. It does not authorize live orders or change formal module accounting (0 production-complete / 0 formally in progress / 24 remaining and blocked).


### OQ-19 SQLite paper-ledger persistence foundation

A non-production, file-backed SQLite adapter now supplements the in-memory paper journal. It uses serialized write transactions, scoped unique constraints, canonical validation, exact idempotent replay, restart-safe projection and reversal checks. See [SQLite Paper Ledger Foundation](docs/architecture/SQLITE_PAPER_LEDGER_FOUNDATION.md). This remains synthetic paper-only infrastructure and does not change formal OQ-19 or module completion status.


### OQ-20 paper settlement instruction lifecycle — 2026-12-24

- [x] Add a deterministic paper-only settlement instruction lifecycle: DRAFT → VALIDATED → APPROVED → SUBMITTED → SETTLED.
- [x] Add pre-submission cancellation and post-submission failure terminal paths.
- [x] Require an independent approver and approval reference for approval transitions.
- [x] Require evidence references for submission, settlement confirmation and failure events.
- [x] Enforce tenant/workspace/account scope fields, canonical positive amount, currency/date validation, unique event references and optimistic versions.
- [x] Add unit tests, architecture documentation and Python runtime CI coverage. PR #160 merged after Python runtime and repository documentation checks passed.
- [ ] Add authenticated evidence verification, durable event storage, settlement calendars/cutoffs, counterparty reconciliation, ledger integration, operational recovery and production authorization controls.

This is a paper-simulation workflow only. It does not move funds or assets, call payment rails, connect to a broker/clearing/custody system or authenticate caller-supplied evidence. It does not change formal OQ-20 module acceptance status.


### OQ-20 SQLite paper settlement persistence foundation — 2026-12-24

- [x] Persist paper settlement instructions in file-backed SQLite with WAL, FULL synchronous commits, foreign-key enforcement and bounded busy timeout.
- [x] Persist append-only, versioned settlement lifecycle events under tenant/workspace/account scope.
- [x] Enforce exact idempotent create/transition replay and reject changed-payload reuse.
- [x] Enforce optimistic version checks, unique event references, independent approval requirements and evidence-reference requirements.
- [x] Add restart-safe reads, bounded event listing, deterministic connection closure, tests and CI coverage.
- [ ] Productionize authenticated approval/evidence verification, audit integrity, backup/recovery, counterparty reconciliation, settlement calendars/cutoffs, ledger integration and operational resilience.

This remains synthetic paper-simulation persistence only. It does not transfer funds/assets, connect to payment rails or authenticate external evidence. PR #163 merged after Python runtime, documentation validation and frontend browser E2E checks passed; OQ-20 formal module status is unchanged.


## OQ-17 SQLite paper portfolio persistence — 2026-12-24

- **Merged PR #173:** Added a file-backed SQLite adapter for explicitly scoped synthetic paper fills, transactional append, scoped uniqueness, exact idempotent replay, changed-payload rejection and restart-safe reads. The store is exported from the portfolio package.
- Each candidate fill is validated together with the existing ordered fill history by the established long-only paper position projection before commit. Regression tests cover restart projection, replay, changed payload, duplicate identity, scope mismatch, short-sale rejection and bounded reads. Python runtime, documentation validation and frontend browser E2E checks passed on the exact PR #173 head before merge.
- **Merged PR #174:** Added a concurrency regression test for exact idempotent replay across independent SQLite connections; Python runtime and documentation/frontend E2E checks passed on its exact head.
- This remains paper-only local persistence. It does not authenticate broker fills, fetch valuation marks, perform FX, post ledger journals, reconcile external accounts or access custody/live trading. Projection is bounded to 10,000 fills.
- Formal module status remains Blocked; this is a technical foundation, not production acceptance.


### OQ-02 authorization durability update — 2026-12-24

- **Merged PR #171:** Added a file-backed SQLite implementation of the existing authorization `NonceStore` protocol. Nonce consumption uses a unique SHA-256 digest and transactional `BEGIN IMMEDIATE`, survives process restarts, and has concurrent-connection and expiry-cleanup regression coverage. Python runtime tests, documentation validation and frontend E2E checks passed before merge.
- This is a technical foundation only. It does not authenticate actors, verify signed policy decisions, invalidate external identity-provider tokens, provide distributed consensus across separate database files or tamper-evident audit. Merged PR #184 adds a separate durable scoped session-revocation primitive. OQ-02 remains Blocked and formal module counts are unchanged.
- **Merged PR #178:** OQ-17 portfolio projections now fail closed when persisted history exceeds the 10,000-fill bound; they no longer silently return partial portfolios.
- **Merged PR #179:** MAC demo-data namespace metadata and idempotency results now persist in file-backed SQLite with transactional cross-connection protection. Application fixture seeding/deletion, authenticated approvals, cleanup workers and MAC/MAD UI remain outstanding.
- **Merged PR #181:** Global ecosystem research was refreshed with 2026 AI, market-data licensing, third-party-risk and Uganda regulatory-boundary findings.
- **Merged PR #183:** OQ-15 adds bounded tenant/workspace-scoped chronological lifecycle history pages (maximum 500 events).
- **Merged PR #184:** OQ-02 durable, scoped SQLite session revocation markers with digest-only storage, exact replay protection and expiry cleanup.
- **Merged PR #188:** OQ-18 reservation release now enforces exact release-reference idempotency and rejects invalid/non-finite SQLite busy-timeout configuration.
- **Merged PR #190:** OQ-15 SQLite OMS lifecycle storage rejects boolean, non-finite and non-positive busy-timeout values.
- **Merged PR #191:** OQ-18 exact reserve-command replay returns the current durable lifecycle status after expiry or release while preserving original decision evidence.
- **Merged PR #193:** MAC demo-data metadata, OQ-14 paper orders and OQ-19 paper ledger SQLite stores reject boolean, non-finite and non-positive busy-timeout configuration; regression tests and architecture records added.


### OQ-02 durable session revocation foundation — 2026-12-24

- [x] Add file-backed SQLite session revocation markers scoped to exact tenant/workspace identifiers.
- [x] Persist only SHA-256 session identifier digests; never store raw session identifiers.
- [x] Use WAL, synchronous FULL, bounded busy timeout, deterministic connection closure and transactional BEGIN IMMEDIATE.
- [x] Enforce exact idempotent replay and reject changed revocation evidence.
- [x] Add restart, cross-connection concurrency, tenant/workspace isolation, effective-window, expiry cleanup and input-validation tests.
- [ ] Integrate with a trusted identity-provider/session adapter and check revocation on every protected request.
- [ ] Bind revocation to authenticated actor evidence, durable audit, backup/recovery and multi-node consistency controls.

This is a revocation persistence primitive only. It does not authenticate users, verify tokens, revoke upstream identity-provider credentials or provide distributed consensus. OQ-02 remains formally Blocked.


## OQ-19 reconciliation break event chronology — 2026-12-24

- [x] Enforce monotonically non-decreasing event timestamps from break creation through every appended disposition.
- [x] Reject a new event earlier than the most recent stored event.
- [x] Validate stored event chronology before extending a break history.
- [x] Add regression tests for pre-creation events, out-of-order transitions and corrupted stored history.
- [ ] Preserve chronology guarantees in the future durable transactional break-event store and authenticated MAC/MAD workflow.

This hardens the synthetic paper OQ-19 break-disposition foundation. It does not authenticate timestamps or actors and does not make the workflow production complete.
