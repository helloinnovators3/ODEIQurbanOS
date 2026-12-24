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

## Limitations

This is a pure projection function, not a durable portfolio service. It does not authenticate fill provenance, value open positions to market, calculate unrealized P&L, handle shorts, corporate actions, FX conversion, fees, financing, margin, attribution, tax lots, persistence, concurrency, ledger reconciliation or frontend/API integration. The input sequence is authoritative for this reference implementation; production must use a trusted, ordered and replayable event stream.

No broker, customer-asset, custody, payment or live trading access is present.

## Production acceptance work

Add signed and independently verified fill events, durable event storage and replay checkpoints, idempotent transactional projection updates, price/FX valuation services, fees and corporate actions, short/derivative support where approved, reconciliation against the ledger, portfolio limits and exposure aggregation, observability, API authorization and end-to-end tests.
