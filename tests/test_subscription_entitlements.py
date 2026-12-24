"""Tests for the OQ-23 subscription entitlement evaluator."""
import json
from datetime import datetime, timezone
from pathlib import Path
import unittest
from copy import deepcopy

from src.odeiqurbanos.subscription.entitlements import evaluate_entitlement

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = json.loads((ROOT / "contracts/fixtures/subscription-entitlement-v1.valid-messages.json").read_text())
ALLOW = FIXTURES["messages"][0]
DENY = FIXTURES["messages"][1]
NOW = datetime(2026, 12, 24, 12, 30, tzinfo=timezone.utc)


class SubscriptionEntitlementTests(unittest.TestCase):
    def evaluate(self, message=ALLOW, **kwargs):
        kwargs.setdefault("requested_feature", "advanced_backtesting")
        kwargs.setdefault("geography", "UG")
        kwargs.setdefault("now", NOW)
        return evaluate_entitlement(
            message, trusted_tenant_ref="tenant-demo-001",
            trusted_workspace_ref="workspace-demo-001", **kwargs,
        )

    def test_valid_active_subscription_allows_feature(self):
        result = self.evaluate()
        self.assertTrue(result.allowed)
        self.assertEqual(result.reason_codes, ("entitlement_permitted",))

    def test_explicit_deny_is_never_overridden_by_grace_period(self):
        result = self.evaluate(DENY, requested_feature="institutional_white_label")
        self.assertFalse(result.allowed)
        self.assertIn("payment_status_requires_review", result.reason_codes)

    def test_tenant_and_workspace_scope_are_bound(self):
        with self.assertRaisesRegex(PermissionError, "trusted tenant/workspace"):
            evaluate_entitlement(ALLOW, trusted_tenant_ref="tenant-other",
                trusted_workspace_ref="workspace-demo-001", requested_feature="advanced_backtesting",
                geography="UG", now=NOW)

    def test_feature_and_geography_are_enforced(self):
        self.assertFalse(self.evaluate(requested_feature="institutional_white_label").allowed)
        self.assertFalse(self.evaluate(geography="US").allowed)

    def test_effective_window_is_half_open(self):
        message = deepcopy(ALLOW)
        result = evaluate_entitlement(message, trusted_tenant_ref="tenant-demo-001",
            trusted_workspace_ref="workspace-demo-001", requested_feature="advanced_backtesting",
            geography="UG", now=datetime(2027, 1, 1, tzinfo=timezone.utc))
        self.assertFalse(result.allowed)
        self.assertIn("entitlement_outside_effective_window", result.reason_codes)

    def test_quota_limit_blocks_at_limit(self):
        result = self.evaluate(usage={"concurrent_backtests": 10})
        self.assertFalse(result.allowed)
        self.assertIn("quota_exhausted:concurrent_backtests", result.reason_codes)

    def test_unlimited_quota_period_is_not_enforced(self):
        message = deepcopy(ALLOW)
        message["payload"]["quotas"] = [{"quota_code": "requests", "limit": 0, "period": "unlimited"}]
        result = self.evaluate(message, usage={"requests": 999999})
        self.assertTrue(result.allowed)

    def test_malformed_quota_and_timestamp_types_fail_closed(self):
        message = deepcopy(ALLOW)
        message["payload"]["quotas"][0]["limit"] = True
        with self.assertRaisesRegex(ValueError, "non-negative integer"):
            self.evaluate(message)
        message = deepcopy(ALLOW)
        message["payload"]["effective_from"] = "not-a-date"
        with self.assertRaisesRegex(ValueError, "valid timestamp"):
            self.evaluate(message)

    def test_malformed_decision_status_and_period_types_fail_closed(self):
        for field, value, pattern in (
            ("decision", [], "unsupported entitlement decision"),
            ("subscription_status", [], "unsupported subscription status"),
        ):
            message = deepcopy(ALLOW)
            message["payload"][field] = value
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, pattern):
                self.evaluate(message)
        message = deepcopy(ALLOW)
        message["payload"]["quotas"][0]["period"] = []
        with self.assertRaisesRegex(ValueError, "unsupported quota period"):
            self.evaluate(message)

    def test_invalid_billing_account_and_requested_feature_fail_closed(self):
        for field, value, pattern in (
            ("billing_account_ref", [], "billing_account_ref"),
            ("requested_feature", "", "requested_feature"),
        ):
            message = deepcopy(ALLOW)
            message["payload"][field] = value
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, pattern):
                self.evaluate(message)

    def test_untrusted_environment_type_and_duplicate_quota_codes_fail_closed(self):
        message = deepcopy(ALLOW)
        message["environment"] = []
        with self.assertRaisesRegex(ValueError, "unsupported environment"):
            self.evaluate(message)
        message = deepcopy(ALLOW)
        message["payload"]["quotas"].append(deepcopy(message["payload"]["quotas"][0]))
        with self.assertRaisesRegex(ValueError, "unique non-empty"):
            self.evaluate(message)


if __name__ == "__main__":
    unittest.main()
