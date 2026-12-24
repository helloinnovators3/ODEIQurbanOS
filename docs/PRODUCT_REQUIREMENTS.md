# ODEIQurbanOS Product Requirements Baseline

**Source baseline:** ODEIQurbanOS Complete Platform Blueprint Version 1.0 and Version 2.0 enhancement supplement, both dated 3 December 2026.  
**Status:** Source requirements recovered and documented; a draft acceptance decomposition for all 24 modules is recorded; formal product-owner and architecture approval remain open.  
**Product owner in source:** Open Innovations Platforms and Technologies (OIPTECH).  
**Ecosystem:** ODEI Multi-Ecosystem.

## Governing documents

- [Version 1.0 complete platform blueprint](blueprints/ODEIQURBANOS_PLATFORM_BLUEPRINT_V1.md)
- [Version 2.0 mandatory enhancements](blueprints/ODEIQURBANOS_PLATFORM_BLUEPRINT_V2.md)
- [MAC, MAD, demo-data and environment operations contract](architecture/MAC_MAD_DEMO_DATA_OPERATIONS_CONTRACT.md)

Version 2.0 extends Version 1.0. It retains the original requirements and is authoritative for MAC, MAD, environment-variable governance, Vercel synchronization and demo-data lifecycle.

## Product definition

ODEIQurbanOS is an AI-powered quantitative finance, algorithmic trading, market intelligence and portfolio technology platform. It is not simply a trading bot. It separates market data, research, strategy development, simulation, AI intelligence, independent risk authorization, order management, execution, accounting, compliance and commercial services.

The first release principle is research, backtesting and paper trading first. Live execution is a later gated capability; it is not enabled by default and requires provider approval, jurisdiction/legal analysis, security testing and operational readiness.

## Product boundaries and ecosystem integrations

| System | Boundary |
|---|---|
| OIPTECH | Product ownership, strategy and organisational oversight |
| ODEI Multi-Ecosystem | Shared identity, governance, infrastructure and interoperability |
| ODEIQurbanOS | Market intelligence, research, strategies, orders, portfolios and trading records |
| ODELPay HUB | Authorised payment, wallet, payment execution and settlement orchestration |
| ODEI ID | Identity, authentication and access management |
| ODEI CentCom | Cross-ecosystem governance and coordination |
| ODEIQurbanOS Ledger | Trading accounting, positions, fees and reconciliation |

ODEIQurbanOS must not duplicate ODELPay HUB's payment/wallet ledger. A successful payment is not proof of broker account credit. Customer payment funds, trading assets, broker-held assets and corporate funds must remain separate.

## Target users

Individual and professional traders; quantitative analysts and researchers; developers; institutional investors; asset managers and funds; financial institutions; brokers and exchanges; universities; and enterprise clients.

## Functional baseline

The product consists of 24 core modules OQ-01 through OQ-24, registered individually in [MODULE_REGISTER.md](MODULE_REGISTER.md). Draft module-level acceptance criteria and proposed prerequisites are recorded in [MODULE_ACCEPTANCE_CRITERIA.md](MODULE_ACCEPTANCE_CRITERIA.md); they require product-owner, architecture and control-owner approval before implementation. The six functional divisions and cross-cutting capabilities are described in the Version 1.0 blueprint.

## Mandatory Version 2.0 platform-wide capabilities

1. **Master Admin Console (MAC):** configuration control plane for policies, environment profiles, secret references, module registry, deployment integrations, demo-data lifecycle and privileged administration.
2. **Master Admin Dashboard (MAD):** read-optimised operational view of module delivery, health, environment synchronization, demo-data state, incidents, test evidence and platform readiness.
3. **Module accounting:** MAD displays total, verified-built, remaining, completion percentage and full status for OQ-01 through OQ-24, derived from authoritative evidence.
4. **Environment-variable governance:** every variable is inventoried with name, description, owner, classification, sensitivity, required/optional state, environment scope, target mapping, validation and lifecycle policy.
5. **Secret management:** secret values remain in an approved secret manager/KMS. MAC stores references and metadata, not plaintext secrets.
6. **Vercel synchronization:** secure autonomous synchronization to reviewed Vercel mappings, initially Development and Preview; retries, redacted logs, drift detection, deployment verification and recovery are required. Production sync requires explicit approvals, least privilege, rollback and independent review.
7. **Demo-data lifecycle:** MAC supports Turn ON, Turn OFF, Hide, Show, Seed, Reset and Remove with scoped permissions and auditability.
8. **Autonomous test orchestration:** repeatable seed → test → verify → report → cleanup workflow with MAD evidence publication and cleanup proof.
9. **Module evidence:** all modules publish owner, status, health, dependencies, test evidence and release state to MAD.

## Security, risk and financial boundaries

- Independent deterministic risk and compliance controls must not be overridden by AI or strategy code.
- Risk controls include pre-trade and post-trade checks, limits, monitoring and emergency stop/kill-switch capability.
- Maintain auditability and reproducibility for strategies, decisions, orders and financial records.
- Demo data must be isolated from real users, production financial records, customer funds and live execution.
- Do not store plaintext secrets in source control, application configuration records or logs.
- Live execution, custody, investment recommendations, portfolio management, payments and crypto/VASP services require separate jurisdiction-specific legal and authorization assessment.
- No guaranteed returns or risk-free automated trading claims.

## Architecture and technology principles from the source

The blueprint proposes a MongoDB-native operational data architecture, with specialised time-series/analytical storage for high-volume market data where justified. It identifies ODEI ID for identity, ODELPay HUB for approved payment integration, a separate Quant Ledger, versioned APIs beginning at `/api/v1`, OpenAPI 3.1, and Vercel for mapped deployment environment synchronization. These are source-proposed design choices; detailed architecture decisions, provider rights, infrastructure mapping and implementation acceptance still require review.

## Delivery and acceptance

The source proposes an 18-month planning horizon and approximately 90-day functional MVP target; these are planning targets, not delivery guarantees. The MVP acceptance flow must work end-to-end: identity/workspace → market data → strategy creation → AI-assisted explanation/test specification → backtest with fees/slippage → simulated execution → independent risk evaluation → portfolio/ledger update → reproducible report → audit trace.

A UI alone is not acceptance. Working integration, tests, security review, operational documentation and signed acceptance evidence are required.

## Open decisions and approvals

- Formal product-owner approval of the supplied Version 2.0 baseline and any amendments.
- Detailed acceptance criteria and dependencies for each OQ module.
- MAC/MAD role and approval matrix, privileged-access model and threat model.
- Environment-variable catalogue, secret manager/KMS selection and actual Vercel project/environment mappings.
- Demo-data tenancy/environment scope, retention, deletion/recovery and external side-effect policy.
- Provider/data licensing and geographic eligibility.
- Current legal/regulatory analysis for each intended service and jurisdiction.
- Deployment, resilience, availability, recovery, accessibility and operational targets.
- Detailed architecture decisions and implementation sequencing.

Do not claim these open decisions or any application capability are complete merely because the source blueprint describes them.
