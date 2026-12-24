# OQ-02 SQLite authorization nonce store foundation

## Purpose

The authorization policy evaluator consumes a decision nonce through the
`NonceStore` protocol. The existing in-memory implementation is suitable only
for tests and single-process development. This adapter adds atomic, file-backed
SQLite consumption so concurrent processes sharing one database file cannot
both consume the same nonce.

## Guarantees

- Rejects in-memory SQLite databases and invalid/non-finite timeout values.
- Uses WAL, FULL synchronous commits and a bounded busy timeout.
- Uses `BEGIN IMMEDIATE` and a primary-key uniqueness constraint for atomic
  cross-connection consumption.
- Stores SHA-256 nonce digests rather than plaintext nonce values.
- Persists consumed markers across process restarts.
- Provides explicit expiry cleanup using a caller-supplied timezone-aware time.
- Closes database connections deterministically and rolls back failed writes.

## Integration

Pass an instance of `SQLiteNonceStore` as the existing `nonce_store` argument
to `evaluate_authorization` or `authorize_with_audit`. Storage errors propagate;
the authorization boundary must continue to fail closed.

## Security and operational limitations

This component does not authenticate actors, verify signatures on policy
decisions, validate the source of trusted tenant/workspace context, revoke
sessions, provide distributed consensus across separate database files, or
protect the database from privileged operators. Expiry cleanup is an explicit
maintenance operation; callers must provide trusted current time. Production
still requires upstream identity integration, durable revocation, protected
audit retention, key management, monitoring, backup/recovery and operational
capacity controls.

This is a technical foundation only. It does not make OQ-02 production-complete.
