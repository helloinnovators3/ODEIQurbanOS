# OQ-22 webhook delivery lifecycle foundation

**Status:** Pure, non-production state-transition foundation.

## State graph

`PENDING → IN_FLIGHT → DELIVERED`

`IN_FLIGHT → RETRY_SCHEDULED → IN_FLIGHT`

`PENDING / IN_FLIGHT / RETRY_SCHEDULED → DEAD_LETTER`

`DEAD_LETTER → RETRY_SCHEDULED` is allowed only with an operator reference and literal independent approval.

## Enforced invariants

- Only the explicit state graph is accepted; a delivery cannot skip dispatch or retry states.
- Attempt count increments only when entering `IN_FLIGHT`.
- Dispatch cannot exceed the configured maximum attempt count.
- Retry scheduling requires a timezone-aware due timestamp strictly later than the transition timestamp and remaining attempt budget.
- Transition timestamps cannot move backwards when a prior timestamp is supplied.
- Dead-letter replay requires an operator reference and independent approval of literal `True`.
- Delivered is terminal. Dead-letter records are terminal until an explicitly approved replay is scheduled.
- Boolean values are rejected as integer attempt counters.

## Implementation

- Runtime: [delivery_lifecycle.py](../../src/odeiqurbanos/developer/delivery_lifecycle.py)
- Process-local authenticated replay guard: [replay_guard.py](../../src/odeiqurbanos/developer/replay_guard.py)
- Replay-guard tests: [test_webhook_replay_guard.py](../../tests/test_webhook_replay_guard.py)
- Tests: [test_developer_webhook_delivery_lifecycle.py](../../tests/test_developer_webhook_delivery_lifecycle.py)
- Related signature contract: [Developer Platform Webhook Security Contract](DEVELOPER_PLATFORM_WEBHOOK_CONTRACT.md)

## Explicit production gaps

This is a pure validator, not a delivery service. The replay guard verifies the HMAC before atomically claiming a scoped delivery ID and fails closed on capacity exhaustion, but its replay index is process-local and volatile. It does not provide durable/shared replay protection across processes, persist delivery state, enforce transactional compare-and-swap, claim work from a queue, dispatch HTTP, implement retry backoff/jitter, verify destination TLS, prevent SSRF, protect credentials, record durable audit events or guarantee exactly-once effects. A production worker must use a durable transactional store and an idempotent receiver/inbox. Delivery is generally at-least-once; consumers must tolerate duplicates.
