"""Tests for explicit, scope-bound synthetic paper valuation."""
import unittest

from src.odeiqurbanos.portfolio.paper_valuation import value_paper_positions


class PaperValuationTests(unittest.TestCase):
    def setUp(self):
        self.projection = {
            "status": "PROJECTED_PAPER",
            "tenant_ref": "tenant-a",
            "workspace_ref": "workspace-a",
            "account_scope_ref": "paper-account-a",
            "financial_domain": "paper-simulation",
            "positions": [{
                "instrument_ref": "instrument-a",
                "currency": "USD",
                "quantity": "3",
                "average_cost": "100",
                "realized_pnl": "12",
                "fill_count": 2,
            }],
        }
        self.marks = [{
            "environment": "paper-simulation",
            "financial_domain": "paper-simulation",
            "tenant_ref": "tenant-a",
            "workspace_ref": "workspace-a",
            "account_scope_ref": "paper-account-a",
            "instrument_ref": "instrument-a",
            "currency": "USD",
            "price": "110",
            "observed_at": "2026-12-24T12:00:00Z",
        }]
        self.args = {
            "tenant_ref": "tenant-a",
            "workspace_ref": "workspace-a",
            "account_scope_ref": "paper-account-a",
            "as_of": "2026-12-24T12:01:00Z",
            "max_mark_age_seconds": 120,
        }

    def value(self, projection=None, marks=None, **overrides):
        args = {**self.args, **overrides}
        return value_paper_positions(
            projection or self.projection, self.marks if marks is None else marks, **args
        )

    def test_calculates_market_value_and_unrealized_pnl(self):
        result = self.value()
        position = result["positions"][0]
        self.assertEqual(position["market_value"], "330")
        self.assertEqual(position["unrealized_pnl"], "30")
        self.assertEqual(position["realized_pnl"], "12")
        self.assertEqual(result["market_value_by_currency"], {"USD": "330"})
        self.assertEqual(result["fx_conversion"], "NOT_PERFORMED")

    def test_rejects_cross_tenant_projection(self):
        changed = dict(self.projection, tenant_ref="tenant-b")
        with self.assertRaises(PermissionError):
            self.value(projection=changed)

    def test_rejects_cross_scope_mark(self):
        changed = [dict(self.marks[0], account_scope_ref="other-account")]
        with self.assertRaises(PermissionError):
            self.value(marks=changed)

    def test_rejects_stale_mark(self):
        with self.assertRaisesRegex(ValueError, "stale"):
            self.value(max_mark_age_seconds=30)

    def test_rejects_future_mark(self):
        changed = [dict(self.marks[0], observed_at="2026-12-24T12:02:00Z")]
        with self.assertRaisesRegex(ValueError, "future"):
            self.value(marks=changed)

    def test_rejects_missing_mark(self):
        with self.assertRaisesRegex(ValueError, "missing valuation mark"):
            self.value(marks=[])

    def test_rejects_duplicate_mark(self):
        with self.assertRaisesRegex(ValueError, "duplicate valuation mark"):
            self.value(marks=self.marks + [dict(self.marks[0])])

    def test_rejects_naive_valuation_timestamp(self):
        with self.assertRaisesRegex(ValueError, "timezone"):
            self.value(as_of="2026-12-24T12:01:00")

    def test_values_closed_zero_quantity_position(self):
        projection = dict(self.projection)
        projection["positions"] = [dict(self.projection["positions"][0],
            quantity="0", average_cost="0")]
        result = self.value(projection=projection)
        self.assertEqual(result["positions"][0]["market_value"], "0")
        self.assertEqual(result["positions"][0]["unrealized_pnl"], "0")

    def test_rejects_noncanonical_mark_price(self):
        changed = [dict(self.marks[0], price="1e2")]
        with self.assertRaisesRegex(ValueError, "canonical decimal"):
            self.value(marks=changed)

    def test_rejects_non_paper_mark(self):
        changed = [dict(self.marks[0], financial_domain="live")]
        with self.assertRaisesRegex(ValueError, "paper-simulation"):
            self.value(marks=changed)


    def test_rejects_noncanonical_or_non_string_realized_pnl(self):
        for value in ("1e2", "+12", "NaN", "-Infinity", 12, 12.5):
            projection = dict(self.projection)
            projection["positions"] = [dict(self.projection["positions"][0], realized_pnl=value)]
            with self.subTest(value=value):
                with self.assertRaisesRegex(ValueError, "canonical signed decimal"):
                    self.value(projection=projection)

    def test_accepts_canonical_negative_realized_pnl(self):
        projection = dict(self.projection)
        projection["positions"] = [dict(self.projection["positions"][0], realized_pnl="-12.50")]
        result = self.value(projection=projection)
        self.assertEqual(result["positions"][0]["realized_pnl"], "-12.50")

    def test_rejects_invalid_projected_position_identity(self):
        for field, value in (("instrument_ref", []), ("currency", "usd"), ("currency", None)):
            projection = dict(self.projection)
            projection["positions"] = [dict(self.projection["positions"][0], **{field: value})]
            with self.subTest(field=field, value=value):
                with self.assertRaises(ValueError):
                    self.value(projection=projection)


if __name__ == "__main__":
    unittest.main()
