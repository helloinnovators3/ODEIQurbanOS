# ODEIQurbanOS machine-readable contracts

This directory contains versioned, language-neutral contract artifacts. It does not contain production service implementations.

## Research-to-paper-trading v1

- Schema: [research-paper-v1.message.schema.json](schemas/research-paper-v1.message.schema.json)
- Valid synthetic examples: [research-paper-v1.valid-messages.json](fixtures/research-paper-v1.valid-messages.json)
- Conformance tests: [test_research_paper_contract.py](../tests/test_research_paper_contract.py)
- Human-readable semantics: [Research-to-Paper-Trading Integration Contracts](../docs/architecture/RESEARCH_TO_PAPER_TRADING_CONTRACTS.md)

The schema covers seven message families: market-data observation, immutable research dataset, paper order intent, independent risk decision, paper-order lifecycle, simulated fill and paper-ledger posting.

The standard-library conformance suite exercises authenticated tenant/workspace scope, paper-only environment, synthetic provenance, deterministic dataset metadata, exact-intent risk authorization, decision expiry and nonce replay, idempotency, overfill prevention and balanced ledger entries.

The test suite is not a full JSON Schema validator and is not a production OMS/risk/ledger runtime. Production services must validate the published schema and repeat all authorization and safety checks server-side. The schema deliberately contains no live-order, broker credential, payment, custody or real-funds command.

## Versioning

- A compatible additive change may increment the minor contract version after review.
- A breaking field, enum or semantic change requires a major version and an explicit migration plan.
- Unknown major versions are rejected.
- Fixtures and conformance tests must be updated with each contract change.
- Tenant scope is always taken from authenticated server context; caller-supplied scope is only checked, never trusted as authority.


## Identity, tenant and policy v1

- Human-readable semantics: [Identity, Tenant and Policy Decision Contract](../docs/architecture/IDENTITY_TENANT_POLICY_CONTRACT.md)
- Schema: [identity-policy-v1.message.schema.json](schemas/identity-policy-v1.message.schema.json)
- Valid examples: [identity-policy-v1.valid-messages.json](fixtures/identity-policy-v1.valid-messages.json)
- Conformance tests: [test_identity_tenant_policy_contract.py](../tests/test_identity_tenant_policy_contract.py)

The five message families are authenticated actor context, authorization request, policy decision, approval record and security audit event. Tests exercise session/audience/expiry, trusted tenant/workspace scope, high-risk MFA, exact action/resource/environment/parameter binding, deny and expiry behavior, nonce replay, independent approval and secret-free redacted audit evidence. These tests are not a production identity provider or policy engine.


## Financial control v1

- Human-readable semantics: [Portfolio, Quant Ledger and Treasury Separation Contract](../docs/architecture/FINANCIAL_LEDGER_PORTFOLIO_RECONCILIATION_CONTRACT.md)
- Schema: [financial-control-v1.message.schema.json](schemas/financial-control-v1.message.schema.json)
- Synthetic examples: [financial-control-v1.valid-messages.json](fixtures/financial-control-v1.valid-messages.json)
- Conformance tests: [test_financial_control_contract.py](../tests/test_financial_control_contract.py)

The four message families are derived portfolio projection, double-entry paper-ledger journal, reconciliation break and simulated settlement reference. Tests enforce tenant/workspace and paper-domain boundaries, decimal-only amounts, idempotent journal posting, per-currency balancing, stale-valuation visibility, material-break evidence and independent settlement confirmation. This is not a payment, custody, broker or real settlement integration.


## Research and strategy v1

- Human-readable semantics: [Research, Strategy and Reproducibility Contract](../docs/architecture/RESEARCH_STRATEGY_REPRODUCIBILITY_CONTRACT.md)
- Schema: [research-strategy-v1.message.schema.json](schemas/research-strategy-v1.message.schema.json)
- Synthetic examples: [research-strategy-v1.valid-messages.json](fixtures/research-strategy-v1.valid-messages.json)
- Conformance tests: [test_research_strategy_contract.py](../tests/test_research_strategy_contract.py)

The five message families are indicator definition, immutable strategy version, research signal, reproducible backtest run and non-executable arbitrage opportunity. Tests cover no-lookahead decision cutoffs, indicator warm-up, strategy sandbox capabilities, AI provenance, immutable backtest inputs/cost model/seed and arbitrage quote freshness, entitlement and net-edge after costs.


## Market-data entitlement v1

- Schema: [market-data-entitlement-v1.message.schema.json](schemas/market-data-entitlement-v1.message.schema.json)
- Synthetic examples: [market-data-entitlement-v1.valid-messages.json](fixtures/market-data-entitlement-v1.valid-messages.json)
- Conformance tests: [test_market_data_entitlement_contract.py](../tests/test_market_data_entitlement_contract.py)
- Research rationale: [Global Ecosystem Research Addendum](../docs/research/GLOBAL_ECOSYSTEM_RESEARCH_ADDENDUM_2026-12-23.md#93-market-data-licensing-operations-are-becoming-machine-readable)

The contract records provider/agreement/dataset scope, subject identity, requested use, explicit permitted uses, entitlement state and effective window, geography, evidence references, policy version and reason codes. Conformance checks fail closed for unknown, expired or revoked entitlements, unlicensed purposes, expired validity windows and mismatched authenticated tenant/workspace scope. It is an architecture-neutral contract and synthetic fixture set, not a provider licence, production entitlement service or authorization to redistribute data or use it for AI/ML training.


## MAC demo-data lifecycle v1

- Human-readable semantics: [MAC Demo-Data Lifecycle Contract](../docs/architecture/MAC_DEMO_DATA_LIFECYCLE_CONTRACT.md)
- Schema: [demo-data-lifecycle-v1.message.schema.json](schemas/demo-data-lifecycle-v1.message.schema.json)
- Synthetic examples: [demo-data-lifecycle-v1.valid-messages.json](fixtures/demo-data-lifecycle-v1.valid-messages.json)
- Conformance tests: [test_demo_data_lifecycle_contract.py](../tests/test_demo_data_lifecycle_contract.py)

The seven actions are TURN_ON, TURN_OFF, HIDE, SHOW, SEED, RESET and REMOVE. Commands are restricted to development/test, trusted tenant/workspace context, synthetic-only data and no external side effects. SEED requires a dataset reference; RESET/REMOVE require independent approval. This package is a contract and test harness, not a production MAC implementation.


## AI model governance v1

- Human-readable semantics: [AI Model Governance Contract](../docs/architecture/AI_MODEL_GOVERNANCE_CONTRACT.md)
- Schema: [ai-model-governance-v1.message.schema.json](schemas/ai-model-governance-v1.message.schema.json)
- Synthetic examples: [ai-model-governance-v1.valid-messages.json](fixtures/ai-model-governance-v1.valid-messages.json)
- Conformance tests: [test_ai_model_governance_contract.py](../tests/test_ai_model_governance_contract.py)

The five evidence families are model inventory, evaluation, independent approval, monitoring and incident response. Tests enforce tenant/workspace and non-production boundaries, immutable model digests, explicit data-rights evidence, no self-approval, bounded tool authority, monitoring escalation and incident containment. This is not a production model registry, evaluation runtime or AI deployment approval service.


## Paper portfolio-to-ledger reconciliation runtime foundation

- Runtime: [paper_reconciliation.py](../src/odeiqurbanos/ledger/paper_reconciliation.py)
- Conformance tests: [test_paper_portfolio_ledger_reconciliation.py](../tests/test_paper_portfolio_ledger_reconciliation.py)
- Runtime semantics: [Paper Portfolio-to-Ledger Reconciliation Foundation](../docs/architecture/PAPER_PORTFOLIO_LEDGER_RECONCILIATION_RUNTIME_FOUNDATION.md)

The read-only synthetic runtime compares caller-supplied portfolio and ledger balances using explicit account mappings, sign conventions, per-currency decimal tolerances and a shared as-of cut-off. It rejects cross-scope/non-paper snapshots, implicit sign policy, reused or unknown references, mixed currencies and non-canonical decimal inputs. It never posts journals, infers accounting policy, converts FX or clears breaks. This is a technical foundation only; OQ-17/OQ-19/OQ-20 remain formally blocked and the module counts do not change.


### Market-data rights and AI use — implementation interpretation

The entitlement contract's distinct `ai_inference`, `ai_training`, `research`, `non_display_trading`, `derived_data` and `redistribution` purposes must be evaluated independently against the exact provider agreement and dataset. A grant for one purpose does not imply a grant for another. In particular, do not infer that display, research or inference permission authorizes training/fine-tuning, retrieval grounding, third-party model submission, commercial derived-data output or redistribution.

Provider rights may depend on the user/device/service identity, venue, territory, product, display/non-display classification, AI hosting arrangement, downstream recipient and agreement version. Production entitlement enforcement must therefore bind the decision to the applicable agreement and evidence, fail closed when rights are unknown, expired or revoked, and record the specific use decision. Provider policy and agreement terms control; this contract does not grant rights.

This interpretation is informed by the London Stock Exchange 2026 Market Data Policy Guidelines, LSEG's October 2026 machine-readable licensing initiative and Cboe's Market Data Policies. See the [Global Ecosystem Research Addendum](../docs/research/GLOBAL_ECOSYSTEM_RESEARCH_ADDENDUM_2026-12-23.md#15-cross-jurisdiction-ai-governance-developments--octoberdecember-2026).


## Developer Platform webhook delivery v1

- Schema: [developer-webhook-v1.message.schema.json](schemas/developer-webhook-v1.message.schema.json)
- Synthetic example: [developer-webhook-v1.valid-messages.json](fixtures/developer-webhook-v1.valid-messages.json)
- Conformance tests: [test_developer_webhook_contract.py](../tests/test_developer_webhook_contract.py)
- Runtime verifier: [webhooks.py](../src/odeiqurbanos/developer/webhooks.py)
- Human-readable semantics: [Developer Platform Webhook Security Contract](../docs/architecture/DEVELOPER_PLATFORM_WEBHOOK_CONTRACT.md)

The envelope separates event identity from delivery-attempt identity and binds API major version, event type and tenant/workspace references. The bounded verifier authenticates timestamp plus exact raw request bytes with HMAC-SHA256, checks a timezone-aware timestamp window and uses constant-time digest comparison. It does not provide endpoint authorization, secret storage/rotation, durable replay protection, queueing, retries or a production delivery service.


## Developer Platform webhook delivery lifecycle

- Runtime: [delivery_lifecycle.py](../src/odeiqurbanos/developer/delivery_lifecycle.py)
- Tests: [test_developer_webhook_delivery_lifecycle.py](../tests/test_developer_webhook_delivery_lifecycle.py)
- Lifecycle semantics: [Developer Platform Webhook Delivery Lifecycle](../docs/architecture/DEVELOPER_PLATFORM_WEBHOOK_DELIVERY_LIFECYCLE.md)

This pure state machine validates bounded delivery attempts, retry scheduling, terminal delivery and independently approved dead-letter replay. It is not a queue, scheduler, HTTP dispatcher or durable inbox.


## OQ-18 aggregate paper exposure policy

- Runtime: [paper_exposure.py](../src/odeiqurbanos/risk/paper_exposure.py)
- Tests: [test_paper_exposure.py](../tests/test_paper_exposure.py)
- Design and limitations: [Paper Aggregate Exposure Foundation](../docs/architecture/PAPER_AGGREGATE_EXPOSURE_FOUNDATION.md)

The evaluator calculates gross and per-instrument marked exposure for one trusted, synthetic paper account in one currency. It fails closed on scope, provenance, timestamp, currency, mark and policy errors. It does not provide cross-account aggregation, FX, margin, VaR, stress, durable reservations or live trading authority.


## OQ-23 subscription entitlement contract

- Schema: [subscription-entitlement-v1.message.schema.json](schemas/subscription-entitlement-v1.message.schema.json)
- Synthetic fixtures: [subscription-entitlement-v1.valid-messages.json](fixtures/subscription-entitlement-v1.valid-messages.json)
- Conformance tests: [test_subscription_entitlement_contract.py](../tests/test_subscription_entitlement_contract.py)
- Semantics and limitations: [Subscription Entitlement Contract Foundation](../docs/architecture/SUBSCRIPTION_ENTITLEMENT_CONTRACT_FOUNDATION.md)

The contract defines tenant/workspace-scoped feature and quota decisions. It does not process payments, collect payment credentials, or infer paid status without trusted billing evidence.


## OQ-01 tenant/workspace lifecycle contract

- Schema: [tenant-workspace-lifecycle-v1.message.schema.json](schemas/tenant-workspace-lifecycle-v1.message.schema.json)
- Synthetic fixtures: [tenant-workspace-lifecycle-v1.valid-messages.json](fixtures/tenant-workspace-lifecycle-v1.valid-messages.json)
- Conformance tests: [test_tenant_workspace_lifecycle_contract.py](../tests/test_tenant_workspace_lifecycle_contract.py)
- Semantics and limitations: [Tenant and Workspace Lifecycle Contract Foundation](../docs/architecture/TENANT_WORKSPACE_LIFECYCLE_CONTRACT_FOUNDATION.md)

The event contract specifies explicit lifecycle transitions, tenant/workspace scope, version advancement, idempotency, policy evidence and independent approval for sensitive state changes. It does not provision resources or grant access.


## Market-intelligence event v1

- Schema: [market-intelligence-event-v1.message.schema.json](schemas/market-intelligence-event-v1.message.schema.json)
- Synthetic fixture: [market-intelligence-event-v1.valid-messages.json](fixtures/market-intelligence-event-v1.valid-messages.json)
- Runtime validator: [events.py](../src/odeiqurbanos/intelligence/events.py)
- Tests: [test_market_intelligence_events.py](../tests/test_market_intelligence_events.py)
- Semantics: [Market Intelligence Event Contract Foundation](../docs/architecture/MARKET_INTELLIGENCE_EVENT_CONTRACT_FOUNDATION.md)

The contract preserves source and rights references, content digest, transformation version, publication/observation times, event classification, instrument/geographic scope, permitted uses and retention metadata. It contains only normalized metadata and a bounded summary; it does not license, ingest or redistribute third-party content. Consumers must resolve the source-rights reference through the trusted OQ-05 entitlement authority. This is not a production news or intelligence ingestion service.
