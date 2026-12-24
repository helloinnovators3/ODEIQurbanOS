# OQ-06 SQLite Market Intelligence Metadata Registry

## Scope

This foundation persists validated market-intelligence event metadata and provenance references. It is tenant/workspace scoped and stores metadata only; it does not fetch, retain, summarize, redistribute or license third-party article content.

## Behavior

- Reuses the strict OQ-06 event-envelope validator.
- File-backed SQLite with WAL, FULL synchronous commits, bounded busy timeout and explicit connection closure.
- Atomic `BEGIN IMMEDIATE` writes.
- Scoped uniqueness for message ID, event reference and source/source-record identity.
- Exact replay is idempotent; changed metadata under an existing identity is rejected.
- Restart-safe reads, bounded event listing and scoped counts.
- Retains content digest, source-rights reference, permitted-use metadata and transformation version as supplied provenance.

## Safety and limitations

- A stored source-rights reference is provenance, not a rights grant. This registry does not independently verify a provider contract or authorize display, research, AI inference, redistribution or training.
- Third-party content bodies are not stored.
- No feed connector, streaming broker, enrichment worker, alerting, deletion/retention scheduler or production data-rights enforcement is implemented here.
- Caller must supply trusted tenant/workspace scope from an authenticated authorization boundary.
- SQLite is a local technical foundation, not a distributed production event platform.

## Verification

Tests cover restart persistence, exact replay, changed-payload conflict, source identity collision, tenant/workspace isolation, trusted-scope mismatch, bounded listing, file-backed storage and timeout validation.
