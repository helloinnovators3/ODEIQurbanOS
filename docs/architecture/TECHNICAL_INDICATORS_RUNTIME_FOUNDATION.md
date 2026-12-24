# OQ-07 deterministic technical-indicator runtime foundation

**Status:** pure research-only calculation library; not a production charting or signal service.

## Implemented

- Simple moving average (SMA), exponential moving average (EMA) and Wilder relative strength index (RSI).
- Decimal-string inputs and Decimal arithmetic; no binary floating-point price inputs.
- Explicit completed-bar requirement and strictly increasing, unique event timestamps.
- Decision-cutoff enforcement rejects future bars (look-ahead protection).
- Explicit warm-up values represented as null rather than fabricated zeroes.
- Versioned formula identifier: `odeiq-indicators-1.0.0`.
- Deterministic edge handling for flat, all-gain and all-loss RSI windows.

## Boundaries and remaining work

This library consumes caller-supplied bars. It does not fetch market data, verify data entitlements, define exchange calendars, normalize corporate actions, produce a tradable signal or submit orders. Production work still requires licensed data adapters, point-in-time snapshots, instrument precision/calendar semantics, broader indicator validation against approved reference implementations, streaming computation, persistence, observability and product-approved formula governance.

## Files

- Runtime: [indicators.py](../../src/odeiqurbanos/technicals/indicators.py)
- Tests: [test_indicators.py](../../tests/test_indicators.py)
