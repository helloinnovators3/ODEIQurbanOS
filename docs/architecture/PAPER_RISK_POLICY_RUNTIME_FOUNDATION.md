# Paper Risk Policy Runtime Foundation

**Status:** Partial OQ-18 Risk Engine foundation for synthetic paper simulation only. It is not a complete risk engine and does not authorize live trading.

## Implemented

- Deterministic `IndependentRiskDecision` message envelope aligned to the research-to-paper contract.
- Aggregate synthetic paper exposure evaluation with trusted tenant/workspace/account scope, freshness, currency, gross and per-instrument limits.
- Process-local serialized paper exposure reservations with scoped idempotency, optimistic state isolation, expiry, release and concurrency regression coverage.
- Fail-closed validation of paper-simulation environment, trusted tenant/workspace scope and synthetic provenance.
- Exact intent digest and account-scope binding in the decision.
- Instrument allowlist, positive finite decimal quantity/price, maximum order quantity and maximum order notional checks.
- Explicit rejection reason codes, policy version, caller-supplied audit reference and bounded decision expiry.
- Market orders are rejected until a trusted reference-price contract is supplied.

## Limits

This foundation does not provide durable or distributed reservations, positions sourcing, concentration policy beyond gross/per-instrument limits, leverage, margin, stress testing, VaR/ES, liquidity controls, policy persistence/version governance, durable nonce uniqueness, cryptographic signing, durable audit or production identity integration. The reservation lock protects only callers sharing one process; multiple workers or replicas can still over-allocate. Caller-supplied exposure snapshots and marks may be stale or inconsistent. The caller-supplied audit reference is not proof that an audit record was persisted. It never routes an order.

## Production acceptance path

Integrate authenticated service identity, canonical schema validation, persisted policy versions, transactional shared reservation/idempotency storage, durable tamper-evident audit, authoritative portfolio and market-data context, stress and liquidity controls, independent approval workflows, observability and end-to-end negative tests. Keep live order routing outside this component.
