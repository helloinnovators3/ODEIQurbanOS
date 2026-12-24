# OQ-14 SQLite Paper-Order Persistence Foundation

## Purpose and boundary

This foundation adds file-backed persistence to the existing synthetic paper-order acceptance runtime. It is restricted to the `paper-simulation` financial domain. It has no broker, exchange, live order, customer-money, payment, custody or corporate-ledger connectivity. A successful write is an accepted synthetic paper order, not a fill or settlement.

## Behavior

- Reuses the existing `submit_paper_order` validator as the acceptance authority.
- Requires trusted tenant/workspace scope, synthetic provenance, exact intent-to-risk binding, a currently valid independent paper-risk approval and a current authorization callback.
- Persists accepted order identity, instrument, side, canonical quantity/limit price, original intent and initial accepted lifecycle state.
- Uses file-backed SQLite, WAL, `synchronous=FULL`, bounded busy timeout and `BEGIN IMMEDIATE` to serialize acceptance across connections.
- Enforces unique tenant/workspace/domain/order references and idempotency keys.
- Returns the original order for an exact idempotent replay, including after restart.
- Rejects reuse of an idempotency key with a changed intent.
- Rejects a duplicate order reference with a different idempotency key.
- Provides scope-bound order lookup and counts.

## Safety and limitations

- In-memory and SQLite adapters remain non-production technical foundations.
- The adapter stores acceptance only; it does not implement matching, fills, cancellations, fees, slippage, settlement or ledger posting.
- The authorization callback and risk decision must be supplied by trusted upstream services; this adapter does not authenticate them.
- SQLite is a single-host persistence option, not a distributed database or high-availability deployment.
- No production readiness, financial authorization or regulated activity is implied.

## Verification

The test suite covers synthetic acceptance, restart persistence, exact replay, changed-payload replay rejection, duplicate references, tenant/workspace isolation, concurrent exact replay and rejection of in-memory databases.


## SQLite busy-timeout validation

The SQLite adapter requires a numeric, non-boolean, finite, positive
busy-timeout value. Boolean, zero, negative, NaN and positive/negative
infinity values are rejected during construction, before SQLite connection
configuration. Automated regression tests cover these invalid boundaries.

