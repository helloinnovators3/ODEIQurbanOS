# Synthetic Backtesting Runtime Foundation

**Status:** In-progress research/simulation foundation; not a complete OQ-13 module.

## Implemented

- Deterministic long-only buy/flat simulation over timezone-aware synthetic OHLC bars.
- Strategy callbacks receive only the history through the just-closed bar.
- Signals execute at the following bar open; a final-bar signal is not executed.
- Explicit adverse slippage and transaction-fee basis-point assumptions.
- Cash, unit position, equity curve, total return and maximum drawdown calculation.
- Strictly increasing timestamps, finite positive prices, OHLC consistency and synthetic-only input checks.
- Decimal arithmetic for prices, quantities, fees and equity.

## Deliberate limits

This is a minimal deterministic foundation, not an investment-performance engine. It does not implement point-in-time vendor datasets, corporate actions, dividends, borrow/shorting, partial fills, liquidity/market impact, order types, intrabar execution, portfolio allocation, benchmark analytics, statistical confidence, experiment storage, parallel execution, or ledger reconciliation. The caller's strategy callback must itself be causal; the engine limits its input history but cannot prove that strategy code has no hidden future-data access. Results are not persisted. No market data is fetched and no external order is submitted.

## Validation

The test module covers next-bar execution, history-window boundaries, fee/slippage impact, synthetic provenance, timestamp ordering/timezones, OHLC validation and invalid signals/costs.

OQ-13 remains Blocked in the module register until approved requirements, architecture, ownership and full acceptance evidence exist. This foundation does not change the 0/24 production-module count.
