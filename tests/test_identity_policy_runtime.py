"""Runtime tests for the deterministic ODEIQurbanOS policy evaluator."""
from datetime import datetime, timezone
import unittest

from src.odeiqurbanos.identity.policy import InMemoryNonceStore, evaluate_authorization

NOW = datetime(2026, 12, 24, 14, 0, tzinfo=timezone.utc)
DIGEST = "sha256:" + "a" * 64


def actor():
    return {
        "actor_ref": "actor-1", "tenant_ref": "tenant-1",
        "workspace_ref": "workspace-1", "audience": "odeiqurbanos-api",
        "session_status": "active", "issued_at": "2026-12-24T13:00:00Z",
        "expires_at": "2026-12-24T15:00:00Z", "environment": "test",
        "mfa_satisfied": True, "assurance_level": "high",
    }


def messages(risk="low", outcome="PERMIT"):
    req = {"payload": {
        "actor_ref": "actor-1", "tenant_ref": "tenant-1",
        "workspace_ref": "workspace-1", "action": "research.read",
        "resource_ref": "dataset-synthetic-1", "environment": "test",
        "parameter_digest": DIGEST, "risk_class": risk, "purpose": "research",
    }}
    dec = {"payload": {
        "decision_ref": "decision-1", "actor_ref": "actor-1",
        "tenant_ref": "tenant-1", "workspace_ref": "workspace-1",
        "action": "research.read", "resource_ref": "dataset-synthetic-1",
        "environment": "test", "parameter_digest": DIGEST,
        "outcome": outcome, "policy_version": "policy-v1",
        "issued_at": "2026-12-24T13:59:00Z",
        "expires_at": "2026-12-24T14:01:00Z", "nonce": "nonce-1",
    }}
    return req, dec


class IdentityPolicyRuntimeTests(unittest.TestCase):
    def setUp(self):
        self.request, self.decision = messages()
        self.context = actor()
        self.nonces = InMemoryNonceStore()

    def evaluate(self):
        return evaluate_authorization(
            self.request, self.decision, self.context,
            expected_audience="odeiqurbanos-api", now=NOW,
            nonce_store=self.nonces,
        )

    def test_exact_valid_permit_is_accepted_once(self):
        self.assertTrue(self.evaluate().permitted)
        with self.assertRaisesRegex(ValueError, "already been consumed"):
            self.evaluate()

    def test_cross_tenant_or_workspace_request_is_denied(self):
        self.request["payload"]["tenant_ref"] = "tenant-other"
        with self.assertRaisesRegex(ValueError, "trusted actor scope"):
            self.evaluate()
        self.request, self.decision = messages()
        self.request["payload"]["workspace_ref"] = "workspace-other"
        with self.assertRaisesRegex(ValueError, "trusted actor scope"):
            self.evaluate()

    def test_expired_or_revoked_session_is_denied(self):
        self.context["expires_at"] = "2026-12-24T13:59:59Z"
        with self.assertRaisesRegex(ValueError, "session is not currently valid"):
            self.evaluate()
        self.context = actor()
        self.context["session_status"] = "revoked"
        with self.assertRaisesRegex(ValueError, "not active"):
            self.evaluate()

    def test_wrong_audience_is_denied(self):
        self.context["audience"] = "another-service"
        with self.assertRaisesRegex(ValueError, "audience mismatch"):
            self.evaluate()

    def test_high_risk_requires_high_assurance_mfa(self):
        self.request, self.decision = messages(risk="critical")
        self.context["mfa_satisfied"] = False
        with self.assertRaisesRegex(ValueError, "high-assurance MFA"):
            self.evaluate()

    def test_decision_must_bind_exact_request_and_digest(self):
        self.decision["payload"]["resource_ref"] = "other-resource"
        with self.assertRaisesRegex(ValueError, "exact request"):
            self.evaluate()
        self.request, self.decision = messages()
        self.decision["payload"]["parameter_digest"] = "sha256:bad"
        with self.assertRaisesRegex(ValueError, "exact request"):
            self.evaluate()

    def test_deny_challenge_and_review_are_never_permitted(self):
        for outcome in ("DENY", "CHALLENGE", "REVIEW_REQUIRED"):
            self.request, self.decision = messages(outcome=outcome)
            with self.subTest(outcome=outcome), self.assertRaisesRegex(ValueError, "does not permit"):
                self.evaluate()

    def test_expired_and_future_permits_are_denied(self):
        for field, value in (("expires_at", "2026-12-24T13:59:59Z"),
                             ("issued_at", "2026-12-24T14:00:01Z")):
            self.request, self.decision = messages()
            self.decision["payload"][field] = value
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "not currently valid"):
                self.evaluate()

    def test_parameter_mutation_invalidates_policy_decision(self):
        self.request["payload"]["parameter_digest"] = "sha256:" + "b" * 64
        with self.assertRaisesRegex(ValueError, "exact request"):
            self.evaluate()

    def test_naive_timestamps_fail_closed(self):
        self.context["issued_at"] = "2026-12-24T13:00:00"
        with self.assertRaisesRegex(ValueError, "timezone"):
            self.evaluate()


if __name__ == "__main__":
    unittest.main()
