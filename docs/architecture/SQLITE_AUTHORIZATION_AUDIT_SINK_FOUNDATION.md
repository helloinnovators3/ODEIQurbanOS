# OQ-02 SQLite Authorization Audit Sink Foundation

## Scope

This adapter implements the injected `AuditSink` contract with file-backed SQLite persistence. The existing authorization service can append a permit/deny event before returning a result; sink failures propagate and prevent a permit from being returned.

## Persistence controls

- File-backed SQLite only; in-memory database paths are rejected.
- WAL journal mode, FULL synchronous commits, foreign-key enforcement and bounded busy timeout.
- Transactional `BEGIN IMMEDIATE` append with unique event IDs.
- Canonical JSON serialization and scoped, bounded event listing.
- Deterministic connection closure; no update/delete API is exposed.

## Security boundary

This is durable local storage, not tamper-evident audit. A privileged database operator can still alter the file. Production requires external immutable/WORM retention or cryptographic chaining with independent key custody, strict read/write separation, encryption/key management, access monitoring, backup/recovery, retention/legal hold and independent security review. Trusted actor and tenant/workspace context must be authenticated upstream.

The adapter does not authenticate users, issue policy decisions, manage OIDC/MFA, provide a distributed audit bus or authorize business execution. It stores authorization evidence only.

## Verification

Tests cover restart-safe writes, scope isolation, duplicate event rejection, malformed event rejection, transaction rollback and bounded reads.
