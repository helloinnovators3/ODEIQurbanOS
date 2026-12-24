# SQLite Identity Session Revocation Foundation

**Status:** Non-production OQ-02 technical foundation.

## Purpose

Persist revocation markers for authenticated identity sessions so a trusted request-authentication adapter can consult a restart-safe, tenant/workspace-scoped revocation store. This component is not an identity provider, token verifier, session issuer, policy decision point or complete session manager.

## Security and persistence properties

- File-backed SQLite only; in-memory databases are rejected.
- WAL, synchronous FULL, bounded busy timeout and deterministic connection closure.
- Stores only a SHA-256 digest of the session identifier, never the raw identifier.
- Revocation records are scoped by exact tenant and workspace.
- Transactional BEGIN IMMEDIATE prevents concurrent duplicate revocation writes.
- Exact replay is idempotent; changed evidence for the same scoped session is rejected.
- Revocation checks require a trusted timezone-aware instant and apply from revoked_at until expires_at.
- Expired markers can be pruned explicitly.

## API

- revoke(...) returns true for a newly recorded revocation and false for an exact replay.
- is_revoked(...) checks the session digest in the exact tenant/workspace scope.
- prune_expired(now=...) removes expired markers.

Storage failures propagate. A caller must fail closed rather than treating an unavailable revocation store as an active session.

## Integration requirements not supplied here

- Authenticate the session and verify its signature, issuer and audience before consulting revocation state.
- Invoke the revocation check on every protected request; any cache needs bounded expiry and reliable invalidation.
- Bind revocation events to the durable identity audit sink and authenticated actor/approver identities.
- Protect the SQLite file and backups with appropriate access and encryption-at-rest controls.
- Define multi-node consistency, recovery, retention and incident-response controls before production.
- Integrate revocation status into the trusted actor-context adapter used by the OQ-02 policy evaluator.

This foundation does not authenticate identities, invalidate external identity-provider tokens, provide distributed consensus, guarantee tamper-evident audit, or change OQ-02's formal Blocked status.
