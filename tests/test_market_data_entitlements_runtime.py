"""Runtime tests for OQ-05 market-data entitlement evaluation."""
from copy import deepcopy
from datetime import datetime, timezone
import json
from pathlib import Path
import unittest

from src.odeiqurbanos.marketdata.entitlements import evaluate_market_data_entitlement

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = json.loads((ROOT / "contracts/fixtures/market-data-entitlement-v1.valid-messages.json").read_text())
ALLOW = FIXTURES["messages"][0]
DENY = FIXTURES["messages"][1]
NOW = datetime(2026, 12, 24, 12, 0, tzinfo=timezone.utc)


class MarketDataEntitlementRuntimeTests(unittest.TestCase):
    def evaluate(self, message=ALLOW, **overrides):
        args = {
            "trusted_tenant_ref": "tenant-demo-001",
            "trusted_workspace_ref": "workspace-demo-001",
            "requested_provider_ref": "provider-synthetic-demo",
            "requested_agreement_ref": "agreement-synthetic-demo",
            "requested_dataset_ref": "dataset-demo-equities",
            "requested_venue_ref": "venue-demo",
            "requested_subject_type": "service",
            "requested_subject_ref": "research-service-demo",
            "requested_use": "research",
            "geography": "UG",
            "now": NOW,
        }
        args.update(overrides)
        return evaluate_market_data_entitlement(message, **args)

    def test_exact_active_entitlement_allows_requested_research(self):
        result = self.evaluate()
        self.assertTrue(result.allowed)
        self.assertEqual(result.reason_codes, ("data_use_permitted",))

    def test_explicit_deny_is_never_overridden(self):
        result = self.evaluate(DENY, requested_use="ai_training",
            requested_subject_ref="ai-research-service-demo")
        self.assertFalse(result.allowed)
        self.assertIn("requested_use_not_licensed", result.reason_codes)

    def test_tenant_and_workspace_are_bound_to_trusted_context(self):
        for field in ("tenant_ref", "workspace_ref"):
            message = deepcopy(ALLOW)
            message[field] = "tenant-attacker"
            with self.subTest(field=field), self.assertRaises(PermissionError):
                self.evaluate(message)

    def test_provider_agreement_dataset_venue_and_subject_are_exactly_bound(self):
        for field, value, expected in (
            ("requested_provider_ref", "provider-other", "provider_mismatch"),
            ("requested_agreement_ref", "agreement-other", "agreement_mismatch"),
            ("requested_dataset_ref", "dataset-other", "dataset_mismatch"),
            ("requested_venue_ref", "venue-other", "venue_mismatch"),
            ("requested_subject_ref", "service-other", "subject_mismatch"),
        ):
            result = self.evaluate(**{field: value})
            self.assertFalse(result.allowed)
            self.assertIn(expected, result.reason_codes)

    def test_use_geography_and_validity_window_are_enforced(self):
        self.assertFalse(self.evaluate(requested_use="ai_training").allowed)
        self.assertIn("geography_not_permitted", self.evaluate(geography="US").reason_codes)
        self.assertIn("entitlement_outside_effective_window", self.evaluate(
            now=datetime(2027, 1, 1, tzinfo=timezone.utc)).reason_codes)

    def test_unknown_or_expired_allow_is_rejected(self):
        message = deepcopy(ALLOW)
        message["payload"]["entitlement_status"] = "unknown"
        self.assertIn("entitlement_not_active", self.evaluate(message).reason_codes)

    def test_duplicate_or_malformed_permissions_fail_closed(self):
        message = deepcopy(ALLOW)
        message["payload"]["permitted_uses"].append("research")
        with self.assertRaisesRegex(ValueError, "unique supported"):
            self.evaluate(message)
        message = deepcopy(ALLOW)
        message["payload"]["geography"] = []
        with self.assertRaisesRegex(ValueError, "geography"):
            self.evaluate(message)

    def test_malformed_time_and_naive_clock_fail_closed(self):
        message = deepcopy(ALLOW)
        message["payload"]["effective_from"] = "not-a-time"
        with self.assertRaisesRegex(ValueError, "valid ISO-8601"):
            self.evaluate(message)
        with self.assertRaisesRegex(ValueError, "timezone-aware"):
            self.evaluate(now=datetime(2026, 12, 24, 12, 0))

    def test_subject_and_use_enums_are_validated_before_comparison(self):
        message = deepcopy(ALLOW)
        message["payload"]["subject"]["subject_type"] = []
        with self.assertRaisesRegex(ValueError, "subject type"):
            self.evaluate(message)
        with self.assertRaisesRegex(ValueError, "unknown requested"):
            self.evaluate(requested_use=[])


if __name__ == "__main__":
    unittest.main()
