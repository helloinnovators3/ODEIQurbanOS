# Paper Risk Policy Runtime Foundation

**Status:** Partial OQ-18 Risk Engine foundation for synthetic paper simulation only. It is not a complete risk engine and does not authorize live trading.

## Implemented

- Deterministic `IndependentRiskDecision` message envelope aligned to the research-to-paper contract.
- Fail-closed validation of paper-simulation environment, trusted tenant/workspace scope and synthetic provenance.
- Exact intent digest and account-scope binding in the decision.
- Instrument allowlist, positive finite decimal quantity/price, maximum order quantity and maximum order notional checks.
- Explicit rejection reason codes, policy version, caller-supplied audit reference and bounded decision expiry.
- Market orders are rejected until a trusted reference-price contract is supplied.

## Limits

This foundation does not provide portfolio/exposure aggregation, positions, concentration, leverage, margin, stress testing, VaR/ES, market-data freshness, liquidity controls, policy persistence/version governance, nonce uniqueness storage, cryptographic signing, durable audit, concurrency safety or production identity integration. The caller-supplied audit reference is not proof that an audit record was persisted. It never routes an order.

## Production acceptance path

Integrate authenticated service identity, canonical schema validation, persisted policy versions, atomic nonce/idempotency storage, durable tamper-evident audit, portfolio and market-data context, exposure aggregation, stress and liquidity controls, independent approval workflows, observability and end-to-end negative tests. Keep live order routing outside this component.
