# ODEIQurbanOS Identity Policy Runtime Foundation

**Status:** Deterministic authorization evaluator and unit tests; not a production identity or policy service.  
**Scope:** OQ-01 Quant Core, OQ-02 Identity & Access, OQ-03 Quant Administration and shared MAC/MAD controls.

## Implemented in this slice

The src/odeiqurbanos/identity/policy.py component evaluates an authorization request against a trusted actor context and an exact, short-lived policy decision. It fails closed on:

- inactive, expired, not-yet-valid or wrong-audience sessions;
- actor, tenant, workspace or environment mismatch;
- high/critical risk without high-assurance MFA;
- malformed parameter digests or request/decision binding mismatch;
- DENY, CHALLENGE and REVIEW_REQUIRED decisions;
- expired/future policy permits and replayed decision nonces.

The component performs no business action. It returns only after validating a permit. The included in-memory nonce store exists solely for tests and local development.

## Explicit production gaps

This slice does not authenticate users or verify JWT signatures, OIDC claims, passkeys, MFA proofs or workload identity. It does not implement durable nonce storage, role/permission administration, policy authoring, approval workflows, audit persistence, tenant provisioning, session revocation propagation, rate limiting, API middleware or frontend integration.

Before production, integrate an approved identity provider and cryptographic token verification, authoritative tenant membership, durable atomic replay protection, versioned policy service, tamper-evident audit, secret management, observability, threat modelling and independent security testing. Production access remains disabled until those controls and product/legal approvals are accepted.

## Verification

Run python -m unittest tests.test_identity_policy_runtime tests.test_identity_tenant_policy_contract.

The runtime tests cover tenant/workspace isolation, session/audience checks, high-risk MFA, exact request binding, policy outcomes, expiry and nonce replay. The test nonce store is deliberately not production-safe.


## Audited authorization boundary

The runtime now includes `identity/audit.py` and `identity/service.py`. The orchestration validates a supplied policy decision, creates a canonical SHA-256 digest of the request, appends a permit/deny audit event, and only then returns a successful authorization result. Audit-sink failures propagate and prevent a permit from being returned. Denial evidence is appended before the original denial is re-raised.

The included `InMemoryAuditSink` is test-only. Production still requires durable tamper-evident storage, atomic append semantics, independent access controls, retention/erasure policy, monitoring and integration with a trusted identity provider. The service does not execute the protected business action; callers must keep authorization and execution in one trusted server-side boundary to avoid time-of-check/time-of-use gaps.
