# OQ-01 tenant/workspace registry runtime foundation

**Status:** non-production, in-memory lifecycle registry foundation.

## Implemented

- Tenant and workspace bootstrap records for deterministic tests.
- Explicit contract-aligned lifecycle transition validation.
- Trusted tenant/workspace scope enforcement.
- Optimistic state-version and before-status checks.
- Canonical-payload SHA-256 idempotency; exact replay is safe and changed-payload key reuse is rejected.
- Independent approval callback for suspension, closure and archival.
- Workspace lifecycle requires an active parent tenant.
- Tenant closure is blocked until every workspace is archived.
- Audit callback must succeed before the in-memory state mutation.
- Process-local locking serializes state changes.

## Security and operational boundaries

This is not a production tenant service. The registry and idempotency index are in-memory, process-local and lost on restart. The lock does not coordinate multiple processes or hosts. Bootstrap methods are test fixtures, not public provisioning endpoints. Callback references are not cryptographically verified. There is no identity provider, KYB, tenant provisioning, authorization middleware, durable audit, retention, quotas, billing integration, recovery or infrastructure orchestration.

Production requires an approved persistence and transaction design, unique database constraints, durable event/outbox handling, verified policy/approval services, authenticated API middleware, tenant provisioning and isolation tests, migration/recovery procedures, operational monitoring and security review.

## Files

- Contract: [tenant/workspace lifecycle schema](../../contracts/schemas/tenant-workspace-lifecycle-v1.message.schema.json)
- Conformance tests: [contract tests](../../tests/test_tenant_workspace_lifecycle_contract.py)
- Runtime: [lifecycle.py](../../src/odeiqurbanos/tenancy/lifecycle.py)
- Runtime tests: [test_tenant_workspace_registry.py](../../tests/test_tenant_workspace_registry.py)
