# ODEIQurbanOS

**ODEIQurbanOS** is the project and platform documented in this repository, owned by Open Innovations Platforms and Technologies (OIPTECH) within the ODEI Multi-Ecosystem.

The canonical project and repository identity is **ODEIQurbanOS**. Original supplied blueprint filenames and source titles are retained only as source-document provenance; they do not rename this project.

> **Implementation status:** The product blueprints and 24-module target inventory are now documented. This is a proposed target-state specification, not evidence of completed application functionality. No OQ module is currently verified as built.

## Start here

- [Complete visual architecture and project map](docs/architecture/ODEIQURBANOS_COMPLETE_VISUAL_ARCHITECTURE.md)
- [Global ecosystem research and parallel module delivery plan](docs/architecture/GLOBAL_ECOSYSTEM_RESEARCH_AND_PARALLEL_DELIVERY.md)
- [Global ecosystem research addendum — 2026-12-23](docs/research/GLOBAL_ECOSYSTEM_RESEARCH_ADDENDUM_2026-12-23.md)
- [Research-to-paper-trading integration contracts](docs/architecture/RESEARCH_TO_PAPER_TRADING_CONTRACTS.md)
- [Machine-readable contracts, fixtures and conformance tests](contracts/README.md)
- [Identity, tenant and policy decision contract](docs/architecture/IDENTITY_TENANT_POLICY_CONTRACT.md)
- [Identity policy runtime foundation](docs/architecture/IDENTITY_POLICY_RUNTIME_FOUNDATION.md)
- [Paper risk policy runtime foundation](docs/architecture/PAPER_RISK_POLICY_RUNTIME_FOUNDATION.md)
- [Portfolio, Quant Ledger and Treasury Separation Contract](docs/architecture/FINANCIAL_LEDGER_PORTFOLIO_RECONCILIATION_CONTRACT.md)
- [Research, Strategy and Reproducibility Contract](docs/architecture/RESEARCH_STRATEGY_REPRODUCIBILITY_CONTRACT.md)
- [MAC, MAD, demo-data and environment operations contract](docs/architecture/MAC_MAD_DEMO_DATA_OPERATIONS_CONTRACT.md)
- [SQLite MAC demo-data metadata persistence foundation](docs/architecture/SQLITE_MAC_DEMO_DATA_FOUNDATION.md)
- [Platform blueprint index](docs/blueprints/README.md)
- [Complete platform blueprint — Version 1.0](docs/blueprints/ODEIQURBANOS_PLATFORM_BLUEPRINT_V1.md)
- [Mandatory platform-wide enhancements — Version 2.0](docs/blueprints/ODEIQURBANOS_PLATFORM_BLUEPRINT_V2.md)
- [Product requirements baseline](docs/PRODUCT_REQUIREMENTS.md)
- [24-module register](docs/MODULE_REGISTER.md)
- [Execution roadmap](ROADMAP.md)
- [Demo-data requirements](docs/DEMO_DATA_REQUIREMENTS.md)
- [Multi-dimensional AI agent operational contract](docs/AI_AGENT_OPERATIONAL_CONTRACT.md)
- [AI model governance lifecycle contract](docs/architecture/AI_MODEL_GOVERNANCE_CONTRACT.md)

Version 2.0 extends Version 1.0; it does not replace it. The original security, risk, compliance, financial-separation, regulatory and simulation-first requirements remain in force.

## Project governance

- Keep implementation, tests, documentation, module accounting and roadmap synchronized.
- Fix verified inconsistencies rather than documenting contradictory states.
- Autonomously merge every eligible, mergeable ODEIQurbanOS pull request without waiting for another prompt, provided repository protections, required reviews and required checks are satisfied. Never bypass repository controls.
- A module is **Built** only after working functionality is merged and its acceptance evidence passes. A screen, placeholder, route or scaffold is not sufficient.
- Keep experimental/demo data isolated from production data.

## MAC-governed demo data

The required Master Admin Console (MAC) demo-data controls are **Turn ON, Turn OFF, Hide, Show, Seed, Reset and Remove**. The full MAC/MAD application capabilities remain requirements. A development/test-only metadata state machine exists, and PR #179 proposes durable SQLite persistence for its namespace state and idempotency results. Neither provides a production MAC UI, application-record fixture loader, verified deletion worker or complete audit/retention service. All demo data must remain isolated from real users, production financial records, customer funds and live execution.

## Product safety principles

- Research, backtesting and paper trading precede any live execution.
- Independent deterministic risk and compliance controls cannot be overridden by AI or strategy code.
- Customer payment funds, customer trading assets, broker-held assets and OIPTECH corporate funds remain separate.
- Live execution and regulated services require separate legal, provider, security and operational gates.
- No guaranteed-return or risk-free trading claims.

## Current module accounting

| Metric | Count |
|---|---:|
| Target modules in supplied blueprint | 24 |
| Verified built | 0 |
| In progress | 0 |
| Remaining | 24 |

See the [Roadmap](ROADMAP.md) for workstream status and evidence.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for working agreements. Changes should include tests and documentation appropriate to their scope.
