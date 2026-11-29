# ADR 0001: Confirm requirements before selecting the technology stack

- **Status:** Accepted
- **Date:** 2026-11-29

## Context

The repository was empty when initialized. No product brief, module inventory, architecture, deployment target, integration list, or technology constraints were available. The product name alone is insufficient evidence for choosing a framework, database, or deployment model.

## Decision

Do not select or introduce an application stack until the authoritative product requirements and operating constraints are recovered and reviewed. Establish a technology-neutral documentation and governance baseline first.

## Consequences

- No application framework or runtime is declared.
- No module count is fabricated.
- The MAC-managed demo-data requirement is documented, but not falsely represented as implemented.
- Once requirements are approved, record the selected stack and material trade-offs in a separate architecture decision record.
