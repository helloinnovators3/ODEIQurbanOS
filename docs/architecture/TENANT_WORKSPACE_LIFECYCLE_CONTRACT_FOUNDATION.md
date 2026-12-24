# OQ-01 tenant and workspace lifecycle contract foundation

**Status:** versioned lifecycle event contract with synthetic fixtures and standard-library conformance tests.

## Scope

Defines tenant and workspace activation, suspension, reactivation, closure and archival events. Each event carries target scope, before/after states, expected/resulting state versions, idempotency key, policy decision, reason and evidence references.

## Controls

- Tenant events cannot claim workspace scope.
- Workspace target must match the envelope workspace reference.
- Only explicit state transitions are accepted.
- State version advances exactly once.
- Sensitive suspension, closure and archival transitions require independent approval.
- Policy decision, reason and evidence are mandatory.
- Event timestamps must be timezone-aware.

## Limitations

This is not a tenant provisioning service, identity provider, access-control engine or production registry. It does not create cloud resources, establish legal-entity status, validate KYC/KYB, or grant users permissions. Production requires durable transactional storage, idempotency constraints, independent approval verification, audit persistence, lifecycle orchestration, authorization middleware, quotas and recovery controls.

## Files

- Schema: [tenant-workspace-lifecycle-v1.message.schema.json](../../contracts/schemas/tenant-workspace-lifecycle-v1.message.schema.json)
- Fixtures: [tenant-workspace-lifecycle-v1.valid-messages.json](../../contracts/fixtures/tenant-workspace-lifecycle-v1.valid-messages.json)
- Tests: [test_tenant_workspace_lifecycle_contract.py](../../tests/test_tenant_workspace_lifecycle_contract.py)
