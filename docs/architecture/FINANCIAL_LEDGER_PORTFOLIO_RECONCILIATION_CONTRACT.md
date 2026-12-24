# ODEIQurbanOS Portfolio, Quant Ledger and Treasury Separation Contract

**Status:** Architecture-neutral financial-control contract draft.  
**Applies to:** OQ-17 Portfolio Management, OQ-19 Quant Ledger, OQ-20 Treasury & Settlement and the ODELPay HUB / broker / corporate-finance boundaries.  
**Approval:** Product owner, finance/control, independent risk/compliance, legal, broker/custody and operations approvals remain outstanding.

This contract defines accounting and reconciliation invariants for synthetic paper trading and future separately approved financial integrations. It does not select accounting software, database, payment provider, broker, custodian, settlement network, currency conversion source or deployment architecture. It does not authorize movement or custody of real funds.

## 1. Financial domains must remain separate

| Domain | Source of truth | ODEIQurbanOS boundary |
|---|---|---|
| Paper simulation | Isolated synthetic paper ledger | Owns virtual cash, positions, fees and simulated settlement; never represents customer assets |
| Customer trading account | Approved broker/custodian records and statements | Read/record references only through approved provider contracts; no assumption of custody |
| Broker-held assets | Broker/custodian books and confirmations | External balances/positions are reconciled observations, not balances ODEIQurbanOS can create |
| ODELPay HUB payment ledger | ODELPay HUB | Payment references/status only through approved integration; never duplicate or mutate payment ledger |
| Customer wallet/payment funds | ODELPay HUB / regulated payment provider | Not interchangeable with trading buying power or broker-held assets |
| OIPTECH corporate treasury | Approved corporate finance books/bank records | Separate organisation-level scope; never co-mingle with customer or paper balances |

A reference to a payment, transfer, broker funding or settlement instruction is not proof of finality or asset ownership. Any future movement requires its own approved authority, counterparty, legal basis, confirmation and reconciliation workflow.

## 2. Portfolio projection contract — OQ-17

Portfolio is a derived, time-stamped projection from validated fills, corporate-action events where approved, cash/fee ledger entries and permitted valuation observations. It is not independently editable and cannot mint a position or cash balance.

A projection records:
- portfolio/account scope, tenant/workspace and environment;
- projection version, source event watermark and deterministic replay reference;
- as-of timestamp, valuation timestamp, reporting currency and timezone;
- positions with instrument, quantity, cost basis method, price/source/time, market value and stale/quality flags;
- cash by currency, unsettled amounts separately, accrued fees and financing where applicable;
- realized/unrealized P&L method, FX conversion source/time and calculation version;
- reconciliation status, completeness and explicit missing/stale data warnings.

No aggregation may silently combine different tenants, accounts, currencies, environments or customer/corporate/paper domains. Unavailable or stale valuation is labelled unknown/stale rather than silently carried forward as current.

## 3. Quant Ledger journal contract — OQ-19

A journal is immutable, double-entry and balanced **per currency**. Each posting includes unique journal/posting ID, source event ID/type, account scope, tenant/workspace/environment, effective and recorded timestamps, policy/chart-of-accounts version, currency, decimal precision and correlation/causation references.

Rules:
1. Each journal has at least two entries and total debits equal total credits for each currency.
2. Amounts are positive decimal strings; currency precision and rounding policy are explicit.
3. No journal spans multiple financial domains or account scopes.
4. Source event identity is idempotent. Same source + same payload returns the original posting; same source + changed payload conflicts.
5. Posted entries are never overwritten/deleted. Corrections use linked reversal and replacement entries with reason and approver evidence.
6. Journal postings reference validated source fills/fees/adjustments; they cannot be fabricated from a UI balance edit.
7. Trial balance and account reconciliation must reproduce from immutable journal entries.
8. Suspense/unclassified entries are bounded, aged, owner-assigned and visible; they cannot be silently netted away.

For paper simulation, the ledger namespace and accounts are explicitly synthetic and inaccessible to live funding, payment, custody, broker or corporate finance systems.

## 4. Treasury and settlement reference contract — OQ-20

The OQ-20 paper-simulation scope records simulated cash obligations and settlement projections only. A future real settlement workflow is disabled until separately approved.

A settlement reference distinguishes:
- trade date, contractual settlement date and actual settlement confirmation date;
- currency, gross amount, fees/taxes, net amount and precision;
- instrument/venue/clearing/custody reference where applicable;
- settlement status (projected, instructed, acknowledged, partially settled, settled, failed, cancelled, disputed);
- counterparty confirmation and evidence references;
- source system, event IDs, correlation and reconciliation state.

An instruction is not a settlement. A payment API acknowledgement is not proof that securities or cash settled. A broker funding transfer is not a trade fill. Reconciliation must compare independent counterparty evidence and retain breaks for resolution.

## 5. Reconciliation contract

Every reconciliation run binds source systems, account/tenant/environment scope, cut-off time, currency, valuation/FX policy, source snapshots, mapping versions and run ID. It compares:
- OMS accepted/filled/cancelled order quantities against simulator/provider executions;
- fills and fees against Quant Ledger journals;
- portfolio positions/cash against replayed fill and journal projections;
- external broker/custodian statements against approved external observations;
- payment references against ODELPay HUB status without posting to its ledger;
- corporate treasury references against approved corporate books, outside customer and paper scopes.

Each break records expected/observed values, difference and currency, source references, severity, owner, age, status, root-cause category, resolution evidence and approving actor. A break is never auto-cleared solely because values are within an unapproved tolerance. Material/unresolved breaks block downstream release or settlement state promotion.

## 6. Precision, FX and valuation

- Use decimal arithmetic; binary floating point is not authoritative for money, price or quantity.
- Currency and instrument precision come from versioned reference data.
- Rounding mode and stage are explicit and reproducible.
- FX conversion records source, rate, pair direction, timestamp, timezone, spread/fee treatment and rate version.
- Never add unlike currencies without an approved conversion observation.
- Valuation inputs retain provider/source, event/receive timestamps, stale/quality flags and entitlement classification.
- Backdated corrections are represented as new linked events and replayed according to approved accounting policy.

## 7. Security, authorization and audit

Financial operations require authenticated tenant/account scope, least privilege, exact-action authorization, idempotency, separation of duties and append-only audit. Manual adjustments, reversals, chart-of-account changes, FX overrides and reconciliation closure require an independent approver under a finance-approved authority matrix.

Audit records must not expose bank credentials, payment tokens, broker secrets, private keys or unnecessary personal data. MAC is not a ledger editor; MAD is not a balance authority.

## 8. Required negative and acceptance scenarios

1. Paper ledger cannot read/write customer, broker, ODELPay HUB or corporate books.
2. Customer wallet funds cannot be treated as trading buying power without an approved legal and provider workflow.
3. Different tenants, accounts, environments and financial domains cannot be aggregated.
4. Journal imbalance per currency is rejected.
5. A duplicate source event cannot double-post; changed payload under same source identity conflicts.
6. Posted journals cannot be edited/deleted; correction requires linked reversal.
7. Binary floating-point money values and implicit FX conversions are rejected.
8. Stale/missing prices remain visibly stale/unknown and do not silently create current valuation.
9. Fill quantity, fee and journal source references must reconcile.
10. Settlement instruction/acknowledgement is not promoted to final settlement without independent confirmation.
11. Unresolved material reconciliation breaks block dependent release/state transitions.
12. Cross-tenant or cross-domain authorization is denied and audited.
13. Suspense accounts, tolerances and manual adjustments require explicit policy, owner and approval.
14. Replaying the same immutable source set reproduces the same portfolio and trial-balance projection.

## 9. Parallel ownership boundaries

| Modules | Shared responsibility |
|---|---|
| OQ-14 / OQ-15 | Validated simulated fills, order lifecycle and source-event identity |
| OQ-17 | Derived portfolio projection and valuation provenance |
| OQ-18 | Independent exposure/risk controls and stale-data blocks |
| OQ-19 | Double-entry Quant Ledger, immutable journals, trial balance and reversals |
| OQ-20 | Settlement references, cash obligations and reconciliation state |
| OQ-02 / OQ-04 | Financial permissions, audit and jurisdiction controls |
| ODELPay HUB / broker / custodian | Separate external systems of record; integration remains approval-gated |

## 10. Explicit non-claims and approvals

This is a contract and test baseline, not a production portfolio, ledger, treasury, payment, custody or settlement implementation. No real funds, broker credentials, bank accounts, customer wallets or external settlement instructions are enabled. Product, finance/control, risk/compliance, legal, provider and operations owners must approve accounting policy, chart of accounts, precision, FX, retention, reconciliation tolerances, counterparty evidence and any real-world integration.

Module accounting remains unchanged until actual functionality is merged and passes the relevant acceptance criteria.


## 11. Machine-readable v1 package

The [contract package](../../contracts/README.md) contains the versioned schema, synthetic fixtures and conformance tests. Production services must independently enforce financial-domain isolation, account scope, journal balancing, source-event idempotency, reversal lineage and reconciliation evidence. Passing the contract tests does not establish a production ledger or settlement capability.
