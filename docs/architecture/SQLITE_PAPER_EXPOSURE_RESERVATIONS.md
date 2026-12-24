# OQ-18 SQLite Paper Exposure Reservation Foundation

## Purpose

The process-local paper reservation book now has a file-backed SQLite adapter.
It serializes competing writers with SQLite transactions, persists reservations
and scoped idempotency, and reconstructs aggregate reserved exposure after
reopening the registry.

## Implemented guarantees

- File-backed SQLite only; `:memory:` is rejected.
- WAL journal mode, full synchronous commits and bounded busy timeout.
- `BEGIN IMMEDIATE` serializes reservation decisions across independent SQLite
  connections using the same database.
- Trusted tenant/workspace/account scope is part of every primary and unique key.
- Gross and per-instrument limits include unexpired reservations plus the
  caller-supplied current exposure snapshot.
- Exact command replay preserves the original decision evidence while returning
  the current lifecycle status (including later EXPIRED or RELEASED transitions);
  changed payloads under the same scoped idempotency key are rejected.
- Reservation state, expiry and release references persist across instances.
- Release and reads are scope-bound; exact repeated release with the original
  release reference is idempotent, while a changed release reference is rejected.
- Busy-timeout validation rejects booleans, zero/negative values, NaN and infinity.
- Synthetic paper-simulation provenance is mandatory.

## Required upstream trust

The trusted scope, current exposure snapshot, policy limits and timestamps must
come from authenticated, authoritative services. This adapter does not prove
those inputs are fresh or truthful. Callers must refresh exposure snapshots and
apply an explicit snapshot/version contract before relying on them.

## Deliberate limitations

This is not a production risk engine or live-trading authorization service.
It does not authenticate actors, source positions or marks, persist policy
versions, provide tamper-evident audit, perform FX/netting/margin/VaR/stress/
liquidity analysis, or integrate an OMS. SQLite is suitable only where the
deployment filesystem provides the required local locking and durability;
this is not a distributed high-availability store. No order is routed and no
real financial asset is affected.

## Verification

```sh
python -m unittest discover -s tests -p "test_sqlite_paper_exposure_reservations.py" -v
```

OQ-18 remains formally Blocked until its complete module acceptance criteria,
independent control ownership, authoritative portfolio integration, security,
operations and end-to-end evidence are satisfied.
