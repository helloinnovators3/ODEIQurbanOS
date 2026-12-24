"""Regression tests for aggregate paper exposure policy."""
import unittest
from datetime import datetime, timezone

from src.odeiqurbanos.risk import evaluate_paper_exposure


class PaperExposureTests(unittest.TestCase):
    def setUp(self):
        self.snapshot = {
            "environment": "paper-simulation", "financial_domain": "paper-simulation",
            "synthetic": True, "tenant_ref": "tenant-a", "workspace_ref": "workspace-a",
            "account_scope_ref": "paper-account", "currency": "USD",
            "as_of": "2026-12-24T10:00:00Z",
            "positions": [
                {"instrument_ref": "instrument-a", "currency": "USD", "quantity": "2", "mark_price": "100"},
                {"instrument_ref": "instrument-b", "currency": "USD", "quantity": "1", "mark_price": "150"},
            ],
        }
        self.policy = {
            "policy_version": "exposure-v1", "allowed_currencies": ["USD"],
            "max_snapshot_age_seconds": 60, "max_gross_exposure": "500",
            "max_instrument_exposure": "250",
        }
        self.kwargs = {
            "trusted_tenant_ref": "tenant-a", "trusted_workspace_ref": "workspace-a",
            "trusted_account_scope_ref": "paper-account",
            "now": datetime(2026, 12, 24, 10, 0, 30, tzinfo=timezone.utc),
        }

    def evaluate(self, snapshot=None, policy=None, **kwargs):
        return evaluate_paper_exposure(snapshot or self.snapshot, policy or self.policy, **(self.kwargs | kwargs))

    def test_approves_scoped_fresh_snapshot_and_calculates_gross(self):
        result = self.evaluate()
        self.assertEqual(result["outcome"], "APPROVE_PAPER")
        self.assertEqual(result["gross_exposure"], "350")
        self.assertEqual(result["instrument_exposures"][0]["notional"], "200")

    def test_rejects_gross_and_instrument_limit_breaches(self):
        policy = self.policy | {"max_gross_exposure": "300", "max_instrument_exposure": "150"}
        result = self.evaluate(policy=policy)
        self.assertIn("MAX_GROSS_EXPOSURE_EXCEEDED", result["reason_codes"])
        self.assertIn("MAX_INSTRUMENT_EXPOSURE_EXCEEDED", result["reason_codes"])

    def test_rejects_wrong_scope_and_non_paper_domain(self):
        result = self.evaluate(snapshot=self.snapshot | {"tenant_ref": "tenant-b", "environment": "live"})
        self.assertIn("TRUSTED_SCOPE_MISMATCH", result["reason_codes"])
        self.assertIn("PAPER_ENVIRONMENT_REQUIRED", result["reason_codes"])

    def test_rejects_non_synthetic_snapshot(self):
        result = self.evaluate(snapshot=self.snapshot | {"synthetic": 1})
        self.assertIn("SYNTHETIC_PROVENANCE_REQUIRED", result["reason_codes"])

    def test_rejects_stale_or_future_snapshot(self):
        stale = self.snapshot | {"as_of": "2026-12-24T09:58:00Z"}
        future = self.snapshot | {"as_of": "2026-12-24T10:01:00Z"}
        self.assertIn("STALE_SNAPSHOT", self.evaluate(snapshot=stale)["reason_codes"])
        self.assertIn("FUTURE_SNAPSHOT", self.evaluate(snapshot=future)["reason_codes"])

    def test_rejects_mixed_or_disallowed_currency(self):
        mixed = self.snapshot | {"positions": self.snapshot["positions"] + [
            {"instrument_ref": "instrument-c", "currency": "EUR", "quantity": "1", "mark_price": "1"}]}
        self.assertIn("MIXED_CURRENCY_SNAPSHOT", self.evaluate(snapshot=mixed)["reason_codes"])
        policy = self.policy | {"allowed_currencies": ["EUR"]}
        self.assertIn("CURRENCY_NOT_ALLOWED", self.evaluate(policy=policy)["reason_codes"])

    def test_rejects_duplicate_instrument_and_invalid_mark(self):
        duplicate = self.snapshot | {"positions": self.snapshot["positions"] * 2}
        self.assertIn("INVALID_OR_DUPLICATE_INSTRUMENT", self.evaluate(snapshot=duplicate)["reason_codes"])
        bad = self.snapshot | {"positions": [self.snapshot["positions"][0] | {"mark_price": "NaN"}]}
        self.assertIn("INVALID_POSITION_MARK_OR_QUANTITY", self.evaluate(snapshot=bad)["reason_codes"])

    def test_rejects_empty_positions_and_invalid_timestamp(self):
        self.assertIn("EMPTY_POSITION_SNAPSHOT", self.evaluate(snapshot=self.snapshot | {"positions": []})["reason_codes"])
        self.assertIn("INVALID_SNAPSHOT_TIME", self.evaluate(snapshot=self.snapshot | {"as_of": "2026-12-24T10:00:00"})["reason_codes"])

    def test_rejects_invalid_policy_and_naive_clock(self):
        self.assertIn("INVALID_EXPOSURE_LIMITS", self.evaluate(policy=self.policy | {"max_gross_exposure": "0"})["reason_codes"])
        with self.assertRaisesRegex(ValueError, "timezone-aware"):
            self.evaluate(now=datetime(2026, 12, 24, 10, 0, 30))


if __name__ == "__main__":
    unittest.main()
