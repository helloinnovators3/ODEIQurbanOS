"""Deterministic completed-bar indicator tests for OQ-07."""
from decimal import Decimal
import unittest

from src.odeiqurbanos.technicals.indicators import calculate_indicator


def bars(values):
    return [{"event_time": f"2026-12-24T10:{i:02d}:00Z",
             "close": str(value), "is_complete": True}
            for i, value in enumerate(values)]


class IndicatorTests(unittest.TestCase):
    def test_sma_has_explicit_warmup_and_exact_decimal_values(self):
        result = calculate_indicator(bars([1, 2, 3, 4]), indicator="SMA", period=3,
                                     decision_cutoff_at="2026-12-24T11:00:00Z")
        self.assertEqual([p.value for p in result.points],
                         [None, None, Decimal(2), Decimal(3)])

    def test_ema_uses_sma_seed_and_versioned_recurrence(self):
        result = calculate_indicator(bars([10, 11, 12, 13]), indicator="EMA", period=3,
                                     decision_cutoff_at="2026-12-24T11:00:00Z")
        self.assertEqual(result.points[2].value, Decimal(11))
        self.assertEqual(result.points[3].value, Decimal(12))

    def test_rsi_uses_wilder_smoothing_and_handles_flat_series(self):
        result = calculate_indicator(bars([5, 5, 5, 5]), indicator="RSI", period=2,
                                     decision_cutoff_at="2026-12-24T11:00:00Z")
        self.assertIsNone(result.points[1].value)
        self.assertEqual(result.points[2].value, Decimal(50))
        self.assertEqual(result.points[3].value, Decimal(50))

    def test_rsi_handles_zero_losses_and_zero_gains(self):
        rising = calculate_indicator(bars([1, 2, 3, 4]), indicator="RSI", period=2,
                                     decision_cutoff_at="2026-12-24T11:00:00Z")
        falling = calculate_indicator(bars([4, 3, 2, 1]), indicator="RSI", period=2,
                                       decision_cutoff_at="2026-12-24T11:00:00Z")
        self.assertEqual(rising.points[-1].value, Decimal(100))
        self.assertEqual(falling.points[-1].value, Decimal(0))

    def test_future_incomplete_duplicate_and_out_of_order_bars_are_rejected(self):
        bad = bars([1, 2, 3])
        bad[-1]["event_time"] = "2026-12-24T12:00:00Z"
        with self.assertRaisesRegex(ValueError, "future bar"):
            calculate_indicator(bad, indicator="SMA", period=2,
                                decision_cutoff_at="2026-12-24T11:00:00Z")
        bad = bars([1, 2, 3])
        bad[-1]["is_complete"] = False
        with self.assertRaisesRegex(ValueError, "incomplete"):
            calculate_indicator(bad, indicator="SMA", period=2,
                                decision_cutoff_at="2026-12-24T11:00:00Z")
        bad = bars([1, 2, 3])
        bad[-1]["event_time"] = bad[-2]["event_time"]
        with self.assertRaisesRegex(ValueError, "strictly increasing"):
            calculate_indicator(bad, indicator="SMA", period=2,
                                decision_cutoff_at="2026-12-24T11:00:00Z")

    def test_invalid_decimal_period_and_indicator_are_rejected(self):
        bad = bars([1, 2])
        bad[0]["close"] = "NaN"
        with self.assertRaisesRegex(ValueError, "canonical"):
            calculate_indicator(bad, indicator="SMA", period=2,
                                decision_cutoff_at="2026-12-24T11:00:00Z")
        with self.assertRaisesRegex(ValueError, "positive integer"):
            calculate_indicator(bars([1, 2]), indicator="SMA", period=True,
                                decision_cutoff_at="2026-12-24T11:00:00Z")
        with self.assertRaisesRegex(ValueError, "SMA, EMA or RSI"):
            calculate_indicator(bars([1, 2]), indicator="MACD", period=2,
                                decision_cutoff_at="2026-12-24T11:00:00Z")


if __name__ == "__main__":
    unittest.main()
