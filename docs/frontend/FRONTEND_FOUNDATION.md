# ODEIQurbanOS Frontend Foundation

**Status:** UX foundation and browser-only visual prototype; not an application implementation.
**Canonical product:** ODEIQurbanOS.
**Source baseline:** `docs/PRODUCT_REQUIREMENTS.md`, Version 1.0 and Version 2.0 blueprints, and the 24-module acceptance matrix.
**Technology decision:** Deliberately not selected by this artifact. ADR 0001 remains in force until the product requirements and operating constraints are formally reviewed and the application stack is recorded in a separate ADR.

## Purpose

Establish a coherent, testable frontend information architecture for the complete platform before connecting real services. The companion `prototypes/frontend/index.html` is a dependency-free, browser-only visual prototype used to review navigation, hierarchy, responsive behavior, theme tokens and module coverage. It is not a deployable product application.

## Non-negotiable presentation and safety rules

- Clearly distinguish verified data, delayed data, synthetic demo fixtures, estimates and unavailable integrations.
- Never present sample prices, P&L, portfolio balances, market status, AI output, module health or test results as live facts.
- No live order submission, broker connection, customer-fund movement, payment, custody or execution capability is present in the prototype.
- Live execution is represented as gated/disabled until legal, provider, risk, security and operational approvals are recorded.
- Risk and compliance decisions are authoritative and independent; AI and strategy surfaces must never imply that they can override them.
- MAC is the privileged configuration control plane. MAD is read-optimised and evidence-derived; it must not fabricate status totals.
- Secret values must never be shown in UI, logs, clipboard previews or configuration forms. Show references and metadata only.
- Demo-data lifecycle actions require server-side scoped authorization, confirmation, audit and isolation. A browser-only prototype cannot perform these actions.
- All 24 OQ module records remain Blocked pending approved scope, architecture, owners and prerequisites. A visual card is not a built module.
- Responsive layouts, keyboard operation, visible focus, semantic landmarks, contrast, reduced motion and screen-reader labels are first-class requirements.

## Information architecture

### Primary workspaces

1. **Personal Trader:** Overview, Markets, AI Quant, Strategy Studio, Backtesting, Paper Trading, Portfolio, Risk Centre, Orders, Reports and Settings.
2. **Quant Research:** Markets, Market Intelligence, Technical Analysis, Research Lab, AI Quant, Backtesting and reproducibility reports.
3. **Strategy Developer:** Strategy Studio, strategy versions, sandbox status, Backtesting, Paper Trading and Developer Hub.
4. **Institutional:** tenant/workspace overview, mandates, portfolio and risk views, approvals, audit/export and white-label settings.
5. **Platform Administration:** MAD, MAC, module registry, environment-variable registry, deployment sync, demo-data governance, incidents and audit.
6. **Compliance & Risk:** compliance cases, jurisdiction policy, risk limits, kill-switch status, approvals and audit evidence.

Workspace visibility is a presentation concern only. Authorization must be enforced by trusted backend services and ODEI ID; hiding a navigation item is not access control.

### Cross-platform modules

| ID | Module | Frontend surfaces |
|---|---|---|
| OQ-01 | Quant Core | Workspace selector, module registry, platform health and configuration metadata |
| OQ-02 | Identity & Access | Sign-in handoff, sessions, MFA state, roles and scoped credentials |
| OQ-03 | Quant Administration | Users, institutions, accounts, provider metadata, policies and approvals |
| OQ-04 | Compliance & Governance | Eligibility, jurisdiction, KYC/KYB references, cases and audit |
| OQ-05 | Market Data Engine | Instruments, feeds, freshness, provenance and historical data |
| OQ-06 | Market Intelligence | News, economic calendar, event classifications and source metadata |
| OQ-07 | Technical Analysis | Charts, indicators, signals, formula versions and data quality |
| OQ-08 | Quant Research Lab | Experiments, datasets, notebooks/jobs, metrics and reproducibility |
| OQ-09 | AI Quant Engine | Assistant, evidence citations, model/version, evaluations and limitations |
| OQ-10 | Strategy Studio | Visual/code strategy authoring, validation, version history and sandbox status |
| OQ-11 | Algorithmic Trading Engine | Signal orchestration and gated execution status; no live activation by default |
| OQ-12 | Arbitrage Engine | Cross-market opportunities, freshness, fees, latency and uncertainty |
| OQ-13 | Backtesting Engine | Run configuration, fees/slippage assumptions, metrics and reproducible reports |
| OQ-14 | Paper Trading | Simulated orders, virtual balances, fills and resettable synthetic scenarios |
| OQ-15 | Order Management System | Order lifecycle, partial fills, rejects, cancellations and reconciliation |
| OQ-16 | Exchange & Broker Gateway | Approved provider catalogue, sandbox connectivity and credential references |
| OQ-17 | Portfolio Management | Positions, allocation, valuation timestamps, exposure and attribution |
| OQ-18 | Risk Management Engine | Independent limits, pre/post-trade decisions, alerts and emergency stop state |
| OQ-19 | Quant Ledger | Double-entry postings, fees, reversals and reconciliation evidence |
| OQ-20 | Treasury & Settlement | Settlement states and approved external payment references |
| OQ-21 | Strategy Marketplace | Reviewed strategy catalogue, versions, licensing and disclosures |
| OQ-22 | Developer Platform | API documentation, scopes, keys metadata, webhooks, SDKs and sandbox |
| OQ-23 | Subscription & Billing | Plans, entitlements, invoices, metering and payment references |
| OQ-24 | Institutional & White Label | Institutional tenants, mandates, delegated approvals and branding |

### MAC and MAD

**MAD views:** platform overview; authoritative 24-module status table; per-module owner/dependencies/health/test evidence; environment synchronization; demo-data state; incidents; release readiness; audit evidence.

**MAC domains:** platform settings; policy/feature flags; module registry administration; environment-variable catalogue; secret references; reviewed deployment mappings; privileged access; approval workflow; immutable administrative audit.

**MAC demo-data lifecycle:** Turn ON, Turn OFF, Hide, Show, Seed, Reset and Remove. Each action needs scoped permission, explicit environment/tenant/dataset scope, confirmation, audit outcome and recovery semantics. The prototype only communicates these controls; it does not execute them.

## Shared interaction patterns

- Persistent workspace selector and global navigation.
- Global search with clear scope and keyboard access.
- Consistent page title, breadcrumb, contextual actions and freshness/source label.
- Tables with filters, sorting, pagination, empty/loading/error states and export permissions.
- Charts with timezone, units, source, freshness and uncertainty labels.
- Confirmation dialogs for destructive or privileged actions; server-side authorization remains authoritative.
- Explicit disabled, unavailable, stale, pending-approval and gated states.
- Audit details linked to every privileged change and financial lifecycle event.
- Mobile navigation prioritises monitoring, alerts, approvals, risk and emergency controls.

## Design system direction

- Professional, information-dense financial workspace; restrained dark and light themes.
- Neutral surfaces, high-contrast typography, consistent spacing and a small semantic status palette.
- Color is never the sole carrier of meaning; pair status colors with text and icons.
- Use tabular numerals for financial and quantitative values.
- Dense data tables remain usable at narrow widths with deliberate horizontal scrolling or responsive card treatment.
- Avoid ornamental trading-terminal effects that reduce legibility or imply live data.

The prototype uses local CSS variables and system fonts only. These tokens are exploratory, not a final brand approval.

## Frontend delivery sequence

1. Review this information architecture and approve product baseline / frontend scope.
2. Record the frontend framework, runtime, package manager, test strategy, API client and deployment constraints in a separate ADR before introducing an application stack.
3. Build the accessible application shell, routing, workspace boundaries, design tokens and component primitives.
4. Implement read-only MAD module inventory and evidence views against a typed API contract.
5. Implement MAC navigation, authorization-aware affordances, audit surfaces and safe environment/secret metadata.
6. Implement market/research/strategy/backtesting/paper-trading experiences with clearly labelled synthetic fixtures until approved services exist.
7. Implement risk, OMS, ledger, compliance and external integration screens with fail-closed states and independent control boundaries.
8. Add accessibility, visual regression, component, integration, security and end-to-end tests.
9. Only report a module Built after its complete approved acceptance criteria and evidence pass; frontend screens alone do not change the module count.

## Prototype limitations

The prototype contains no authentication, API, database, WebSocket, market feed, broker, payment, AI model, secret manager, Vercel integration, audit service or server-side authorization. It stores no user data and makes no network requests. All figures and sample states are synthetic presentation fixtures. Do not use it as an operational trading interface.


## Expanded workspace prototype (2026-12-10)

The browser prototype now includes domain-specific information architecture surfaces rather than a single generic placeholder for the major workspaces:

- Markets: instrument watchlist, feed provenance and unavailable-state handling.
- AI Quant: model/version, evidence, uncertainty and independent-authority boundaries.
- Research Lab: experiment registry, dataset lineage and reproducibility contract.
- Strategy Studio: draft specification and validation checklist; no strategy code executes.
- Backtesting: explicit dataset, fee, slippage, liquidity and bias prerequisites; run action disabled.
- Paper Trading: virtual-account and simulation evidence states; no broker or funds connection.
- Portfolio: valuation, positions and reconciliation placeholders; no fabricated balances.
- Risk Centre: independent control registry and fail-closed presentation.
- Orders & Execution: lifecycle and execution safeguards; live routing disabled.
- MAD: all 24 modules shown as blocked until evidence-backed status is available.
- MAC: demo-data lifecycle, environment/secret metadata, privileged access and audit surfaces.

Six workspace perspectives can be selected to navigate to their starting views. This is navigation only, not a role, entitlement, tenant switch or authorization mechanism. Backend authorization remains mandatory. All sample states are synthetic or unavailable-state placeholders, and no UI action mutates platform state.


## Complete module drill-down coverage

The prototype now provides a named drill-down surface for every registered module OQ-01 through OQ-24. Each view presents its module-specific domain objects, required control boundaries, unavailable integrations and acceptance evidence expectations. Where multiple module records share a common workspace (for example, Portfolio Management and Portfolio, or Backtesting Engine and Backtesting), the module drill-down reuses the relevant workspace experience while retaining the module-specific heading.

These drill-downs are information architecture and UX review artifacts only. They do not change the module register, establish owners, approve dependencies, provide live data, or satisfy any module acceptance criterion. MAD must continue to derive status from authoritative implementation and test evidence.


## Accessible navigation iteration (2026-12-10)

The browser prototype includes the following implemented navigation behaviors, covered by structural regression tests and the inline-JavaScript syntax check:

- A visible-on-focus skip link moves keyboard users to the main content region.
- The active navigation item exposes `aria-current="page"`; page headings are programmatically focusable after navigation.
- The mobile navigation button exposes `aria-controls` and `aria-expanded`, moves focus into the opened navigation, and closes on Escape while restoring focus to the trigger.
- Global search indexes all 24 registered module IDs, names and descriptions regardless of the current workspace. Search results are keyboard-operable, support arrow-key movement and Escape, and navigate to the selected module surface.
- Empty search results are communicated without changing module status or implying that any service is connected.

These behaviors improve prototype accessibility and discoverability only. They do not implement authentication, authorization, production routing, backend search or application-module acceptance.


## Semantic control hardening (2026-12-10)

All interactive buttons explicitly declare `type="button"`, and all inputs declare their intended `type`. Regression coverage checks explicit control types, unique document IDs and valid in-page fragment targets. This avoids accidental form-submit semantics if forms are introduced later and catches broken navigation anchors. These checks do not imply that prototype controls are connected to backend actions.


## Accessible control naming

The prototype's structural test suite also checks that every button has visible text or an explicit accessible naming attribute, and every input has an accessible label reference. This is a lightweight regression guard; manual assistive-technology testing remains necessary before production release.


## Deep-link and browser-history navigation

The prototype supports URL-addressable module/workspace screens using a `#page=` fragment. Selecting a page updates browser history; Back/Forward restores the prior screen; a valid initial fragment opens the requested page on load. Unknown fragments are ignored safely. This remains client-side prototype navigation, not a production router or authorization boundary.

 
## Navigation restoration and focus management

Returning to Overview restores the original overview markup in place rather than forcing a document reload. This preserves client-side browser history behavior. Dynamically rendered workspace headings are programmatically focusable so keyboard and assistive-technology users can follow page changes. This remains prototype-level navigation and focus management, not a production router.


## Mobile navigation drawer hardening

The responsive navigation drawer includes a dedicated close control, a dismissible backdrop, Escape-to-close behavior, keyboard focus trapping while open, focus restoration to the menu trigger, and background-scroll locking. Selecting a page or returning to a desktop viewport normalizes the drawer state. These behaviors remain client-side prototype navigation and do not provide authorization or production routing.


## Accessible global-search interaction

The global module search exposes combobox/listbox semantics, announces empty-result status, tracks the focused option, supports Arrow Up/Down and Home/End navigation, returns focus to the input at the start of the result list, and closes when keyboard focus leaves the search controls. Search remains local to the static 24-module prototype registry; it is not a backend search service.


## Initialization-order regression guard

Initial URL deep links are applied only after the mobile navigation controls and drawer helpers are initialized. This prevents a valid `#page=` deep link from calling drawer cleanup while its control references are still in the JavaScript temporal dead zone. A regression test locks down the initialization order.


## System theme and accessible theme toggle

The prototype initializes its color scheme from the browser's `prefers-color-scheme` setting and allows an explicit in-session light/dark toggle. The control exposes its selected state with `aria-pressed` and updates its accessible name and tooltip to describe the next available theme. This preference is not persisted and does not affect authentication or account settings.


## Route input validation

The prototype maintains an allowlist of known navigation destinations and registered module IDs/names. Both URL-fragment parsing and the public page-navigation function reject unknown values before rendering. This prevents arbitrary route strings from being inserted into dynamically rendered headings and avoids unsupported navigation states. Production routing must additionally enforce authorization on trusted services.


### Live operating-system theme changes

While the user has not manually selected a theme, the prototype listens for changes to the browser's `prefers-color-scheme` media query and updates the interface accordingly. A manual toggle takes precedence for the remainder of the page session, so later operating-system changes do not override the user's explicit choice. No preference is persisted to storage.


## Global search focus model

Global module search follows the combobox/listbox active-descendant pattern: DOM focus remains on the search input while the active option is exposed with `aria-activedescendant` and `aria-selected`. Arrow Up/Down and Home/End update the active option; Enter activates it; Escape closes the popup. Listbox options are non-interactive option elements rather than nested buttons, and pointer selection remains supported. This avoids moving DOM focus into listbox descendants and keeps keyboard and assistive-technology state aligned.


### Mobile drawer focus sequence

The mobile navigation focus trap derives its ordered focusable controls from the drawer DOM exactly once. The close control is not prepended separately, preventing it from appearing twice in the focus sequence and keeping first/last focus wrapping deterministic.


## Theme-aware foreground contrast

Primary action buttons and the skip link use a theme-specific `--accent-contrast` foreground token instead of a fixed dark text color. The dark theme uses a dark foreground on its light-blue accent; the light theme uses white text on its darker-blue accent. This prevents the primary action and skip-navigation text from becoming low contrast when switching to the light theme.


The frontend regression suite also calculates relative luminance from the dark- and light-theme accent/foreground tokens and enforces the WCAG AA 4.5:1 contrast threshold for primary action text.


## Visible focus after page changes

The Overview root is a programmatic focus target for skip navigation and history restoration, while destination headings receive focus after in-app navigation. The focused heading now receives a visible accent outline in both cases, so the root's layout-level outline suppression does not leave keyboard users without a visible location indicator.


## MAC demo-data control fail-closed regression

The seven prototype demo-data lifecycle controls (Turn ON, Turn OFF, Hide, Show, Seed, Reset and Remove) are generated from the explicit action registries used by both MAC demo-data surfaces. Regression coverage verifies both surfaces independently, including the complete action list and exact disabled button template, including its unavailable-backend explanation. A generic disabled button elsewhere in the document is not sufficient evidence that these privileged controls remain disabled. No client-side action is wired to change demo-data state.


## Accessible-name fallback integrity

Structural regression tests now reject empty `title` naming/description values and require every `aria-labelledby` reference to resolve to an element containing text. These checks complement the existing button/input naming and ARIA ID-reference checks; they do not replace browser or assistive-technology testing.


## HTML parser correctness for accessibility checks

The structural test parser treats HTML void elements (for example `input`, `img`, `meta` and `br`) as elements without end tags. This prevents subsequent document text from being incorrectly attributed to an empty element ID when validating `aria-labelledby` targets. A focused parser regression test locks down this behavior. This remains source-level structural validation, not a browser accessibility audit.


## Persistent browser-only preferences and route recovery

The prototype now offers functional local preferences for color theme (system/light/dark), default workspace perspective, compact information density and reduced motion. Values are stored under a namespaced browser-local key with storage access guarded against unavailable or denied browser storage. Only non-sensitive display preferences are stored; credentials, account details and financial information are excluded. The default workspace changes navigation perspective only and does not grant permissions. Invalid or unknown browser-history fragments restore Overview and are removed from the URL rather than leaving stale content visible. These preferences are local to the current browser and are not synced to an account or backend.


### History-aware click navigation

All delegated navigation controls, including overview actions and module-card drill-downs, call the shared history-aware route entry point. This keeps click navigation, global search, workspace selection, deep links and browser Back/Forward on the same route lifecycle rather than bypassing URL history through the prototype's legacy renderer. A regression test prevents reintroduction of the bypass.


## Real-browser regression coverage

A dedicated Chromium end-to-end suite exercises actual browser interactions rather than source-string checks alone. It covers sidebar navigation and browser history, all 24 module-card drill-downs, overview actions, global search, workspace selection, persistent local preferences, invalid-history recovery, mobile drawer keyboard behavior and the fail-closed MAC demo-data controls. The isolated suite is run as a separate job in `.github/workflows/repository-docs.yml` with pinned Playwright tooling on pull requests and pushes to `main`. It validates the current browser-only prototype; it does not certify production accessibility, authentication, backend integration or financial services.


### Responsive browser coverage

The Chromium suite now visits every OQ-01–OQ-24 module screen at a 320px viewport and checks that the document itself does not horizontally overflow. It also checks Overview at common mobile, tablet and desktop breakpoints. Wide tables and code samples may scroll within their own labelled/contained regions; they must not force page-level horizontal scrolling.


### Invalid initial deep-link recovery

Unknown or malformed initial `#page=` fragments are normalized to the Overview URL during startup. This complements browser-history recovery and ensures the address bar never advertises an unsupported route while the Overview screen is displayed. Structural and Chromium end-to-end regression checks cover both startup and Back/Forward recovery.


### Default workspace landing behavior

The saved browser-local workspace perspective now becomes the landing screen on a clean startup without a URL route. An explicit valid deep link takes precedence, and an invalid deep link is normalized to Overview rather than silently redirecting to a saved workspace. This preserves shareable/deep-linked navigation while making the default-workspace setting operational.


### Semantic color contrast regression

The frontend test suite now evaluates the semantic foreground tokens (`text`, `muted`, `accent`, `accent2`, `warning` and `danger`) against the main page and card surfaces in both dark and light themes. Each tested text/background pairing must meet the WCAG AA 4.5:1 contrast threshold. This complements the existing primary-action contrast test; it is a token-level regression check, not a substitute for full rendered-page accessibility audits.
