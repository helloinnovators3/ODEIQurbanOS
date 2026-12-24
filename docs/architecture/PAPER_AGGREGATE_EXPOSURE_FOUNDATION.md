# OQ-18 aggregate paper exposure policy foundation

**Status:** deterministic, non-production aggregate exposure evaluator.

## Scope

Evaluates one trusted, synthetic paper position snapshot in one currency. Computes gross marked exposure and per-instrument notional, then compares them with versioned policy limits.

## Enforced controls

- Paper-simulation environment and financial domain only.
- Exact trusted tenant, workspace and account-scope binding.
- Literal synthetic provenance.
- One currency per snapshot; no implicit FX conversion.
- Explicit allowlisted currencies.
- Timezone-aware snapshot timestamp; stale and future snapshots rejected.
- Canonical positive decimal quantities and marks.
- Duplicate instrument entries rejected.
- Versioned gross and per-instrument exposure limits.
- Fail-closed rejection reason codes.

## Explicit limitations

This is not a complete risk engine. It does not aggregate across accounts, calculate netting, leverage, margin, VaR, stress, liquidity, concentration across correlated assets, derivatives Greeks, FX, credit exposure or intraday limits. It trusts the caller to supply authentic marks and a correctly scoped snapshot. It does not persist decisions, reserve capacity, serialize concurrent order approvals or authorize live trading. Production acceptance requires independent mark provenance, durable policy versions, atomic exposure reservations, signed/audited decisions, adversarial tests and integration with identity, OMS and portfolio services.

## Files

- Runtime: [paper_exposure.py](../../src/odeiqurbanos/risk/paper_exposure.py)
- Tests: [test_paper_exposure.py](../../tests/test_paper_exposure.py)
- Existing per-order policy: [PAPER_RISK_POLICY_RUNTIME_FOUNDATION.md](PAPER_RISK_POLICY_RUNTIME_FOUNDATION.md)
