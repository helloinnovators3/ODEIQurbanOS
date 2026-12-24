# OQ-23 subscription entitlement evaluator foundation

**Status:** pure, non-production decision evaluator consuming the versioned entitlement contract.

## Implemented

- Authenticated tenant/workspace scope matching.
- Contract version, envelope and payload shape validation.
- Explicit allow/deny handling; an upstream deny is never overridden by a grace period.
- Subscription eligibility, requested-feature, geography and effective-window checks.
- Half-open entitlement validity interval `[effective_from, effective_until)`.
- Quota validation and caller-supplied usage checks, including unlimited periods.
- Fail-closed timestamp, duplicate quota, malformed numeric and scope validation.

## Verification

The regression suite covers explicit denial, tenant/workspace binding, feature and geography restrictions, half-open effective windows, quota exhaustion, unlimited quota periods, malformed enum and timestamp types, and duplicate quota codes.

## Boundaries

This evaluator does not create subscriptions or plans, process payments, collect payment credentials, issue invoices, persist entitlements, meter usage, reserve quotas atomically, settle billing accounts or provide production authorization middleware. Caller-supplied usage can be stale and is not a reservation. Production requires a durable plan/catalogue and subscription service, authoritative billing/payment integration, transactional quota reservations, idempotent usage ingestion, audit and reconciliation, entitlements API, operational controls and security review.

## Files

- Contract: [subscription entitlement schema](../../contracts/schemas/subscription-entitlement-v1.message.schema.json)
- Fixtures: [valid decision fixtures](../../contracts/fixtures/subscription-entitlement-v1.valid-messages.json)
- Runtime: [entitlements.py](../../src/odeiqurbanos/subscription/entitlements.py)
- Tests: [test_subscription_entitlements.py](../../tests/test_subscription_entitlements.py)
