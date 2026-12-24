# Paper Simulation Runtime Foundation

**Status:** Synthetic-only paper-order acceptance foundation; not a complete OQ-14 Paper Trading or OQ-15 OMS module.

## Implemented

- Accepts only messages explicitly scoped to `paper-simulation`.
- Requires synthetic provenance on both the order intent and independent risk decision.
- Binds the risk decision to the exact order-intent digest and account scope.
- Checks decision issuance/expiry timestamps and rejects naive, future-issued or expired decisions.
- Requires a separate authorization callback.
- Validates positive finite decimal quantity and limit price.
- Enforces tenant/workspace context and idempotent order acceptance.
- Produces an ACCEPTED order with zero fills; this component does not simulate fills or connect to a broker.

## Explicit non-production limits

The store is in-memory and not durable, transactional, concurrent-safe or tamper-evident. Risk and authorization are injected callbacks/data, not trusted production services. There is no market-data feed, matching engine, slippage/fee model, order lifecycle worker, fill generator, portfolio/ledger posting, audit persistence, user interface or live broker adapter. This component cannot submit live orders and must not be used with real funds.

## Production acceptance path

Integrate a trusted risk service and identity boundary; add durable order/idempotency persistence, append-only audit, deterministic matching and fill simulation, fee/slippage models, lifecycle transitions, ledger reconciliation, tenant isolation and end-to-end acceptance tests. Keep live execution outside this service.
