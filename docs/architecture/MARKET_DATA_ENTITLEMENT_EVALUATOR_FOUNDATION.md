# OQ-05 market-data entitlement evaluator foundation

**Status:** deterministic, non-production consumer of the versioned market-data entitlement decision contract.

## Implemented

- Closed envelope and payload shape validation.
- Trusted tenant/workspace scope binding.
- Exact provider, agreement, dataset, venue and subject binding.
- Use-case validation across display, non-display trading, research, backtesting, AI inference, AI training, derived data, redistribution and export.
- Explicit upstream deny is preserved and cannot be overridden by the consumer.
- Active status, effective-time window and geography enforcement.
- Unique permission lists, evidence references, reason codes and timezone-aware timestamps.
- Fail-closed outcomes for unknown, expired, revoked, mismatched or malformed entitlement data.

## Security and licensing boundaries

The evaluator consumes a trusted upstream decision; it does not inspect the provider agreement, determine whether a contract is legally valid, prove that a provider granted rights, connect to a market-data source, meter licensed usage or authorize redistribution independently. It must only receive decisions from a separately authenticated and authorized rights authority. Provider-specific licensing, contract evidence, subject/device reporting, revocation propagation, retention, derived-data lineage and audit remain production requirements.

## Files

- Contract: [market-data entitlement schema](../../contracts/schemas/market-data-entitlement-v1.message.schema.json)
- Synthetic fixtures: [market-data entitlement fixtures](../../contracts/fixtures/market-data-entitlement-v1.valid-messages.json)
- Runtime: [entitlements.py](../../src/odeiqurbanos/marketdata/entitlements.py)
- Tests: [test_market_data_entitlements_runtime.py](../../tests/test_market_data_entitlements_runtime.py)

This foundation does not change formal OQ-05 module acceptance status.
