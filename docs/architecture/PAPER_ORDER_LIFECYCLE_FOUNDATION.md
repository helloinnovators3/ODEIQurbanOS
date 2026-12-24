# Paper Order Lifecycle Foundation

**Status:** Partial OQ-14/OQ-15 foundation. Synthetic paper simulation only.

## Implemented

- Explicit, allowlisted order-state transitions from receipt through validation, risk approval, acceptance, partial/full fill and cancellation.
- Terminal states cannot transition again.
- Cumulative fill quantity is monotonic and cannot exceed the accepted order quantity.
- Partial fills must be strictly below total quantity; full fills must equal it.
- Cancellation requires a prior cancel-pending state.
- Non-fill transitions cannot mutate cumulative fill quantity.
- Canonical decimal-string validation and deterministic remaining-quantity calculation.

## Not implemented

This pure state machine is not a matching engine or persistent OMS. It does not provide concurrency control, event sourcing, durable idempotency, fill price/fee calculation, market simulation, ledger postings, broker connectivity, FIX, live execution, or operational reconciliation. The caller must independently authenticate the event and enforce risk approval before entering ACCEPTED.

## Production acceptance path

Add persisted append-only order events, optimistic concurrency/locking, unique idempotency constraints, signed event provenance, fill and cancellation race handling, deterministic simulator integration, ledger posting/reversal, reconciliation queues, observability and end-to-end contract tests. Keep live execution disabled until independent security, risk, compliance and legal gates are met.
