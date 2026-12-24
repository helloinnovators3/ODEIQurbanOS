"""Regression tests for the fail-closed paper risk policy foundation."""
import unittest
from datetime import datetime, timezone
from src.odeiqurbanos.risk import evaluate_paper_risk


class PaperRiskPolicyTests(unittest.TestCase):
    def setUp(self):
        self.intent = {
            "schema_version": "1.0.0", "message_id": "intent-1", "message_type": "PaperOrderIntent",
            "correlation_id": "corr-1", "environment": "paper-simulation",
            "tenant_ref": "tenant-a", "workspace_ref": "workspace-a",
            "provenance": {"source": "synthetic-test", "synthetic": True},
            "payload": {"intent_digest": "sha256:" + "a" * 64, "account_scope_ref": "paper-account",
                "instrument_ref": "instrument-x", "side": "buy", "quantity": "2",
                "limit_price": "100", "order_type": "limit"},
        }
        self.policy = {"policy_version": "test-v1", "allowed_instruments": ["instrument-x"],
            "max_order_quantity": "5", "max_order_notional": "1000"}
        self.kwargs = {"trusted_tenant_ref": "tenant-a", "trusted_workspace_ref": "workspace-a",
            "decision_ref": "decision-1", "nonce": "nonce-1", "audit_ref": "audit-1",
            "now": datetime(2026, 12, 24, tzinfo=timezone.utc)}

    def evaluate(self, intent=None, policy=None, **kwargs):
        return evaluate_paper_risk(intent or self.intent, policy or self.policy,
            **(self.kwargs | kwargs))

    def test_approves_within_all_limits_and_emits_contract_envelope(self):
        result = self.evaluate()
        self.assertEqual(result["message_type"], "IndependentRiskDecision")
        self.assertEqual(result["payload"]["outcome"], "APPROVE_PAPER")
        self.assertEqual(result["payload"]["intent_digest"], self.intent["payload"]["intent_digest"])
        self.assertEqual(result["payload"]["account_scope_ref"], "paper-account")
        self.assertEqual(result["payload"]["expires_at"], "2026-12-24T00:00:30Z")

    def test_rejects_non_paper_environment(self):
        result = self.evaluate(intent=self.intent | {"environment": "production"})
        self.assertIn("PAPER_ENVIRONMENT_REQUIRED", result["payload"]["reason_codes"])

    def test_rejects_untrusted_tenant_or_workspace(self):
        result = self.evaluate(intent=self.intent | {"tenant_ref": "tenant-b"})
        self.assertIn("TRUSTED_SCOPE_MISMATCH", result["payload"]["reason_codes"])

    def test_rejects_non_synthetic_provenance(self):
        result = self.evaluate(intent=self.intent | {"provenance": {"synthetic": False}})
        self.assertIn("SYNTHETIC_PROVENANCE_REQUIRED", result["payload"]["reason_codes"])

    def test_rejects_instrument_not_in_allowlist(self):
        result = self.evaluate(policy=self.policy | {"allowed_instruments": ["other"]})
        self.assertIn("INSTRUMENT_NOT_ALLOWED", result["payload"]["reason_codes"])

    def test_rejects_quantity_limit_breach(self):
        intent = self.intent | {"payload": self.intent["payload"] | {"quantity": "6"}}
        result = self.evaluate(intent=intent)
        self.assertIn("MAX_ORDER_QUANTITY_EXCEEDED", result["payload"]["reason_codes"])

    def test_rejects_notional_limit_breach(self):
        intent = self.intent | {"payload": self.intent["payload"] | {"quantity": "3", "limit_price": "400"}}
        result = self.evaluate(intent=intent)
        self.assertIn("MAX_ORDER_NOTIONAL_EXCEEDED", result["payload"]["reason_codes"])

    def test_rejects_market_order_without_reference_price_contract(self):
        intent = self.intent | {"payload": self.intent["payload"] | {"order_type": "market"}}
        result = self.evaluate(intent=intent)
        self.assertIn("REFERENCE_PRICE_REQUIRED", result["payload"]["reason_codes"])

    def test_rejects_unversioned_policy(self):
        result = self.evaluate(policy=self.policy | {"policy_version": ""})
        self.assertIn("POLICY_VERSION_REQUIRED", result["payload"]["reason_codes"])

    def test_rejects_missing_order_type(self):
        intent = self.intent | {"payload": self.intent["payload"] | {"order_type": None}}
        result = self.evaluate(intent=intent)
        self.assertIn("REFERENCE_PRICE_REQUIRED", result["payload"]["reason_codes"])

    def test_rejects_invalid_policy_instead_of_approving(self):
        result = self.evaluate(policy={"allowed_instruments": ["instrument-x"]})
        self.assertEqual(result["payload"]["outcome"], "REJECT")
        self.assertIn("INVALID_RISK_POLICY_LIMITS", result["payload"]["reason_codes"])

    def test_rejects_malformed_intent_digest(self):
        intent = self.intent | {"payload": self.intent["payload"] | {"intent_digest": "bad"}}
        result = self.evaluate(intent=intent)
        self.assertIn("INVALID_INTENT_DIGEST", result["payload"]["reason_codes"])

    def test_rejects_exponent_decimal_not_allowed_by_contract(self):
        intent = self.intent | {"payload": self.intent["payload"] | {"quantity": "2e0"}}
        result = self.evaluate(intent=intent)
        self.assertIn("INVALID_ORDER_SIZE_OR_PRICE", result["payload"]["reason_codes"])

    def test_rejects_leading_zero_decimal_not_allowed_by_contract(self):
        intent = self.intent | {"payload": self.intent["payload"] | {"quantity": "02"}}
        result = self.evaluate(intent=intent)
        self.assertIn("INVALID_ORDER_SIZE_OR_PRICE", result["payload"]["reason_codes"])

    def test_rejects_non_string_synthetic_source(self):
        intent = self.intent | {"provenance": {"source": 123, "synthetic": True}}
        result = self.evaluate(intent=intent)
        self.assertIn("SYNTHETIC_PROVENANCE_REQUIRED", result["payload"]["reason_codes"])

    def test_requires_aware_clock(self):
        with self.assertRaisesRegex(ValueError, "timezone-aware"):
            self.evaluate(now=datetime(2026, 12, 24))

    def test_rejects_nonpositive_expiry_ttl(self):
        with self.assertRaisesRegex(ValueError, "positive integer"):
            self.evaluate(ttl_seconds=0)


if __name__ == "__main__":
    unittest.main()
