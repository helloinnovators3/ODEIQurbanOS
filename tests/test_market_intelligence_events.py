"""Conformance and scope tests for OQ-06 market-intelligence events."""
from copy import deepcopy
import json
from pathlib import Path
import unittest

from src.odeiqurbanos.intelligence.events import validate_market_intelligence_event

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = json.loads((ROOT / "contracts/fixtures/market-intelligence-event-v1.valid-messages.json").read_text())["messages"][0]


class MarketIntelligenceEventTests(unittest.TestCase):
    def validate(self, message=FIXTURE, **scope):
        return validate_market_intelligence_event(message,
            trusted_tenant_ref=scope.get("tenant", "tenant-demo-001"),
            trusted_workspace_ref=scope.get("workspace", "workspace-demo-001"))

    def test_valid_provenance_bound_event_is_accepted(self):
        self.assertEqual(self.validate()["payload"]["event_ref"], "event-001")

    def test_tenant_and_workspace_must_match_trusted_context(self):
        for field in ("tenant_ref", "workspace_ref"):
            message = deepcopy(FIXTURE)
            message[field] = "tenant-other"
            with self.subTest(field=field), self.assertRaises(PermissionError):
                self.validate(message)

    def test_unknown_fields_and_missing_provenance_are_rejected(self):
        message = deepcopy(FIXTURE)
        message["unexpected"] = True
        with self.assertRaisesRegex(ValueError, "envelope"):
            self.validate(message)
        message = deepcopy(FIXTURE)
        del message["provenance"]["source_rights_ref"]
        with self.assertRaisesRegex(ValueError, "provenance"):
            self.validate(message)

    def test_invalid_digest_and_unlicensed_use_are_rejected(self):
        message = deepcopy(FIXTURE)
        message["provenance"]["content_digest"] = "sha256:invalid"
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            self.validate(message)
        message = deepcopy(FIXTURE)
        message["payload"]["permitted_uses"] = ["ai_training"]
        with self.assertRaisesRegex(ValueError, "unsupported use"):
            self.validate(message)

    def test_publication_observation_and_retention_order_are_enforced(self):
        message = deepcopy(FIXTURE)
        message["payload"]["observed_at"] = "2026-12-24T09:59:00Z"
        with self.assertRaisesRegex(ValueError, "observed_at"):
            self.validate(message)
        message = deepcopy(FIXTURE)
        message["payload"]["retention_until"] = "2026-12-24T09:00:00Z"
        with self.assertRaisesRegex(ValueError, "retention_until"):
            self.validate(message)

    def test_duplicate_instruments_and_unknown_category_are_rejected(self):
        message = deepcopy(FIXTURE)
        message["payload"]["instrument_refs"] = ["instrument-demo-001", "instrument-demo-001"]
        with self.assertRaisesRegex(ValueError, "unique list"):
            self.validate(message)
        message = deepcopy(FIXTURE)
        message["payload"]["event_category"] = "rumour"
        with self.assertRaisesRegex(ValueError, "category"):
            self.validate(message)

    def test_result_is_detached_from_input(self):
        message = deepcopy(FIXTURE)
        result = self.validate(message)
        result["payload"]["instrument_refs"].append("instrument-other")
        self.assertEqual(message["payload"]["instrument_refs"], ["instrument-demo-001"])


if __name__ == "__main__":
    unittest.main()
