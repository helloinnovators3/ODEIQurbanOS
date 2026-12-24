# OQ-17 SQLite Paper Portfolio Store Foundation

## Scope

This adapter persists ordered synthetic paper fills and rebuilds deterministic long-only portfolio projections. It extends the OQ-17 technical foundation; it is not a production portfolio, custody, broker or accounting service.

## Persistence and controls

- File-backed SQLite only; in-memory databases are rejected.
- WAL, FULL synchronous commits, foreign-key enforcement and bounded busy timeout.
- Tenant/workspace/account-scoped fill, source-event and idempotency uniqueness.
- Transactional append validates the complete prior fill sequence plus the candidate before commit.
- Exact idempotent replay returns the original fill; changed-payload key reuse is rejected.
- Projection preserves insertion order because weighted-average cost and realized P&L are sequence-sensitive.
- Scoped reads, bounded fill listing and deterministic connection closure.
- Portfolio projection reads count and ordered fills in one SQLite read transaction; histories above 10,000 fills fail closed rather than silently producing a truncated position snapshot.

## Trust and safety boundary

Trusted scope and fill authenticity must be established upstream. Source-event digests are syntactically validated by the existing projection function but are not independently authenticated here. This adapter accepts only paper-simulation; it does not fetch market data, convert FX, post ledger journals, execute orders, custody assets or connect to brokers.

## Production gaps

Production deployment requires authenticated fill provenance, durable audit, backup/recovery, retention policy, authoritative position snapshots, valuation/mark provenance, FX and corporate-action policy, concurrency/HA design, ledger integration, operational monitoring and finance/control acceptance.

## Tests

Regression coverage includes restart-safe projection, weighted-average cost, realized P&L, ordered provenance, exact replay, changed-payload rejection, duplicate fill/source-event rejection, short-position prevention, scope isolation, paper-only enforcement, rollback and bounded reads.
