# OQ-23 subscription entitlement contract foundation

**Status:** versioned, language-neutral entitlement decision contract with synthetic fixtures and standard-library conformance tests.

## Scope

Defines tenant/workspace-scoped subscription entitlement decisions for product features and quotas. Carries plan and subscription references, status, effective window, optional grace window, geography, evidence, policy version and reason codes.

## Safety and semantics

- Authenticated tenant/workspace context is authoritative; message scope is checked, not trusted.
- Only trial/active subscriptions may allow a feature.
- Unknown, suspended, cancelled and expired states fail closed.
- Requested features must be in the explicit permitted-feature list.
- Quotas have unique codes, non-negative integer limits and explicit periods.
- Grace periods are explicit evidence, not an implicit permission override.
- No payment credentials, card data, payment instructions or money movement are represented.

## Explicit limitations

This is not a billing engine, payment processor, invoicing service, tax engine, dunning workflow or production authorization service. It does not determine whether an invoice was paid. Production must verify subscription state from a trusted billing ledger/provider, enforce quotas atomically at service boundaries, preserve immutable entitlement history, reconcile provider events and handle disputes/refunds/tax according to jurisdiction. A past-due grace policy needs explicit approved product and legal rules before allowing access.

## Files

- Schema: [subscription-entitlement-v1.message.schema.json](../../contracts/schemas/subscription-entitlement-v1.message.schema.json)
- Fixtures: [subscription-entitlement-v1.valid-messages.json](../../contracts/fixtures/subscription-entitlement-v1.valid-messages.json)
- Tests: [test_subscription_entitlement_contract.py](../../tests/test_subscription_entitlement_contract.py)
