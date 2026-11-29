# Product Requirements Baseline

**Status:** Discovery required  
**Baseline date:** 2026-11-29  
**Active blocker:** [Issue #2 — recover and approve the ODEIQurbanOS product baseline](https://github.com/helloinnovators3/ODEIQurbanOS/issues/2)

## Confirmed project requirements

The following requirements are explicitly established:

1. The product is named **ODEIQurbanOS**.
2. The project requires a complete, auditable module inventory and a roadmap whose execution status matches the repository.
3. Reporting must distinguish total modules, built modules, in-progress modules, and remaining modules; each module must have an explicit status.
4. The product must support MAC-managed autonomous-testing demo data with controls to enable/disable, hide/show, and remove that data.
5. Demo data must be distinguishable from production data. The implementation must define authorization, isolation, auditability, and safe deletion before release.

## Unknowns requiring authoritative decisions

Issue #2 tracks the missing authoritative inputs. Do not infer these from the repository name. Obtain the approved product brief or explicit decisions for:

- The meaning and responsibilities of MAC in this product.
- Target users, roles, tenants, and core user journeys.
- The complete module list, module boundaries, and dependencies.
- Functional and non-functional requirements for each module.
- Geographic, regulatory, privacy, and data-residency requirements.
- Target deployment environments and infrastructure constraints.
- Approved languages, frameworks, databases, and integrations, if any.
- Identity, authentication, authorization, and audit requirements.
- API contracts, event flows, data model, and interoperability requirements.
- Accessibility, localization, performance, availability, and recovery targets.
- Definition of done and release/acceptance criteria.

## Requirements traceability

Once the product brief is recovered, create a traceability table with:

| Requirement ID | Requirement | Module(s) | Acceptance test | Status |
|---|---|---|---|---|
| TBD | Populate from approved product brief | TBD | TBD | Blocked |

No module count or architecture should be declared final until this baseline is approved.
