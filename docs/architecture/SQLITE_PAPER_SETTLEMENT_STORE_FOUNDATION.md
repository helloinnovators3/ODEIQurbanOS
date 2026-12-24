# OQ-20 SQLite Paper Settlement Store Foundation

## Scope

This adapter persists the OQ-20 paper-simulation settlement instruction lifecycle in a file-backed SQLite database. It is a technical foundation only and does not perform real settlement.

## Persistence and controls

- File-backed SQLite only; in-memory databases are rejected.
- WAL journal mode, FULL synchronous commits, foreign-key enforcement and bounded busy timeout.
- Tenant/workspace/account-scoped instruction identity and idempotency.
- Canonical DRAFT validation before persistence.
- Transactional `BEGIN IMMEDIATE` transitions and append-only event records.
- Exact create and transition replay returns the original result; changed-payload reuse is rejected.
- Optimistic version checks, unique event references and scope-bound reads.
- Deterministic connection closure and bounded event listing.

## Trust and safety boundary

The trusted tenant/workspace/account scope must be supplied by an authenticated upstream boundary. Evidence references and approver identifiers are recorded, not independently authenticated by this adapter. This component does not connect to payment rails, brokers, clearing, custody or external settlement networks. It does not move money/assets, provide FX/netting, calculate settlement dates from market calendars or reconcile real cash.

## Production gaps

Production deployment requires independently authenticated approvals and evidence, durable audit and key management, backups/recovery, operational monitoring, counterparty reconciliation, calendar/cutoff controls, ledger integration, resilience testing and jurisdiction-specific legal/compliance acceptance.

## Tests

The regression suite covers restart-safe lifecycle persistence, event projection, exact replay, changed-payload rejection, tenant/workspace/account isolation, stale versions, independent approval, required evidence, file-backed enforcement and bounded event listing.
