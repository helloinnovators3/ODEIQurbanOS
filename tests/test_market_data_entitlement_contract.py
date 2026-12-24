"""Fail-closed conformance checks for the market-data rights contract.

These standard-library checks do not grant data rights or implement a provider
entitlement service. Production adapters must evaluate the signed agreement,
provider policy and authenticated subject independently.
"""
from copy import deepcopy
from datetime import datetime
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "contracts" / "schemas" / "market-data-entitlement-v1.message.schema.json"
FIXTURE_PATH = ROOT / "contracts" / "fixtures" / "market-data-entitlement-v1.valid-messages.json"
SCHEMA = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
FIXTURES = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
CONTEXT = FIXTURES["authenticated_context"]
MESSAGES = {item["message_id"]: item for item in FIXTURES["messages"]}
NOW = datetime.fromisoformat("2026-12-24T12:00:00+00:00")
USES = {
    "display", "non_display_trading", "research", "backtest",
    "ai_inference", "ai_training", "derived_data", "redistribution", "export",
}


def instant(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def validate_decision(message, authenticated_context, now):
    required = {
        "schema_version", "message_type", "message_id", "occurred_at",
        "correlation_id", "tenant_ref", "workspace_ref", "environment",
        "actor_ref", "payload",
    }
    if not required.issubset(message):
        raise ValueError("entitlement decision envelope is incomplete")
    if message["schema_version"] != "1.0.0" or message["message_type"] != "DataEntitlementDecision":
        raise ValueError("unsupported entitlement contract")
    if message["tenant_ref"] != authenticated_context["tenant_ref"]:
        raise ValueError("tenant scope mismatch")
    if message["workspace_ref"] != authenticated_context["workspace_ref"]:
        raise ValueError("workspace scope mismatch")
    if message["environment"] not in {"development", "test", "paper-simulation", "production"}:
        raise ValueError("unsupported environment")

    payload = message["payload"]
    required_payload = {
        "entitlement_ref", "provider_ref", "agreement_ref", "dataset_ref",
        "venue_ref", "subject", "requested_use", "entitlement_status",
        "permitted_uses", "decision", "effective_from", "effective_until",
        "geography", "evidence_refs", "policy_version", "reason_codes",
    }
    if not required_payload.issubset(payload):
        raise ValueError("entitlement payload is incomplete")
    if payload["requested_use"] not in USES or not set(payload["permitted_uses"]).issubset(USES):
        raise ValueError("unknown data use")
    if payload["decision"] not in {"allow", "deny"}:
        raise ValueError("unknown entitlement decision")
    if payload["entitlement_status"] not in {"active", "expired", "unknown", "revoked"}:
        raise ValueError("unknown entitlement status")
    if not payload["evidence_refs"] or not payload["reason_codes"] or not payload["geography"]:
        raise ValueError("decision requires evidence, geography and reason codes")

    starts = instant(payload["effective_from"])
    ends = instant(payload["effective_until"]) if payload["effective_until"] else None
    if ends is not None and ends <= starts:
        raise ValueError("entitlement is outside its effective window: validity window is inverted")
    if payload["decision"] == "allow":
        if payload["entitlement_status"] != "active":
            raise ValueError("only active entitlements can allow access")
        if payload["requested_use"] not in payload["permitted_uses"]:
            raise ValueError("requested use is not licensed")
        if starts > now or (ends is not None and now >= ends):
            raise ValueError("entitlement is outside its effective window")
    if payload["entitlement_status"] in {"expired", "unknown", "revoked"} and payload["decision"] != "deny":
        raise ValueError("expired, unknown and revoked entitlements must fail closed")
    return True


class MarketDataEntitlementContractTests(unittest.TestCase):
    def test_schema_has_closed_envelope_and_required_use_definitions(self):
        self.assertEqual(SCHEMA["$schema"], "https://json-schema.org/draft/2020-12/schema")
        self.assertTrue(SCHEMA["additionalProperties"] is False)
        self.assertIn("decision", SCHEMA["$defs"])
        self.assertIn("use", SCHEMA["$defs"])
        self.assertIn("allOf", SCHEMA["$defs"]["decision"])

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

    def test_all_synthetic_fixture_decisions_pass(self):
        self.assertEqual(len(MESSAGES), 4)
        for message in MESSAGES.values():
            with self.subTest(message=message["message_id"]):
                validate_decision(message, CONTEXT, NOW)

    def test_only_explicitly_permitted_use_can_be_allowed(self):
        item = deepcopy(MESSAGES["entitlement-decision-001"])
        item["payload"]["requested_use"] = "ai_training"
        with self.assertRaisesRegex(ValueError, "not licensed"):
            validate_decision(item, CONTEXT, NOW)

    def test_unknown_expired_or_revoked_entitlement_cannot_allow(self):
        for status in ("unknown", "expired", "revoked"):
            item = deepcopy(MESSAGES["entitlement-decision-001"])
            item["payload"]["entitlement_status"] = status
            with self.subTest(status=status), self.assertRaisesRegex(ValueError, "only active"):
                validate_decision(item, CONTEXT, NOW)

    def test_future_or_expired_validity_window_cannot_allow(self):
        future = deepcopy(MESSAGES["entitlement-decision-001"])
        future["payload"]["effective_from"] = "2027-01-01T00:00:00Z"
        with self.assertRaisesRegex(ValueError, "effective window"):
            validate_decision(future, CONTEXT, NOW)
        expired = deepcopy(MESSAGES["entitlement-decision-001"])
        expired["payload"]["effective_until"] = "2026-12-01T00:00:00Z"
        with self.assertRaisesRegex(ValueError, "effective window"):
            validate_decision(expired, CONTEXT, NOW)

    def test_unknown_use_fails_closed(self):
        item = deepcopy(MESSAGES["entitlement-decision-001"])
        item["payload"]["requested_use"] = "unreviewed_ai_export"
        with self.assertRaisesRegex(ValueError, "unknown data use"):
            validate_decision(item, CONTEXT, NOW)

    def test_tenant_and_workspace_are_taken_from_authenticated_context(self):
        for field in ("tenant_ref", "workspace_ref"):
            item = deepcopy(MESSAGES["entitlement-decision-001"])
            item[field] = "attacker-controlled-scope"
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "scope mismatch"):
                validate_decision(item, CONTEXT, NOW)

    def test_decision_requires_audit_evidence_and_reason(self):
        for field in ("evidence_refs", "reason_codes", "geography"):
            item = deepcopy(MESSAGES["entitlement-decision-001"])
            item["payload"][field] = []
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "requires evidence"):
                validate_decision(item, CONTEXT, NOW)

    def test_unknown_entitlement_and_unlicensed_redistribution_are_denied(self):
        unknown = MESSAGES["entitlement-decision-003"]["payload"]
        self.assertEqual(unknown["decision"], "deny")
        self.assertEqual(unknown["entitlement_status"], "unknown")
        self.assertEqual(unknown["requested_use"], "redistribution")
        self.assertNotIn("redistribution", unknown["permitted_uses"])


if __name__ == "__main__":
    unittest.main()
