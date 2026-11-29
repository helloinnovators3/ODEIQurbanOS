# MAC-Managed Demo Data Requirements

**Status:** Requirements recorded; design and implementation pending  
**Owner/authority:** MAC (definition and authority model not yet supplied)

## Required controls

An authorized MAC-managed interface must eventually support:

1. **Enable / disable:** Turn demo-data availability on or off without deleting the demo dataset.
2. **Hide / show:** Control demo-data visibility in supported product views without changing the underlying records.
3. **Remove:** Delete demo data through an explicit, auditable operation with defined scope and recovery semantics.

These controls are distinct. Hiding data must not be treated as deletion; disabling demo mode must not silently remove records.

## Safety and isolation requirements

- Demo records must be explicitly labelled and machine-identifiable.
- Demo data must be isolated from production data by enforceable server-side boundaries.
- Demo activity must not trigger real-world actions, external notifications, billing, financial transactions, or production integrations unless a separately approved test adapter safely intercepts them.
- Reads, writes, exports, analytics, search, and background jobs must respect the demo/production boundary.
- Every privileged control must be authorized server-side; hiding a UI control is not authorization.
- Destructive removal must validate scope, require appropriate authorization, and create an audit event.
- Audit records must identify the actor, action, target scope, timestamp, and outcome without exposing secrets.
- Demo data must never be populated from real personal or production data without a documented lawful basis and approved anonymization process.
- Tenant boundaries must remain intact. One tenant or workspace must not affect another tenant's demo data.
- Tests must prove that demo operations cannot mutate production records.

## Open decisions

The product owner must define:
- What **MAC** stands for and which roles/identities it governs.
- Whether demo data is global, tenant-scoped, workspace-scoped, or environment-scoped.
- Who may enable, disable, hide, show, and remove demo data.
- Whether removal is soft-delete or hard-delete, retention obligations, and recovery window.
- Whether demo datasets are generated, seeded, or curated.
- Which integrations are simulated and how external side effects are blocked.
- Required audit retention and operational approval process.

## Acceptance criteria

This capability cannot be marked **Built** until:
- Each control is implemented and permission-checked on the server.
- UI state and server state remain consistent.
- Demo and production data are isolated across every relevant read/write path.
- Automated tests cover authorized and unauthorized actions, tenant isolation, visibility, disablement, removal, and prevention of production side effects.
- Documentation explains operational use, audit behavior, and recovery/deletion semantics.
