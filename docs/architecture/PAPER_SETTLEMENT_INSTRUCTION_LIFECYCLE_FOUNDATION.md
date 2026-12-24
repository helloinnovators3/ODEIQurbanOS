# OQ-20 Paper Settlement Instruction Lifecycle Foundation

## Scope

This is a deterministic, paper-simulation-only workflow state machine for settlement instructions. It records lifecycle decisions and references to external evidence. It does not initiate or confirm a real transfer of money or assets.

## Lifecycle

`DRAFT → VALIDATED → APPROVED → SUBMITTED → SETTLED`

Alternative terminal paths are `CANCELLED` before submission and `FAILED` after submission. Terminal states cannot be reopened by this state machine.

## Controls

- Tenant, workspace, account scope and source-trade references are mandatory.
- Positive canonical decimal amount, uppercase three-letter currency and ISO settlement date.
- Optimistic version checks and unique event references.
- Independent approver and approval reference for approval.
- Submission, confirmation and failure require evidence references.
- Events are appended to a returned immutable-style copy; input is not mutated.

## Boundaries and limitations

- The financial domain is fixed to `paper-simulation`.
- Evidence references are caller-supplied and are not independently authenticated here.
- No cash ledger, payment rail, custody, broker, clearing house or settlement network is connected.
- No durable storage, scheduler, reconciliation worker, FX, cut-off calendar, holiday calendar, netting or regulatory reporting is included.
- This is a technical foundation, not an OQ-20 production service. Production use requires trusted identity, independent approval verification, durable audit, counterparty controls, financial reconciliation, operational resilience and legal/regulatory review.

## Tests

The unit tests cover successful lifecycle, independent approval, required evidence, failure/cancellation paths, stale versions, duplicate event references, terminal-state rejection, scope/domain validation and malformed amounts/currency/dates.
