# Synthetic Paper Portfolio Projection Foundation

**Status:** Partial OQ-17 technical foundation. Synthetic paper simulation only.

## Implemented

- Projects long-only positions from explicitly scoped synthetic paper fills.
- Enforces tenant, workspace, account-scope and paper financial-domain isolation.
- Requires unique fill and source-event references, instrument references, currency codes and source-event digests.
- Uses canonical positive decimal strings and Decimal arithmetic.
- Calculates weighted average cost for buys and realized P&L for sells.
- Rejects sells that would create a short position.
- Produces deterministic, sorted position output.
- Values positions from explicit caller-supplied paper marks, enforcing exact tenant/workspace/account scope, currency/instrument matching, timezone-aware timestamps, freshness limits and duplicate/missing-mark rejection.
- Calculates market value and unrealized P&L per instrument/currency; reports currency totals without implicit FX conversion.
- Validates projected instrument/currency identity and canonical signed-decimal realized P&L before valuation.
- Supports closed zero-quantity positions only when their average cost is also zero.

## Limitations

This is a pure projection function, not a durable portfolio service. It does not authenticate fill or price provenance, fetch market data, perform FX conversion, handle shorts, corporate actions, fees, financing, margin, attribution, tax lots, persistence, concurrency, ledger reconciliation or frontend/API integration. The caller remains responsible for obtaining marks from an authorized and licensed source and passing the intended valuation timestamp and freshness tolerance. The valuation helper is a pure calculation, not a market-data entitlement decision. The input sequence is authoritative for this reference implementation; production must use a trusted, ordered and replayable event stream.

No broker, customer-asset, custody, payment or live trading access is present.

## Production acceptance work

Add signed and independently verified fill and mark events, durable event storage and replay checkpoints, idempotent transactional projection updates, licensed price/FX services, fees and corporate actions, short/derivative support where approved, reconciliation against the ledger, portfolio limits and exposure aggregation, observability, API authorization and end-to-end tests.


## Ordered source-event provenance

Each projected position now retains the ordered fill references and source-event references that contributed to it. The order is the caller-supplied processing order because weighted-average cost and realised P&L are sequence-sensitive. The projection does not mutate input fills. This provenance is an audit aid; it does not independently authenticate fills or create ledger postings.
