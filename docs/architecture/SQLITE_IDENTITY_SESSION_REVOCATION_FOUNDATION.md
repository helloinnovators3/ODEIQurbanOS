# SQLite Identity Session Revocation Foundation

**Status:** Non-production OQ-02 technical foundation; authorization-boundary integration is implemented in the current review branch.

## Purpose

Persist revocation markers for authenticated identity sessions so a trusted request-authentication adapter can consult a restart-safe, tenant/workspace-scoped revocation store. This component is not an identity provider, token verifier, session issuer or complete session manager.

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

## Audited authorization integration

The authorization orchestration function accepts both a session revocation store and a session identifier. When supplied, it checks the session against the trusted actor's exact tenant/workspace and the request's trusted evaluation instant before evaluating the policy permit. A revoked session, incomplete integration or revocation-store exception fails closed. Denials are sent to the audit sink before the error is re-raised; the policy nonce is not consumed when revocation denies the request.

The revocation arguments must be supplied together. Protected authenticated request handlers must always supply both; omitting both preserves the policy-only foundation for isolated internal/test callers and is not an acceptable production protected-route configuration.

Regression coverage includes active sessions, revoked sessions, storage failure, incomplete integration, audit evidence and proof that a denied revoked request does not consume the policy nonce.

## Remaining production integration requirements

- Authenticate the session and verify signature, issuer, audience and session lifecycle through a trusted identity provider before consulting revocation state.
- Ensure every protected API route uses the revocation-enabled authorization boundary; route coverage and middleware integration are not yet complete.
- Bind revocation events to authenticated actor/approver identities and a durable, tamper-evident audit system.
- Protect the SQLite file and backups with access controls and encryption-at-rest.
- Define multi-node consistency, recovery, retention, cache invalidation and incident-response controls.
- Integrate the trusted actor-context adapter with ODEI ID and upstream token/session invalidation.

This foundation does not authenticate identities, invalidate external identity-provider tokens, provide distributed consensus, guarantee tamper-evident audit, or change OQ-02's formal Blocked status.
