"""Deterministic, synthetic-only, next-bar-open backtest foundation.

Signals are computed after each bar closes and can only observe bars available
through that close. Orders execute at the following bar open with explicit
basis-point fees and adverse slippage. This is research scaffolding, not a
production execution or accounting engine.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal, InvalidOperation
from typing import Callable, Sequence


@dataclass(frozen=True)
class BacktestBar:
    timestamp: datetime
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal
    synthetic: bool = True


@dataclass(frozen=True)
class BacktestTrade:
    side: str
    signal_time: datetime
    execution_time: datetime
    quantity: Decimal
    execution_price: Decimal
    fee: Decimal


@dataclass(frozen=True)
class BacktestResult:
    initial_cash: Decimal
    final_equity: Decimal
    total_return: Decimal
    max_drawdown: Decimal
    trades: tuple[BacktestTrade, ...]
    equity_curve: tuple[Decimal, ...]
    bars_processed: int


def _decimal(value: Decimal | str | int, field: str) -> Decimal:
    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"{field} must be a valid decimal") from exc
    if not result.is_finite() or result <= 0:
        raise ValueError(f"{field} must be finite and positive")
    return result


def _bps(value: Decimal | str | int, field: str) -> Decimal:
    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"{field} must be a valid decimal") from exc
    if not result.is_finite() or result < 0 or result >= Decimal("10000"):
        raise ValueError(f"{field} must be between 0 and 10000 basis points")
    return result / Decimal("10000")


def run_backtest(bars: Sequence[BacktestBar], signal: Callable[[tuple[BacktestBar, ...]], str | None], *,
                 initial_cash: Decimal | str = "10000", quantity: Decimal | str = "1",
                 fee_bps: Decimal | str = "0", slippage_bps: Decimal | str = "0") -> BacktestResult:
    """Run a long-only buy/flat strategy with next-bar-open execution.

    The signal callback receives an immutable history ending at the just-closed
    bar. A signal on the final bar is intentionally not executed because there
    is no subsequent bar open. The strategy is responsible for using only that
    supplied history; the engine never passes future bars to the callback.
    """
    if not bars or len(bars) < 2:
        raise ValueError("at least two bars are required")
    cash = _decimal(initial_cash, "initial_cash")
    units = _decimal(quantity, "quantity")
    fee_rate = _bps(fee_bps, "fee_bps")
    slip_rate = _bps(slippage_bps, "slippage_bps")
    previous = None
    for bar in bars:
        if not isinstance(bar, BacktestBar) or bar.synthetic is not True:
            raise ValueError("backtest accepts synthetic BacktestBar records only")
        if bar.timestamp.tzinfo is None:
            raise ValueError("bar timestamps must be timezone-aware")
        if previous is not None and bar.timestamp <= previous:
            raise ValueError("bar timestamps must be strictly increasing")
        o, h, l, c = (_decimal(bar.open, "open"), _decimal(bar.high, "high"),
                      _decimal(bar.low, "low"), _decimal(bar.close, "close"))
        if h < max(o, c, l) or l > min(o, c, h):
            raise ValueError("invalid OHLC relationship")
        previous = bar.timestamp

    trades: list[BacktestTrade] = []
    equity_curve: list[Decimal] = []
    peak = cash
    max_drawdown = Decimal("0")
    holding = False
    for index, bar in enumerate(bars):
        mark = cash + (units * bar.close if holding else Decimal("0"))
        equity_curve.append(mark)
        peak = max(peak, mark)
        if peak > 0:
            max_drawdown = max(max_drawdown, (peak - mark) / peak)
        if index == len(bars) - 1:
            break
        action = signal(tuple(bars[: index + 1]))
        if action not in (None, "buy", "sell"):
            raise ValueError("signal must be None, 'buy', or 'sell'")
        if action == "buy" and not holding:
            next_bar = bars[index + 1]
            price = next_bar.open * (Decimal("1") + slip_rate)
            gross = units * price
            fee = gross * fee_rate
            if gross + fee > cash:
                continue
            cash -= gross + fee
            holding = True
            trades.append(BacktestTrade("buy", bar.timestamp, next_bar.timestamp, units, price, fee))
        elif action == "sell" and holding:
            next_bar = bars[index + 1]
            price = next_bar.open * (Decimal("1") - slip_rate)
            gross = units * price
            fee = gross * fee_rate
            cash += gross - fee
            holding = False
            trades.append(BacktestTrade("sell", bar.timestamp, next_bar.timestamp, units, price, fee))

    final_equity = cash + (units * bars[-1].close if holding else Decimal("0"))
    if not equity_curve or equity_curve[-1] != final_equity:
        equity_curve[-1] = final_equity
    total_return = (final_equity - _decimal(initial_cash, "initial_cash")) / _decimal(initial_cash, "initial_cash")
    peak = _decimal(initial_cash, "initial_cash")
    max_drawdown = Decimal("0")
    for equity in equity_curve:
        peak = max(peak, equity)
        max_drawdown = max(max_drawdown, (peak - equity) / peak)
    return BacktestResult(_decimal(initial_cash, "initial_cash"), final_equity, total_return,
                          max_drawdown, tuple(trades), tuple(equity_curve), len(bars))
