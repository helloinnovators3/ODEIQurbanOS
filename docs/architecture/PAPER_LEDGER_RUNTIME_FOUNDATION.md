# Synthetic Paper Ledger Runtime Foundation

**Status:** Partial OQ-19 runtime foundation. Paper simulation only.

## Implemented

- Strict message, tenant, workspace and financial-domain validation.
- Single-currency journal validation with at least two positive canonical decimal entries.
- Debit/credit equality and currency precision enforcement.
- Idempotent replay for the exact same journal payload.
- Conflict detection when an idempotency key or source event is reused with changed content.
- Immutable in-memory journal records; corrections use a new journal with explicit reversal lineage.
- Reversal must reference an existing journal and exactly invert its accounts, sides and amounts.
- Deterministic, read-only trial-balance projection scoped to one tenant, workspace, paper account and currency; reports gross debits/credits and debit-minus-credit per account without inferring account normal balances; verifies journal, idempotency and source-event indexes against the same canonical message before including a journal.
- No customer, broker, payment, custody or corporate ledger access.

## Limitations

The store is in-memory and not transactional, durable, concurrency-safe or tamper-evident. This is not a production accounting ledger, chart-of-accounts engine, durable trial balance, portfolio projection, treasury, settlement or reconciliation service. The in-memory trial-balance projection is a test foundation only. It does not independently verify source-fill authenticity or approver authority for adjustments.

## Production acceptance work

Introduce a durable append-only journal store with database-enforced uniqueness, transactional source-event/idempotency claims, signed audit evidence, approved chart of accounts and precision policy, durable trial-balance/replay verification, controlled reversal approval, reconciliation workflows, operational monitoring and end-to-end fill-to-ledger tests. Keep all real-money, custody and payment integrations disabled absent separate approvals.
