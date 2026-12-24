from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from odeiqurbanos.backtest import BacktestBar, run_backtest


def bars(prices):
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    return [
        BacktestBar(
            start + timedelta(days=i),
            Decimal(str(price)),
            Decimal(str(price + 1)),
            Decimal(str(price - 1)),
            Decimal(str(price)),
        )
        for i, price in enumerate(prices)
    ]


class BacktestEngineTests(unittest.TestCase):
    def test_signal_executes_only_at_next_bar_open_and_never_final_bar(self):
        seen = []

        def strategy(history):
            seen.append(len(history))
            return "buy" if len(history) == 1 else "sell" if len(history) == 2 else None

        result = run_backtest(
            bars([10, 12, 14]), strategy, initial_cash="100", quantity="2"
        )
        self.assertEqual(seen, [1, 2])
        self.assertEqual(
            [trade.execution_price for trade in result.trades],
            [Decimal("12"), Decimal("14")],
        )
        self.assertEqual(result.final_equity, Decimal("104"))

    def test_fees_and_adverse_slippage_reduce_result(self):
        result = run_backtest(
            bars([10, 12, 14]),
            lambda history: "buy" if len(history) == 1 else "sell" if len(history) == 2 else None,
            initial_cash="100",
            quantity="2",
            fee_bps="10",
            slippage_bps="10",
        )
        self.assertLess(result.final_equity, Decimal("104"))
        self.assertTrue(all(trade.fee > 0 for trade in result.trades))

    def test_rejects_non_synthetic_and_unsorted_bars(self):
        data = bars([10, 11])
        data[0] = BacktestBar(
            data[0].timestamp, data[0].open, data[0].high, data[0].low,
            data[0].close, False
        )
        with self.assertRaisesRegex(ValueError, "synthetic"):
            run_backtest(data, lambda history: None)

        data = bars([10, 11])
        data[1] = BacktestBar(
            data[0].timestamp, data[1].open, data[1].high, data[1].low,
            data[1].close
        )
        with self.assertRaisesRegex(ValueError, "increasing"):
            run_backtest(data, lambda history: None)

    def test_rejects_invalid_ohlc_and_naive_timestamp(self):
        data = bars([10, 11])
        data[0] = BacktestBar(
            data[0].timestamp, Decimal("10"), Decimal("9"),
            Decimal("8"), Decimal("10")
        )
        with self.assertRaisesRegex(ValueError, "OHLC"):
            run_backtest(data, lambda history: None)

        data = bars([10, 11])
        data[0] = BacktestBar(
            datetime(2026, 1, 1), data[0].open, data[0].high,
            data[0].low, data[0].close
        )
        with self.assertRaisesRegex(ValueError, "timezone"):
            run_backtest(data, lambda history: None)

    def test_rejects_invalid_signal_and_costs(self):
        with self.assertRaisesRegex(ValueError, "signal"):
            run_backtest(bars([10, 11]), lambda history: "short")
        with self.assertRaisesRegex(ValueError, "basis points"):
            run_backtest(
                bars([10, 11]), lambda history: None, fee_bps="10000"
            )


if __name__ == "__main__":
    unittest.main()
