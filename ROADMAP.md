# ODEIQurbanOS Roadmap

**Last verified:** 2026-12-06  
**Current phase:** Requirements discovery (repository baseline established)  
**Active product blocker:** [Issue #2 — recover and approve the ODEIQurbanOS product baseline](https://github.com/helloinnovators3/ODEIQurbanOS/issues/2)  
**Active repository-administration item:** [Issue #8 — protect `main` and clean up merged work branches](https://github.com/helloinnovators3/ODEIQurbanOS/issues/8)

## Status definitions

- **Not started:** No implementation work has been verified.
- **In progress:** Work has a defined scope and active implementation or tracked execution.
- **Built:** The deliverable exists on the default branch and its required checks/tests pass.
- **Blocked:** A documented dependency prevents progress.
- **Undetermined:** The approved module inventory or acceptance criteria are not available, so a defensible count cannot be calculated.
- **Deferred:** An explicitly approved product decision postpones the work; record the decision and rationale.

## Execution status

| Workstream | Status | Evidence / exit criteria |
|---|---|---|
| Repository bootstrap and governance baseline | Built | The 13 tracked baseline files are committed, including required documents, contribution/security policies, PR template, validator, unit tests, ADR, documentation CI, and Dependabot configuration. Dependency-update validation after PR #22 passed on commit `3ed92249199fe508fb3409195a2e4f0cf6d7eac7`: [run 47679532750](https://github.com/helloinnovators3/ODEIQurbanOS/actions/runs/47679532750). The subsequent Roadmap evidence refresh in PR #24 also passed on main commit `9889a8c682511fbda7cf563440431e60e13ca987`: [run 47679620201](https://github.com/helloinnovators3/ODEIQurbanOS/actions/runs/47679620201). |
| Product requirements and module inventory | Blocked | [Issue #2](https://github.com/helloinnovators3/ODEIQurbanOS/issues/2) is open: authoritative product specification and approved module list are not available. |
| Architecture and technology selection | Blocked | Must follow confirmed requirements; no stack is assumed. |
| MAC-managed demo-data controls | Blocked | Requirement recorded; MAC authority, scope, authorization model, isolation design, audit, tests, and implementation pending. |
| CI, tests and quality gates | In progress | Documentation validation runs on pushes to `main` and pull requests. The checkout action is pinned to immutable commit `3d3c42e5aac5ba805825da76410c181273ba90b1` (v7.0.1), checkout credentials are not persisted, workflow permissions are read-only, and Dependabot checks GitHub Actions weekly. Application test, build, dependency, and security gates await an approved stack and application source. |
| Security and privacy design | Blocked | Initial security policy exists; product threat model, data classification, privacy controls, and operational requirements need product scope. |
| Repository branch protection and stale-branch cleanup | Blocked | Every branch in the live inventory remains unprotected and the rulesets endpoint is empty. The live inventory and merged work branches are tracked in [Issue #8](https://github.com/helloinnovators3/ODEIQurbanOS/issues/8), which remains open. The integration does not expose branch-protection mutation or branch deletion. Avoid fixed branch counts here because audit and pull-request branches change the inventory. |
| Release and operations | Not started | Deployment target and operational requirements not supplied. |

## Module accounting

- **Total modules:** Undetermined — no approved module inventory is present.
- **Built:** 0 verified.
- **In progress:** 0 verified.
- **Remaining:** Undetermined — cannot calculate without the total.
- **Blocked:** Module-level count undetermined.

These are evidence-based counts, not estimates. The first product-planning gate is to establish and approve a complete module inventory, then assign each module an owner, acceptance criteria, dependencies, and status. Once approved, this section must show every module individually and reconcile the totals.

## Ordered next gates

1. Resolve [Issue #2](https://github.com/helloinnovators3/ODEIQurbanOS/issues/2) by supplying/recovering the authoritative ODEIQurbanOS product brief, prior architecture decisions, and module inventory.
2. Resolve [Issue #8](https://github.com/helloinnovators3/ODEIQurbanOS/issues/8) by applying repository branch protection and safely retiring merged work branches.
3. Approve a requirements baseline and map every requirement to one or more modules and acceptance tests.
4. Select architecture and technology based on the approved requirements and deployment constraints.
5. Design MAC-managed demo-data lifecycle, authorization, audit, isolation, and safety boundaries.
6. Implement the smallest end-to-end vertical slice with automated tests and documentation.
7. Add CI/security/quality gates and release procedures.
8. Keep this roadmap synchronized with actual merged code and test evidence.

## Change control

Update this roadmap in the same pull request that changes a workstream's status. A module is not **Built** merely because code was written: it must be merged to the default branch and meet its documented acceptance criteria.
