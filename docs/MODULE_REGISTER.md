# Module Register

**Register status:** Awaiting approved product inventory  
**Last reconciled:** 2026-12-06  
**Active blocker:** [Issue #2 — recover and approve the ODEIQurbanOS product baseline](https://github.com/helloinnovators3/ODEIQurbanOS/issues/2)

There are currently no verified module definitions in this repository. This is not evidence that the intended product contains zero modules. The approved inventory and module boundaries are awaiting authoritative product inputs tracked in Issue #2.

## Current counts

| Metric | Count | Basis |
|---|---:|---|
| Total approved modules | Undetermined | Product inventory not supplied |
| Built | 0 | No application implementation exists |
| In progress | 0 | No module has an approved scope or active implementation |
| Remaining | Undetermined | Requires approved total |
| Blocked | Undetermined | Requires approved total and dependency mapping |

## Register

Replace this note with one row per approved module when the product inventory is available.

| Module ID | Module name | Scope / acceptance criteria | Dependencies | Status | Evidence |
|---|---|---|---|---|---|
| — | No approved modules registered | Awaiting product specification | — | Blocked | [Issue #2](https://github.com/helloinnovators3/ODEIQurbanOS/issues/2) |

## Status rules

- **Not started:** Defined and approved, but implementation has not begun.
- **In progress:** Approved scope is being implemented.
- **Built:** Merged to `main` and all required acceptance tests pass.
- **Blocked:** A named dependency or decision prevents progress.
- **Deferred:** Explicitly postponed by a recorded product decision.

Do not count platform infrastructure as a product module unless the approved product inventory classifies it as one. Update this register and `ROADMAP.md` together.
