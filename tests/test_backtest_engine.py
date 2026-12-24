from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest

from odeiqurbanos.backtest import BacktestBar, run_backtest


def bars(prices):
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    return [BacktestBar(start + timedelta(days=i), Decimal(str(p)), Decimal(str(p + 1)),
                        Decimal(str(p - 1)), Decimal(str(p))) for i, p in enumerate(prices)]


def test_signal_executes_only_at_next_bar_open_and_never_final_bar():
    seen = []
    def strategy(history):
        seen.append(len(history))
        return "buy" if len(history) == 1 else "sell" if len(history) == 2 else None
    result = run_backtest(bars([10, 12, 14]), strategy, initial_cash="100", quantity="2")
    assert seen == [1, 2]
    assert [trade.execution_price for trade in result.trades] == [Decimal("12"), Decimal("14")]
    assert result.final_equity == Decimal("104")


def test_fees_and_adverse_slippage_reduce_result():
    result = run_backtest(bars([10, 12, 14]),
        lambda history: "buy" if len(history) == 1 else "sell" if len(history) == 2 else None,
        initial_cash="100", quantity="2", fee_bps="10", slippage_bps="10")
    assert result.final_equity < Decimal("104")
    assert all(trade.fee > 0 for trade in result.trades)


def test_rejects_non_synthetic_and_unsorted_bars():
    data = bars([10, 11])
    data[0] = BacktestBar(data[0].timestamp, data[0].open, data[0].high, data[0].low, data[0].close, False)
    with pytest.raises(ValueError, match="synthetic"):
        run_backtest(data, lambda history: None)
    data = bars([10, 11])
    data[1] = BacktestBar(data[0].timestamp, data[1].open, data[1].high, data[1].low, data[1].close)
    with pytest.raises(ValueError, match="increasing"):
        run_backtest(data, lambda history: None)


def test_rejects_invalid_ohlc_and_naive_timestamp():
    data = bars([10, 11])
    data[0] = BacktestBar(data[0].timestamp, Decimal("10"), Decimal("9"), Decimal("8"), Decimal("10"))
    with pytest.raises(ValueError, match="OHLC"):
        run_backtest(data, lambda history: None)
    data = bars([10, 11])
    data[0] = BacktestBar(datetime(2026, 1, 1), data[0].open, data[0].high, data[0].low, data[0].close)
    with pytest.raises(ValueError, match="timezone"):
        run_backtest(data, lambda history: None)


def test_rejects_invalid_signal_and_costs():
    with pytest.raises(ValueError, match="signal"):
        run_backtest(bars([10, 11]), lambda history: "short")
    with pytest.raises(ValueError, match="basis points"):
        run_backtest(bars([10, 11]), lambda history: None, fee_bps="10000")
