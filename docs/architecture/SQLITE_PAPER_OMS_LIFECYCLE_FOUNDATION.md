# OQ-15 SQLite Paper OMS Lifecycle Foundation

## Purpose and boundary

This foundation adds append-only, versioned persistence for synthetic paper-order lifecycle transitions. It shares the file-backed database created by the OQ-14 SQLite paper-order store and uses its accepted-order record as the lifecycle root. It is restricted to the `paper-simulation` financial domain.

## Behavior

- Persists versioned lifecycle events for accepted paper orders.
- Reuses the existing pure `transition_paper_order` state-transition validator.
- Uses SQLite WAL, `synchronous=FULL`, bounded busy timeout and `BEGIN IMMEDIATE`.
- Enforces tenant/workspace scope, unique per-order versions and scoped idempotency keys.
- Exact replay returns the original event; changed payload reuse is rejected.
- Optimistic expected-version checks reject stale concurrent transitions.
- Supports restart-safe state projection, event counts and bounded chronological event-history pages with exclusive version cursors (maximum 500 events per page).
- Records cumulative fill quantities and prevents invalid state transitions and overfills through the shared validator.

## Safety and limitations

- Synthetic paper-simulation only; no broker, exchange, matching engine, live execution, settlement, payments, custody or customer funds.
- The caller remains responsible for authenticating trusted fill evidence, independent risk decisions and authorization before recording a transition.
- This is a single-host SQLite technical foundation, not a distributed OMS or production execution service.
- OQ-14's base order table must be initialized in the same database first.

## Verification

Tests cover restart-safe partial/full fill transitions, exact idempotent replay, changed-payload rejection, stale versions, terminal-state rejection, tenant/workspace isolation, concurrent version claims, bounded chronological history pages, cursor validation and in-memory database rejection.


## SQLite busy-timeout validation hardening

The lifecycle store rejects booleans, non-numeric values, zero/negative
values, NaN and positive/negative infinity for its SQLite busy timeout.
This prevents invalid timeout configuration from reaching SQLite connection
creation or busy-timeout conversion. Regression coverage exercises each
invalid boundary.

