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
