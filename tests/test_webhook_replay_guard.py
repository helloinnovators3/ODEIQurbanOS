"""Tests for the process-local OQ-22 webhook replay guard."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import hashlib
import hmac
import unittest

from src.odeiqurbanos.developer import WebhookReplayGuard, WebhookReplayError


class WebhookReplayGuardTests(unittest.TestCase):
    def setUp(self):
        self.guard = WebhookReplayGuard(retention_seconds=600, max_entries=10)
        self.now = datetime(2026, 12, 24, 12, 0, tzinfo=timezone.utc)
        self.secret = b"test-secret-only"
        self.body = b'{"event":"order.paper.accepted"}'
        self.timestamp = self.now.isoformat().replace("+00:00", "Z")
        self.signature = hmac.new(
            self.secret, self.timestamp.encode("ascii") + b"." + self.body, hashlib.sha256
        ).hexdigest()
        self.args = {
            "tenant_ref": "tenant-a", "workspace_ref": "workspace-a",
            "endpoint_ref": "endpoint-a", "delivery_id": "delivery-a",
            "raw_body": self.body, "timestamp": self.timestamp,
            "signature_hex": self.signature, "secret": self.secret, "now": self.now,
        }

    def test_accepts_first_valid_delivery(self):
        result = self.guard.accept(**self.args)
        self.assertTrue(result["accepted"])
        self.assertEqual(result["replay_protection"], "process-local")

    def test_rejects_duplicate_delivery_even_with_valid_signature(self):
        self.guard.accept(**self.args)
        with self.assertRaisesRegex(WebhookReplayError, "already been accepted"):
            self.guard.accept(**self.args)

    def test_scope_is_part_of_replay_identity(self):
        self.guard.accept(**self.args)
        result = self.guard.accept(**(self.args | {"endpoint_ref": "endpoint-b"}))
        self.assertTrue(result["accepted"])

    def test_invalid_signature_does_not_consume_delivery_id(self):
        bad = self.args | {"signature_hex": "0" * 64}
        with self.assertRaisesRegex(ValueError, "signature mismatch"):
            self.guard.accept(**bad)
        self.assertTrue(self.guard.accept(**self.args)["accepted"])

    def test_expired_replay_record_is_pruned(self):
        self.guard.accept(**self.args)
        later = self.now + timedelta(minutes=11)
        timestamp = later.isoformat().replace("+00:00", "Z")
        signature = hmac.new(self.secret, timestamp.encode("ascii") + b"." + self.body, hashlib.sha256).hexdigest()
        replay = self.args | {"now": later, "timestamp": timestamp, "signature_hex": signature}
        self.assertTrue(self.guard.accept(**replay)["accepted"])

    def test_capacity_fails_closed(self):
        guard = WebhookReplayGuard(retention_seconds=600, max_entries=1)
        guard.accept(**self.args)
        second = self.args | {"delivery_id": "delivery-b"}
        with self.assertRaisesRegex(WebhookReplayError, "capacity"):
            guard.accept(**second)

    def test_concurrent_duplicate_delivery_is_accepted_once(self):
        guard = WebhookReplayGuard(retention_seconds=600, max_entries=10)
        def call(_):
            try:
                guard.accept(**self.args)
                return "accepted"
            except WebhookReplayError:
                return "rejected"
        with ThreadPoolExecutor(max_workers=8) as pool:
            outcomes = list(pool.map(call, range(8)))
        self.assertEqual(outcomes.count("accepted"), 1)
        self.assertEqual(outcomes.count("rejected"), 7)


if __name__ == "__main__":
    unittest.main()
