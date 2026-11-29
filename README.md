# ODEIQurbanOS

ODEIQurbanOS is the project repository for the ODEIQ urban operating system.

> **Project status:** Repository baseline established; product requirements discovery is active. The detailed product specification, approved module inventory, architecture, technology stack, and acceptance criteria have not yet been recovered or supplied. No product capabilities are claimed as implemented.

## Project governance

- Keep implementation, tests, documentation, and the roadmap synchronized.
- Fix discovered inconsistencies rather than documenting contradictory states.
- Autonomously merge every eligible, mergeable ODEIQurbanOS pull request without waiting for another prompt, provided repository protections, required reviews, and required checks are satisfied. Never bypass repository controls.
- Report the module inventory with explicit built, in-progress, and remaining counts. Do not invent module names or totals when the approved inventory is unavailable.
- Keep experimental/demo data isolated from production data.

## MAC-managed autonomous-testing demo data

The demo-data capability is a required product requirement, not an assertion that it is already implemented. Its eventual implementation must provide MAC-authorized controls to:

- Enable or disable demo data.
- Hide or show demo data in supported views.
- Remove demo data.
- Keep demo data clearly labelled and isolated from production records, writes, exports, and analytics unless an explicit, audited test boundary permits otherwise.
- Prevent demo-data operations from mutating production data.

Authorization, audit logging, tenancy boundaries, retention, and deletion semantics must be defined in the product/security design before this capability is considered production-ready.

## Repository status

See [ROADMAP.md](ROADMAP.md) for verified workstream status and next gates. The module count is currently **undetermined** because no approved module inventory is available; zero implemented modules must not be misrepresented as a zero-module product.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for the working agreements. Changes should include tests and documentation appropriate to their scope.
