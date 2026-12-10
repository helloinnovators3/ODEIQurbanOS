# ODEIQurbanOS — Version 2.0 mandatory platform-wide enhancements

**Source:** ODEI_Quant_Complete_Platform_Blueprint_v2.0.docx  

> **Project identity correction (2026-12-10):** This repository and the platform documented here are named **ODEIQurbanOS**. The source artifact's historical title is retained only to identify the supplied source file; ODEIQurbanOS is the canonical project and product name.

**Owner:** Open Innovations Platforms and Technologies (OIPTECH)  
**Date in source:** 3 December 2026  
**Status in source:** Proposed target-state specification; not evidence that implementation is complete.

## 1. Precedence and baseline

Version 2.0 extends the complete Version 1.0 blueprint. It retains the original blueprint in full and does not remove or weaken original functional, technical, security, financial-boundary, regulatory or acceptance requirements. Where Version 1.0 is silent on MAC, MAD, environment-variable synchronization or demo-data governance, this supplement is authoritative.

The core product baseline remains 24 modules, OQ-01 through OQ-24. MAC and MAD are additional cross-cutting platform capabilities, not replacements for those modules. Initial delivery remains research, backtesting and paper trading first; live execution is separately gated.

## 2. Master Admin Console (MAC) and Master Admin Dashboard (MAD)

ODEIQurbanOS must include two integrated first-class administration capabilities spanning all six functional divisions and all 24 modules.

| Capability | Responsibility |
|---|---|
| Master Admin Console (MAC) | Control plane for platform configuration, secret references, environment settings, deployment integrations, module registry, demo-data lifecycle and privileged administration |
| Master Admin Dashboard (MAD) | Operational visibility for module delivery, runtime health, environment synchronization, demo-data state, incidents, test evidence and overall platform readiness |

MAC is the authoritative policy-controlled configuration interface. Secrets must remain in an approved secret manager/KMS; MAC stores references and metadata, not plaintext secret values. MAD is a read-optimised view derived from authoritative module registry, CI/CD, deployment, observability, test and audit events.

### MAC functional domains

- Platform configuration: global settings, tenant policies, feature flags, environment profiles, approved integration settings and configuration versioning.
- Environment-variable registry: canonical variable definitions, owners, scopes, classifications, required/optional status and target mappings.
- Secure secret integration: secret manager/KMS references; no plaintext secret values in application configuration records or logs.
- Deployment/environment controls: reviewed environment mappings, approval gates, synchronization state, rollback and recovery controls.
- Module registry administration: identifiers, ownership, dependencies, release state and evidence references.
- Demo-data lifecycle: enable/disable, hide/show, seed, reset and remove under scoped authorization and audit.
- Privileged administration: least privilege, strong authentication, approval workflow, session controls and immutable audit trail.

### MAD operational views

MAD must show overall module count, verified-built count, remaining count, completion percentage and full status of every OQ-01 through OQ-24 module. It must also surface module ownership, dependencies, health, test evidence, environment sync, demo-data state, incidents and platform readiness. Calculations must derive from authoritative registry/evidence rather than manually maintained dashboard totals.

## 3. Environment-variable governance and Vercel synchronization

All ODEIQurbanOS environment variables must be centrally inventoried and managed through MAC. Each variable needs a canonical name, description, owner, classification/sensitivity, required/optional status, environment scope, target mapping, validation rule and rotation/retirement policy.

MAC is the configuration control plane. Secrets remain in an approved secret manager/KMS and are represented by references; plaintext values must not leak into logs, reports, source control or dashboard views.

The source requires secure autonomous synchronization to mapped Vercel environments, initially Development and Preview (non-production). The sync worker must support retries, redacted logs, drift detection, deployment verification, failure recovery and auditable status. Production synchronization requires explicit approvals, least privilege, reviewed mappings, recovery/rollback and independent security review. Do not assume a Vercel project or environment mapping exists until verified and approved.

## 4. MAC-governed demo data

MAC controls demo data with these operations:

- **Turn ON / Turn OFF** demo data.
- **Hide / Show** demo data in supported product views.
- **Seed** deterministic synthetic datasets.
- **Reset** demo datasets to a known baseline.
- **Remove** demo datasets safely.

The lifecycle requires scoped permissions, auditability, dataset catalogue, deterministic fixtures and explicit scope. Demo data supports autonomous testing but must be isolated from real users, production financial records, customer funds and live execution. Operations must not mutate production data. Define tenancy/environment boundaries, retention, deletion/recovery semantics and test-side-effect controls before implementation is accepted.

## 5. Autonomous test orchestration and MAD evidence

The autonomous testing workflow is a repeatable **seed → test → verify → report → cleanup** pipeline. It must use synthetic fixtures, isolate all test effects, verify expected results, publish evidence to MAD and prove cleanup. Module health, test evidence, dependencies and release state must be published for all OQ modules.

A green UI or placeholder is not acceptance. Evidence must demonstrate functioning integration and the defined acceptance criteria. Financial simulation tests must not become live execution.

## 6. Version 2.0 immediate execution register

| No. | Work item | Completion evidence |
|---:|---|---|
| 1 | Approve Version 2.0 requirements while retaining the complete original blueprint | Approved change record and traceability |
| 2 | Define MAC/MAD architecture, roles and security boundaries | ADR and threat model |
| 3 | Create OQ-01–OQ-24 module registry | 24 unique module records and baseline report |
| 4 | Implement MAD overview and module drill-down | Verified calculations and status/evidence views |
| 5 | Implement MAC identity, privileged access and audit foundations | ODEI ID/MFA/RBAC/ABAC and audit test results |
| 6 | Inventory every environment variable | Approved environment-variable catalogue |
| 7 | Integrate secret manager/KMS and Vercel mappings | Secret references and reviewed target map; no plaintext leakage |
| 8 | Build autonomous Vercel sync worker for non-production | Development/Preview sync, recovery and drift evidence |
| 9 | Build demo-data manager and synthetic dataset catalogue | MAC enable/disable, hide/show, seed/reset/remove demonstration |
| 10 | Build autonomous test orchestrator and MAD evidence integration | Repeatable end-to-end pipeline and cleanup proof |
| 11 | Integrate all modules with status, health and evidence publishing | Module-by-module evidence and readiness reporting |
| 12 | Complete security, resilience, regulatory and MVP acceptance reviews | Signed acceptance records; live trading not enabled by default |

## 7. Version 2.0 non-negotiable requirements

1. The product name is **ODEIQurbanOS** throughout product documentation, dashboards and deployment configuration.
2. The ecosystem includes both Master Admin Console (MAC) and Master Admin Dashboard (MAD).
3. All ODEIQurbanOS environment variables are centrally inventoried and managed through MAC, with secure autonomous synchronization to mapped Vercel environments.
4. MAC is the configuration control plane; MAD is the operational visibility and module-status dashboard.
5. MAD displays total modules, verified-built modules, remaining modules, completion percentage and full status for OQ-01 through OQ-24.
6. MAC controls demo data: Turn ON, Turn OFF, Hide, Show, Seed, Reset and Remove, with scoped permissions and auditability.
7. Demo data is isolated from real users, production financial records, customer funds and live execution.
8. No module is built merely because a screen, placeholder, route or scaffold exists. Verified completion requires working functionality and acceptance evidence.
9. All Version 1.0 requirements remain in force, including independent risk controls, compliance gates, financial separation, auditability, security, jurisdiction-aware release and simulation-first delivery.

## 8. Acceptance statement and limitations

Version 2.0 target-state acceptance requires verified MAC and MAD capabilities, the 24-module registry, autonomous Vercel environment synchronization, governed demo-data lifecycle and autonomous testing workflow against defined evidence. Until then, these capabilities must be reported as planned, in progress or unverified — never completed.

The blueprint is a strategic and technical planning document. It does not establish regulatory authorisation, guarantee trading outcomes or approve live-money execution. Regulatory and legal requirements must be verified with current official sources and qualified counsel before launch.

See [Version 1.0 platform blueprint](ODEIQurbanOS_PLATFORM_BLUEPRINT_V1.md) for all retained original platform requirements.
