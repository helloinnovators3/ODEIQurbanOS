# SQLite Paper Ledger Persistence Foundation

**Module:** OQ-19 Quant Ledger  
**Status:** Non-production technical foundation  
**Financial domain:** Synthetic `paper-simulation` only

## Purpose

This adapter adds file-backed SQLite persistence to the existing synthetic paper-journal validator. It retains the existing journal rules and rebuilds in-memory indexes from persisted records for each operation. Writes use SQLite `BEGIN IMMEDIATE`, WAL mode, full synchronous commits, scoped unique constraints and a configurable busy timeout.

## Implemented

- File-backed SQLite database; in-memory database paths are rejected.
- Atomic posting transaction with serialization across independent SQLite connections.
- Unique tenant/workspace/domain-scoped journal, source-event and idempotency identities.
- Exact idempotent replay; changed payload reuse is rejected.
- Existing balanced-entry, currency precision, scope and exact-reversal validation is reused.
- Restart-safe journal retrieval through trial-balance projection.
- Persisted rows are replayed through the canonical validator before use; malformed stored data fails closed.
- Automated tests cover restart, replay, changed replay, source uniqueness, tenant/workspace isolation and reversals.

## Boundaries and limitations

- Only `paper-simulation` records are accepted.
- This does not connect to customer, broker, exchange, payment, custody or corporate ledgers.
- It does not establish a production chart of accounts, normal-balance policy, multi-currency accounting, tax treatment or settlement.
- It is not an event-streaming service and does not provide distributed replication, backup orchestration, disaster recovery, key management, operational monitoring or signed audit evidence.
- SQLite is a single-node persistence foundation, not a horizontally scalable ledger service.
- The adapter is not a substitute for product-owner, accounting, security, architecture or legal acceptance.

## Verification

Run:

```bash
python -m unittest tests.test_paper_ledger_runtime tests.test_sqlite_paper_ledger
```

## Next work

1. Add schema versioning and controlled migrations.
2. Add tamper-evident audit export and retention policy.
3. Add backup/restore and corruption-recovery tests.
4. Add concurrency tests using independent processes and documented SQLite deployment assumptions.
5. Define an approved accounting policy and authoritative account mapping before any broader integration.
6. Keep formal OQ-19 production status blocked until all module acceptance criteria are satisfied.


## SQLite busy-timeout validation

The SQLite adapter requires a numeric, non-boolean, finite, positive
busy-timeout value. Boolean, zero, negative, NaN and positive/negative
infinity values are rejected during construction, before SQLite connection
configuration. Automated regression tests cover these invalid boundaries.

