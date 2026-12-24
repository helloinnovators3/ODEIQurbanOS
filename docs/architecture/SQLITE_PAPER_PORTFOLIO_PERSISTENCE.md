# SQLite paper portfolio persistence foundation

## Scope

Persists ordered synthetic paper fills in file-backed SQLite and derives positions using the existing deterministic, long-only portfolio projection validator.

## Guarantees

- Explicit tenant, workspace and account scope checks against trusted caller context.
- Explicit paper-simulation financial domain; no live execution path.
- Append-only fill rows with unique scoped fill, source-event and idempotency references.
- Exact idempotent replay; changed payload under an existing key is rejected.
- Transactional BEGIN IMMEDIATE writes, WAL, FULL synchronous commits, bounded busy timeout and deterministic connection closure.
- Existing fill sequence plus candidate fill is validated before insert; invalid sells and short positions are rejected.
- Restart-safe ordered reads and projection reuse existing weighted-average-cost and realized-P&L rules.
- Bounded reads (maximum 1,000 rows).

## Limitations

This is a paper-only persistence foundation. It does not authenticate upstream fill evidence, verify broker executions, fetch market marks, perform valuation or FX, post ledger journals, reconcile external accounts, or access customer assets, custody or live trading. Trusted scope must come from an authenticated upstream boundary. Projection is limited to the first 1,000 fills and must not be represented as complete when the account exceeds that bound. Local SQLite is not distributed high availability.

## Verification

Tests cover restart-safe projection, exact replay, changed-payload rejection, duplicate identities, scope isolation, short-position rejection, file-backed-only operation and bounded reads.
