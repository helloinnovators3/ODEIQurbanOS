# Synthetic Paper Portfolio-to-Ledger Reconciliation Runtime Foundation

**Status:** Non-production, read-only technical foundation.  
**Scope:** OQ-17 Portfolio, OQ-19 Quant Ledger and OQ-20 reconciliation boundary.  
**Safety:** Paper-simulation only. No journal posting, external account access, FX conversion, settlement instruction or automatic break closure.

## Implemented behavior

`src/odeiqurbanos/ledger/paper_reconciliation.py` compares two caller-supplied snapshots using explicit source-balance mappings. Every mapping specifies both source references, currency, sign conventions and a policy version. Every currency requires an explicit, finite, non-negative decimal tolerance; zero is permitted for exact-match policies. Snapshots must share the same tenant, workspace, account scope, financial domain and exact as-of cut-off. Each cut-off must also parse as a timezone-aware ISO-8601 timestamp; malformed and timezone-naive values are rejected.

The report returns matched comparisons or visible breaks with source references, normalized amounts, difference, tolerance and mapping-policy version. Inputs are not mutated. Decimal strings are used throughout; binary floating-point values, implicit FX, missing mappings, unknown references, duplicate mappings and cross-scope data are rejected.

## Deliberate non-features

- No automatic chart-of-accounts normal-balance inference.
- No automatic tolerance or materiality selection.
- No aggregation across currencies or FX conversion.
- No durable run store, authenticated snapshot provenance or concurrent transaction boundary.
- No posting, adjustment, reversal, suspense allocation or break closure.
- No broker, custodian, payment, customer-asset or corporate-finance connectivity.

The mapping and sign policy must be explicitly approved by the relevant finance/control owner before use beyond synthetic tests. This is not a production reconciliation service and does not change formal OQ module counts.

## API

The public package export is `reconcile_paper_balances` from `src.odeiqurbanos.ledger`. Callers supply two snapshots, an explicit mapping list, per-currency tolerances, trusted scope and a run reference. Mapping signs must be integer `-1` or `1`; boolean values are rejected.

## Verification

`tests/test_paper_portfolio_ledger_reconciliation.py` covers matching and breaks, explicit tolerances, tenant/workspace/account isolation, paper-only domain, cut-off equality, required sign conventions, mapping uniqueness, currency consistency, canonical decimal inputs and input immutability.


## Explicit source snapshot adapters

`src/odeiqurbanos/ledger/paper_reconciliation_snapshots.py` adds two caller-controlled adapters:

- `build_paper_portfolio_valuation_snapshot` converts an existing `VALUED_PAPER` projection into balance rows using an explicit one-to-one mapping from instrument/currency pairs to balance references. It includes position market values only; it does not invent cash, liabilities or account semantics.
- `build_paper_ledger_trial_balance_snapshot` converts a balanced `PROJECTED_PAPER_TRIAL_BALANCE` into signed balance rows using an explicit one-to-one mapping from ledger account references to balance references. The cut-off is supplied by the caller because the current trial-balance projection does not establish an as-of timestamp.

Both adapters validate paper-only financial domain, trusted tenant/workspace/account scope, timezone-aware ISO-8601 cut-offs, unique and complete mappings, currencies and canonical decimal amounts. The ledger adapter preserves debit-minus-credit signs and does not infer normal-balance conventions. Callers must still supply approved cross-source reconciliation mappings and sign policies to `reconcile_paper_balances`.

These adapters are deterministic transformations, not a durable snapshot service. They do not establish the provenance or freshness of upstream marks/journals, include cash or liabilities automatically, perform FX, post journals or close breaks.


## Paper reconciliation break disposition state machine

`src/odeiqurbanos/ledger/paper_reconciliation_breaks.py` adds an append-only, in-memory operator disposition foundation:

- `create_paper_reconciliation_breaks` creates one review record for each `BREAK` comparison, using an explicit one-to-one mapping reference supplied by the caller. Matched comparisons are not turned into breaks.
- `apply_paper_reconciliation_break_disposition` supports `ACKNOWLEDGE` (`OPEN` → `UNDER_REVIEW`), `RESOLVE` (`UNDER_REVIEW` → `RESOLVED`) and `REOPEN` (`RESOLVED` → `UNDER_REVIEW`).
- Every event requires a unique event reference, actor, reason and timezone-aware timestamp. Expected-version checks reject stale updates. Event timestamps must be chronological from break creation through every appended disposition; out-of-order or corrupted history is rejected.
- Resolution requires evidence references, an enumerated resolution code, an approval reference and a distinct approver. Reopening requires new evidence.
- The original reconciliation comparison is retained unchanged in the break record.

This is a pure state transition foundation, not durable workflow infrastructure. It does not authenticate actors, verify approval references against an approval service, guarantee transactional concurrency, assign work queues, post adjustments, modify source snapshots or automatically clear breaks. A production implementation still needs durable append-only storage, authorization and independent approval integration, event signing, concurrency controls, evidence retention and operator/MAD interfaces.
