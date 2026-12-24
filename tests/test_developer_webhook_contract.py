"""Conformance tests for the OQ-22 webhook delivery envelope and HMAC verifier."""
from datetime import datetime, timezone
import hashlib
import hmac
import json
from pathlib import Path
import unittest

from odeiqurbanos.developer.webhooks import verify_webhook_signature

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = json.loads((ROOT / "contracts/schemas/developer-webhook-v1.message.schema.json").read_text(encoding="utf-8"))
FIXTURES = json.loads((ROOT / "contracts/fixtures/developer-webhook-v1.valid-messages.json").read_text(encoding="utf-8"))


def signature(secret: bytes, timestamp: str, body: bytes) -> str:
    return hmac.new(secret, timestamp.encode("ascii") + b"." + body, hashlib.sha256).hexdigest()


class DeveloperWebhookContractTests(unittest.TestCase):
    def test_schema_is_closed_and_versioned(self):
        self.assertEqual(SCHEMA["$schema"], "https://json-schema.org/draft/2020-12/schema")
        self.assertIs(SCHEMA["additionalProperties"], False)
        self.assertEqual(SCHEMA["properties"]["schema_version"]["const"], "1.0.0")
        self.assertEqual(SCHEMA["properties"]["signature"]["properties"]["algorithm"]["const"], "hmac-sha256")

    def test_all_internal_schema_references_resolve(self):
        def walk(value):
            if isinstance(value, dict):
                ref = value.get("$ref", "")
                if ref.startswith("#/$defs/"):
                    self.assertIn(ref.split("/", 2)[2], SCHEMA["$defs"])
                for child in value.values():
                    walk(child)
            elif isinstance(value, list):
                for child in value:
                    walk(child)
        walk(SCHEMA)

    def test_fixture_binds_delivery_to_authenticated_scope(self):
        self.assertEqual(len(FIXTURES["messages"]), 1)
        message = FIXTURES["messages"][0]
        self.assertEqual(message["tenant_ref"], FIXTURES["authenticated_context"]["tenant_ref"])
        self.assertEqual(message["workspace_ref"], FIXTURES["authenticated_context"]["workspace_ref"])
        self.assertNotEqual(message["event_id"], message["delivery_id"])
        self.assertEqual(message["signature"]["algorithm"], "hmac-sha256")

    def test_valid_hmac_is_accepted(self):
        secret, timestamp, body = b"synthetic-test-secret", "2026-12-24T10:00:02Z", b'{"event":"paper.order.accepted"}'
        now = datetime(2026, 12, 24, 10, 0, 10, tzinfo=timezone.utc)
        self.assertTrue(verify_webhook_signature(body, timestamp, signature(secret, timestamp, body), secret, now=now))

    def test_modified_body_is_rejected(self):
        secret, timestamp = b"synthetic-test-secret", "2026-12-24T10:00:02Z"
        digest = signature(secret, timestamp, b'{"event":"paper.order.accepted"}')
        with self.assertRaisesRegex(ValueError, "signature mismatch"):
            verify_webhook_signature(b'{"event":"paper.order.filled"}', timestamp, digest, secret,
                                     now=datetime(2026, 12, 24, 10, 0, 10, tzinfo=timezone.utc))

    def test_stale_and_future_timestamps_are_rejected(self):
        secret, now = b"synthetic-test-secret", datetime(2026, 12, 24, 10, 0, 10, tzinfo=timezone.utc)
        for timestamp in ("2026-12-24T09:50:00Z", "2026-12-24T10:01:00Z"):
            body = b"{}"
            with self.subTest(timestamp=timestamp), self.assertRaises(ValueError):
                verify_webhook_signature(body, timestamp, signature(secret, timestamp, body), secret, now=now, tolerance_seconds=30)

    def test_malformed_timestamp_signature_and_secret_are_rejected(self):
        now = datetime(2026, 12, 24, 10, 0, 10, tzinfo=timezone.utc)
        with self.assertRaises(ValueError):
            verify_webhook_signature(b"{}", "not-a-time", "0" * 64, b"secret", now=now)
        with self.assertRaises(ValueError):
            verify_webhook_signature(b"{}", "2026-12-24T10:00:10Z", "bad", b"secret", now=now)
        with self.assertRaises(ValueError):
            verify_webhook_signature(b"{}", "2026-12-24T10:00:10Z", "0" * 64, b"", now=now)


if __name__ == "__main__":
    unittest.main()
