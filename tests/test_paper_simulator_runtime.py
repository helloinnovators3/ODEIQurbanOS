"""Tests for synthetic paper-order acceptance runtime."""
import unittest
from src.odeiqurbanos.paper.simulator import InMemoryPaperOrderStore, submit_paper_order


class PaperSimulatorTests(unittest.TestCase):
    def setUp(self):
        self.store = InMemoryPaperOrderStore()
        self.intent = {
            "message_type": "PaperOrderIntent", "environment": "paper-simulation",
            "tenant_ref": "tenant-a", "workspace_ref": "workspace-a",
            "provenance": {"synthetic": True},
            "payload": {"order_ref": "paper-001", "instrument_ref": "instrument-x",
                "side": "buy", "quantity": "2.5", "limit_price": "100.25",
                "intent_digest": "sha256:" + "a" * 64, "account_scope_ref": "paper-account",
                "idempotency_key": "paper-order-idempotency-0001"},
        }
        self.risk = {
            "message_type": "IndependentRiskDecision", "environment": "paper-simulation",
            "tenant_ref": "tenant-a", "workspace_ref": "workspace-a",
            "provenance": {"synthetic": True},
            "payload": {"outcome": "APPROVE_PAPER",
                "intent_digest": self.intent["payload"]["intent_digest"],
                "account_scope_ref": "paper-account",
                "issued_at": "2026-12-24T00:00:00Z", "expires_at": "2099-12-31T00:00:00Z"},
        }

    def submit(self, intent=None, risk=None, authorize=None):
        return submit_paper_order(intent or self.intent, risk or self.risk,
            trusted_tenant_ref="tenant-a", trusted_workspace_ref="workspace-a",
            authorize=authorize or (lambda *_: True), store=self.store)

    def test_accepts_exactly_bound_synthetic_paper_order(self):
        order = self.submit()
        self.assertEqual(order.status, "ACCEPTED")
        self.assertEqual(str(order.quantity), "2.5")
        self.assertEqual(order.filled_quantity, 0)

    def test_rejects_non_paper_environment(self):
        intent = {**self.intent, "environment": "production"}
        with self.assertRaisesRegex(ValueError, "paper-simulation"):
            self.submit(intent=intent)

    def test_rejects_real_or_unverified_provenance(self):
        intent = {**self.intent, "provenance": {"synthetic": False}}
        with self.assertRaisesRegex(ValueError, "synthetic provenance"):
            self.submit(intent=intent)

    def test_rejects_risk_decision_for_different_intent(self):
        risk = {**self.risk, "payload": {**self.risk["payload"], "intent_digest": "sha256:" + "b" * 64}}
        with self.assertRaisesRegex(PermissionError, "exact order intent"):
            self.submit(risk=risk)

    def test_rejects_policy_denial(self):
        with self.assertRaisesRegex(PermissionError, "authorization policy"):
            self.submit(authorize=lambda *_: False)

    def test_idempotent_replay_returns_same_order(self):
        first = self.submit()
        replay = self.submit()
        self.assertEqual(first, replay)

    def test_rejects_changed_payload_reusing_same_idempotency_key(self):
        self.submit()
        intent = {**self.intent, "payload": {
            **self.intent["payload"], "quantity": "3"
        }}
        with self.assertRaisesRegex(ValueError, "different order intent"):
            self.submit(intent=intent)

    def test_rejects_duplicate_order_ref_with_new_idempotency_key(self):
        self.submit()
        intent = {**self.intent, "payload": {**self.intent["payload"], "idempotency_key": "paper-order-idempotency-0002"}}
        with self.assertRaisesRegex(ValueError, "already exists"):
            self.submit(intent=intent)

    def test_rejects_non_string_risk_timestamps(self):
        risk = {**self.risk, "payload": {**self.risk["payload"], "issued_at": 123}}
        with self.assertRaisesRegex(PermissionError, "timestamps are invalid"):
            self.submit(risk=risk)

    def test_rejects_naive_risk_timestamps(self):
        risk = {**self.risk, "payload": {**self.risk["payload"],
            "issued_at": "2026-12-24T00:00:00", "expires_at": "2099-12-31T00:00:00"}}
        with self.assertRaisesRegex(PermissionError, "not currently valid"):
            self.submit(risk=risk)

    def test_rejects_future_issued_risk_decision(self):
        risk = {**self.risk, "payload": {**self.risk["payload"],
            "issued_at": "2099-01-01T00:00:00Z"}}
        with self.assertRaisesRegex(PermissionError, "not currently valid"):
            self.submit(risk=risk)

    def test_rejects_expired_risk_decision(self):
        risk = {**self.risk, "payload": {**self.risk["payload"],
            "issued_at": "2020-01-01T00:00:00Z", "expires_at": "2020-01-02T00:00:00Z"}}
        with self.assertRaisesRegex(PermissionError, "not currently valid"):
            self.submit(risk=risk)

    def test_rejects_invalid_quantity(self):
        intent = {**self.intent, "payload": {**self.intent["payload"], "quantity": "0"}}
        with self.assertRaisesRegex(ValueError, "positive"):
            self.submit(intent=intent)


if __name__ == "__main__":
    unittest.main()
