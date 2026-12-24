# ODEIQurbanOS MAC Demo-Data Lifecycle Contract

**Status:** Architecture-neutral synthetic-data control contract; product/security/operations approval and production implementation remain outstanding.  
**Applies to:** MAC, MAD, OQ-01, OQ-02, OQ-03 and autonomous test orchestration.

## Purpose

Define the seven user-requested MAC lifecycle actions as auditable, tenant-scoped commands: Turn ON, Turn OFF, Hide, Show, Seed, Reset and Remove. This package is a contract and test fixture set only. It does not implement a MAC UI, database, seed engine, deletion worker, scheduler or production authorization service.

## Safety invariants

1. Demo data is synthetic and isolated; commands are accepted only in development or test environments.
2. Production, paper-trading and live-execution environments are rejected by this contract.
3. Tenant and workspace are established by trusted server context; caller-supplied scope never grants authority.
4. Every command binds an exact action, namespace, expected state version, policy decision and idempotency key.
5. SEED requires an explicitly identified synthetic dataset.
6. RESET and REMOVE require a separate approval reference; requester self-approval is prohibited by the identity/policy contract.
7. No command may create external side effects, access broker/payment/custody systems or mutate real customer records.
8. A production implementation must reauthorize immediately before mutation, enforce optimistic concurrency, persist append-only audit evidence and prove cleanup.
9. Hide/Show are presentation controls only; hiding data does not delete it or revoke access. Authorization remains server-side.
10. Removal must respect approved retention/legal holds and support verified deletion evidence; the contract does not authorize deletion of source or customer data.

## Actions

| Action | Meaning | Additional gate |
|---|---|---|
| TURN_ON | Enable the isolated demo namespace | Current policy permit |
| TURN_OFF | Disable demo-data use in the namespace | Current policy permit |
| HIDE | Hide demo data from the relevant UI surface | Does not change authorization |
| SHOW | Restore visibility of eligible demo data | Current policy permit |
| SEED | Load a named synthetic fixture set | Dataset reference required |
| RESET | Restore namespace to its approved fixture baseline | Independent approval |
| REMOVE | Remove the isolated demo namespace and its synthetic records | Independent approval and retention checks |

## Contract package

- Schema: [demo-data-lifecycle-v1.message.schema.json](../../contracts/schemas/demo-data-lifecycle-v1.message.schema.json)
- Synthetic examples: [demo-data-lifecycle-v1.valid-messages.json](../../contracts/fixtures/demo-data-lifecycle-v1.valid-messages.json)
- Standard-library conformance tests: [test_demo_data_lifecycle_contract.py](../../tests/test_demo_data_lifecycle_contract.py)
- Related identity/approval contract: [Identity, Tenant and Policy Decision Contract](IDENTITY_TENANT_POLICY_CONTRACT.md)

The conformance tests exercise the non-production boundary, trusted tenant/workspace binding, synthetic-only/no-side-effect requirements, required dataset/approval references, policy decision, state version, reason and idempotency. They are not a full JSON Schema validator or production service.

## Production acceptance still required

MAC must implement server-side RBAC/ABAC, MFA/step-up, independent approval, concurrency-safe state transitions, idempotent command handling, immutable audit events, tenant isolation, retention/legal-hold checks, deletion verification, recovery and MAD evidence projections. Product, security, privacy, risk and operations owners must approve scope and retention behavior before activation.
