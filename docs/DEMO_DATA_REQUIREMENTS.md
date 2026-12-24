# MAC-Managed Demo Data Requirements

**Status:** Requirements recorded; design and implementation pending  
**Owner/authority:** Master Admin Console (MAC); role and authority model requires product-owner approval.

## Required controls

MAC must expose seven distinct, auditable lifecycle operations:

1. **Turn ON:** Enable demo-data availability for the approved scope without creating or changing records implicitly.
2. **Turn OFF:** Disable demo-data availability while preserving the dataset. This must not silently delete or reset records.
3. **Hide:** Suppress demo records from supported product views without changing underlying records.
4. **Show:** Restore visibility of previously hidden demo records without reseeding or duplicating them.
5. **Seed:** Create a deterministic, versioned synthetic dataset for an explicitly selected environment, tenant or workspace. Seeding must be idempotent or safely detect an existing seed.
6. **Reset:** Restore the selected demo dataset to a known versioned baseline. Reset must preview scope and impact, require the appropriate authorization, and be auditable.
7. **Remove:** Remove the selected demo dataset through an explicit, auditable operation with defined soft-delete/hard-delete, retention and recovery semantics.

These operations are not interchangeable. Hide is not delete; Turn OFF is not delete; Seed is not Reset; Reset is not Remove. No operation may target production data.

## Safety, isolation and authorization

- Demo records must carry explicit machine-readable demo markers and dataset/version identifiers.
- Demo data must be synthetic by default and isolated from real users, production records, customer funds, broker-held assets and live execution through enforceable server-side boundaries.
- Every read, write, export, analytics query, search index, event consumer, scheduled job and background worker must preserve demo/production separation.
- Demo operations must not trigger real orders, payment movement, billing, external notifications or production integrations. Test adapters must intercept side effects.
- Every operation must be authorized server-side against the actor, action, environment, tenant/workspace scope and target dataset. UI visibility is not authorization.
- Seed and Reset must be deterministic, versioned and safe to retry. Duplicate requests must not create duplicate fixtures.
- Reset and Remove must validate the exact target scope, show/record impact, require elevated authorization and emit audit events.
- Audit events must record actor, action, target scope, dataset/version, timestamp, outcome and correlation identifier without recording secrets.
- Cross-tenant and cross-workspace access or mutation must be denied and tested.
- Never derive demo records from real personal or production data unless a lawful basis and approved anonymization process are documented.
- Destructive operations must define retention, backup and recovery behavior before implementation.

## Open decisions requiring product-owner approval

- Confirm MAC's full product definition, authority, administrator roles and separation of duties.
- Decide whether demo datasets are global, environment-, tenant- or workspace-scoped, including any permitted hierarchy.
- Define who may Turn ON/OFF, Hide/Show, Seed, Reset and Remove; identify required dual approval for destructive actions.
- Approve dataset catalogue, deterministic generation method, versioning, fixture ownership and refresh cadence.
- Decide soft-delete versus hard-delete, retention, backup, recovery window and evidence retention.
- Define environment-specific external integration simulators and the complete side-effect denylist.
- Approve audit retention, alerting and incident response.

## Acceptance criteria

This capability cannot be marked **Built** until all seven controls are implemented and server-side permission checked; state transitions are consistent; deterministic seed/reset are idempotent; tenant/workspace/environment isolation is proven across every relevant data path; production mutation and external side effects are prevented by tests; destructive actions have approved recovery semantics; and operator documentation plus audit evidence are available.

Required automated tests include authorized and unauthorized actions for each control, idempotent Seed, repeatable Reset, Hide/Show state preservation, Turn OFF data preservation, Remove scope and recovery, cross-tenant denial, production immutability, background-job isolation and blocked external side effects.


## Operational contract cross-reference

See [MAC, MAD, Demo-Data and Environment Operations Contract](architecture/MAC_MAD_DEMO_DATA_OPERATIONS_CONTRACT.md) for the seven distinct lifecycle commands, isolation requirements, authorization/approval rules, audit evidence, idempotency, negative tests and cleanup proof. The contract is a draft and does not claim that a backend demo-data manager exists.
