# Synthetic Paper Portfolio-to-Ledger Reconciliation Runtime Foundation

**Status:** Non-production, read-only technical foundation.  
**Scope:** OQ-17 Portfolio, OQ-19 Quant Ledger and OQ-20 reconciliation boundary.  
**Safety:** Paper-simulation only. No journal posting, external account access, FX conversion, settlement instruction or automatic break closure.

## Implemented behavior

`src/odeiqurbanos/ledger/paper_reconciliation.py` compares two caller-supplied snapshots using explicit source-balance mappings. Every mapping specifies both source references, currency, sign conventions and a policy version. Every currency requires an explicit decimal tolerance. Snapshots must share the same tenant, workspace, account scope, financial domain and exact as-of cut-off. Each cut-off must also parse as a timezone-aware ISO-8601 timestamp; malformed and timezone-naive values are rejected.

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
