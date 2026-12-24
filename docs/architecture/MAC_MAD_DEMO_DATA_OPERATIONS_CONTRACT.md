# ODEIQurbanOS MAC, MAD, Demo-Data and Environment Operations Contract

**Status:** Architecture-neutral operations and control contract draft.  
**Applies to:** Cross-cutting Version 2.0 capabilities supporting OQ-01 through OQ-24.  
**Approval:** Product owner, identity/security, operations, finance, risk and compliance approval remains outstanding.

This document decomposes mandatory platform-wide requirements into testable service boundaries. It does not choose an application framework, database, secret manager, KMS, cloud host, Vercel project, deployment topology or identity provider. It does not implement a backend or authorize production changes.

## 1. Operating model and trust boundaries

- **MAC — Master Admin Console:** privileged control plane for approved configuration, environment metadata, demo-data lifecycle and administrative workflows. MAC issues commands only through authenticated, server-authorized APIs.
- **MAD — Master Admin Dashboard:** read-optimised evidence projection for module status, health, dependencies, tests, incidents, environment synchronization and release readiness. MAD is not a privileged mutation surface.
- **Identity and policy service:** authoritative actor, tenant, role, scope, session, MFA and policy decision boundary. Browser state and hidden controls are not authorization.
- **Secret manager/KMS:** authoritative store for secret values and cryptographic key material. MAC, Git, logs and MAD retain references/metadata only.
- **Environment synchronization worker:** narrowly scoped service that applies approved variable metadata and secret references to explicitly mapped non-production targets; it never exposes values to UI or logs.
- **Demo-data controller:** isolated synthetic-data lifecycle service; cannot address production datasets, real accounts, payment systems, broker gateways or live execution.
- **Test orchestrator:** isolated seed → test → verify → report → cleanup workflow with immutable evidence and cleanup proof.

A shared audit envelope records actor/service, tenant, environment, operation, target reference, request/correlation ID, policy/approval reference, timestamp, outcome and reason. Secrets and unnecessary personal/financial data are redacted.

## 2. Privileged access and approval model

Every MAC mutation requires:
1. Authenticated actor and active session.
2. Server-side role and attribute checks for the exact tenant, environment, resource and operation.
3. Least-privilege scope and explicit separation of duties.
4. Approval bound to the exact operation, parameters, target, expiry and requester where dual control applies.
5. Idempotency key and replay protection.
6. Precondition validation and dry-run/diff where practical.
7. Append-only audit evidence before/after execution.
8. Result verification and rollback/compensation path.

High-risk operations (production secret changes, production environment sync, demo-data deletion outside isolated test scope, privilege changes and live-execution settings) require a separately approved workflow and independent reviewer. No AI agent, strategy, browser preference or prototype control may grant privilege or bypass approval.

## 3. Seven MAC demo-data lifecycle operations

The seven operations are distinct commands and must not be collapsed into a generic toggle.

| Operation | Meaning | Required guard | Evidence |
|---|---|---|---|
| **Turn ON** | Enable the approved synthetic-data mode for a named isolated tenant/environment | Explicit scope, authorization, no production target, fixture version and expiry/owner policy | Previous/new mode, fixture catalogue, actor, scope and audit ID |
| **Turn OFF** | Stop synthetic-data injection/use for the named scope | Verify no active seed/test job is left writing; drain or cancel safely | Stop result, outstanding job disposition and final state |
| **Hide** | Hide demo records from the intended presentation/query surface without deleting them | Scoped presentation permission; must not change source records | Filter/scope and before/after visibility evidence |
| **Show** | Restore visibility for previously hidden demo records | Verify records still belong to same demo scope and remain valid | Restored record count and scope |
| **Seed** | Create or refresh a named deterministic synthetic fixture set | Dedicated demo namespace, fixture version, seed, idempotency, quota and no external side effects | Dataset IDs, content digest, seed/generator version and created counts |
| **Reset** | Restore a named demo namespace to its approved baseline | Explicit destructive-action permission, active-job check, snapshot/backup and exact target scope | Before/after digest, removed/recreated counts and recovery reference |
| **Remove** | Permanently remove demo records and related artifacts from the specified isolated namespace | Strong authorization, explicit confirmation/approval, retention/legal-hold check and proof target is not production | Deletion manifest, counts, retention result and verifiable cleanup proof |

Additional rules:
- Demo datasets are deterministic, synthetic, versioned and clearly labelled.
- Demo tenant/environment identifiers are not interchangeable with production identifiers.
- Demo data cannot trigger real orders, payments, billing, custody, settlement, email/SMS/webhooks or external notifications.
- Seed/reset/remove are idempotent and safe under retry; conflicting idempotency reuse is rejected.
- Remove does not erase immutable audit evidence; audit retention follows approved policy.
- Demo mode must be fail-closed if isolation, identity, target environment or fixture provenance cannot be verified.
- Browser-only prototype controls remain disabled until a real authorized backend is available.

## 4. Environment-variable inventory contract

Each environment variable is represented by metadata only:

| Field | Requirement |
|---|---|
| Variable ID/name | Stable identifier; exact target name |
| Description | Purpose and consuming component |
| Owner | Accountable service/team owner |
| Classification | Public, internal, confidential or restricted per approved taxonomy |
| Sensitivity | Whether the value is secret or non-secret |
| Required | Required/optional by service and environment |
| Scope | Development, Preview, Staging, Production or explicitly named environment |
| Target mapping | Approved project/environment/target reference |
| Source reference | Secret-manager/KMS reference or approved non-secret source |
| Validation | Format, allowed values, rotation and compatibility rules |
| Lifecycle | Created, active, deprecated, rotated, revoked or retired |
| Last verified | Timestamp and verification evidence reference |

Never store secret values in Git, MAC records, MAD, issue comments, telemetry, test output or generated reports. Secret references are not themselves credentials but may still be sensitive metadata and require access control.

## 5. Secret manager and KMS boundaries

- Secret values and private key material live only in an approved secret manager/KMS.
- Workloads obtain short-lived scoped access through approved workload identity; avoid static credentials where possible.
- Rotation, revocation, versioning, expiry, access review and break-glass procedures are explicit.
- Logs and errors never echo values; CI output is redacted and tested.
- MAC displays reference, owner, classification, target and rotation status—not secret contents.
- MAD displays synchronization/rotation health—not secret contents.
- Production secret read/write requires separate approvals, audit and least privilege.
- Key-management selection, residency and recovery remain architecture/security decisions.

## 6. Vercel/environment synchronization contract

Vercel is a source-proposed target in the recovered blueprint, not a confirmed connected provider or approved deployment choice. The contract applies only if the product owner and architecture/security owners approve the exact Vercel account, project, environments and scopes.

Initial allowed scope after approval: Development and Preview. Production is excluded by default.

A sync plan includes:
- Approved project ID and environment mapping; never infer targets from branch names alone.
- Variable inventory version and desired-state digest.
- Secret reference/version metadata, not plaintext in the control plane.
- Least-privilege integration identity and scoped token lifecycle.
- Preflight diff, policy check, approval reference and idempotency key.
- Bounded retries, rate-limit handling and explicit partial-failure state.
- Redacted execution logs, post-sync verification and drift detection.
- Rollback/restore plan and recorded prior version.
- Preview isolation and prevention of accidental production propagation.

Sync outcomes: `PLANNED`, `AWAITING_APPROVAL`, `APPLYING`, `VERIFIED`, `DRIFTED`, `FAILED`, `ROLLBACK_REQUIRED`, `ROLLED_BACK`. A successful API response alone is not proof of correct deployment; verify the target mapping and deployment/runtime behavior. No production sync occurs without explicit independent approval.

## 7. MAD evidence and module accounting

MAD reads verified evidence from authoritative sources. It must not accept manually entered completion percentages as truth.

Each module evidence record includes:
- Module ID and approved scope/version.
- Named accountable owner and approved dependencies.
- Status with timestamp and reason.
- Source revision and release identifier.
- Required acceptance suite and result reference.
- Security, operational and product/control acceptance references.
- Known blockers, incidents and evidence expiry.

Allowed statuses: Not Started, In Progress, Blocked, Built, Deferred. Built requires merged functionality, approved scope, all required acceptance tests, security/operational evidence and required sign-offs. A UI screen, contract, prototype, mock, scaffold or documentation entry is not Built.

MAD derives:
- Total modules from the approved module registry.
- Built and remaining counts from per-module evidence.
- Completion percentage from Built/Total, never manual input.
- Blocked count and blocker references.
- Health and release readiness from current test/incident evidence.

Stale, missing, contradictory or expired evidence must display as unknown/stale or blocked, not green.

## 8. Autonomous test orchestration

The safe orchestration sequence is:

1. **PLAN:** resolve approved test plan, actor/service scope, isolated environment and fixture version.
2. **AUTHORIZE:** verify non-production target, permitted operations, quotas and no external-side-effect capability.
3. **SEED:** create deterministic fixtures under a unique run namespace.
4. **TEST:** execute declared unit/integration/browser/security/simulation suites with time and resource limits.
5. **VERIFY:** compare expected outcomes, isolation boundaries, risk denials and ledger/reconciliation invariants.
6. **REPORT:** publish redacted logs, source revision, test versions, results and evidence links to MAD.
7. **CLEANUP:** remove only run-scoped synthetic data and temporary resources.
8. **PROVE CLEANUP:** verify no run-owned artifacts remain and record counts/digests; failure to prove cleanup leaves the run in a blocked/incident state.

No job may reach production data, live broker/exchange endpoints, payments, custody, settlement or customer notifications. Cleanup must be idempotent and must never delete records outside its exact run namespace.

## 9. Required negative tests

1. Unauthenticated, expired and unauthorized MAC actions are denied server-side.
2. Cross-tenant and cross-environment target substitutions are denied.
3. UI-hidden controls do not replace backend authorization.
4. Requester cannot self-approve a dual-control operation.
5. Approval replay, expiry, parameter mutation and duplicate-key conflicts are rejected.
6. Secret values never appear in UI, logs, audit payloads, CI output or MAD.
7. Demo ON/Seed/Reset/Remove cannot target production or a real account.
8. Hide/Show never silently deletes or mutates underlying records.
9. Reset/Remove cannot cross a demo namespace boundary; legal holds are respected.
10. Sync cannot target an unapproved Vercel project/environment or propagate Preview values to Production.
11. Drift detection distinguishes intended changes from unauthorized mutations.
12. Test orchestrator fails closed when external network routes or production credentials are present.
13. Cleanup failure is visible and blocks successful run status.
14. MAD rejects unsupported status claims and derives counts from verified evidence.
15. Stale/missing evidence cannot produce Built or release-ready status.

## 10. Approval gates and current status

Before implementation: approve MAC/MAD roles and separation of duties; identity and authorization contracts; demo-data scope and retention; secret manager/KMS and workload identity; exact hosting/project/environment mappings; audit retention; test orchestration permissions; recovery and incident ownership.

This is a requirements/contract artifact, not a functioning MAC, MAD, secret manager, Vercel synchronizer, demo-data manager or autonomous test orchestrator. It does not change module counts or statuses. Required approvals remain open.
