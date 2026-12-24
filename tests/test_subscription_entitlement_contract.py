"""Fail-closed conformance tests for OQ-23 subscription entitlements."""
from copy import deepcopy
from datetime import datetime
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = json.loads((ROOT / "contracts/schemas/subscription-entitlement-v1.message.schema.json").read_text())
FIXTURES = json.loads((ROOT / "contracts/fixtures/subscription-entitlement-v1.valid-messages.json").read_text())
CONTEXT = FIXTURES["authenticated_context"]
MESSAGES = {m["message_id"]: m for m in FIXTURES["messages"]}
NOW = datetime.fromisoformat("2026-12-24T12:00:00+00:00")


def instant(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def validate_decision(message, context, now):
    required = {"schema_version","message_type","message_id","occurred_at","correlation_id","tenant_ref","workspace_ref","environment","actor_ref","payload"}
    if not isinstance(message, dict) or not required.issubset(message):
        raise ValueError("subscription entitlement envelope is incomplete")
    if message["schema_version"] != "1.0.0" or message["message_type"] != "SubscriptionEntitlementDecision":
        raise ValueError("unsupported subscription entitlement contract")
    if message["tenant_ref"] != context["tenant_ref"] or message["workspace_ref"] != context["workspace_ref"]:
        raise ValueError("authenticated tenant/workspace scope mismatch")
    payload = message["payload"]
    fields = {"subscription_ref","plan_ref","billing_account_ref","subscription_status","decision","requested_feature","permitted_features","quotas","effective_from","effective_until","grace_until","geography","evidence_refs","policy_version","reason_codes"}
    if not isinstance(payload, dict) or not fields.issubset(payload):
        raise ValueError("subscription entitlement payload is incomplete")
    statuses = {"trial","active","past_due","suspended","cancelled","expired","unknown"}
    if payload["subscription_status"] not in statuses or payload["decision"] not in {"allow","deny"}:
        raise ValueError("unknown subscription status or decision")
    if not isinstance(payload["permitted_features"], list) or not isinstance(payload["quotas"], list):
        raise ValueError("features and quotas must be arrays")
    if not payload["geography"] or not payload["evidence_refs"] or not payload["reason_codes"]:
        raise ValueError("decision requires geography, evidence and reason codes")
    if len(payload["permitted_features"]) != len(set(payload["permitted_features"])):
        raise ValueError("duplicate permitted feature")
    quota_codes = [q.get("quota_code") for q in payload["quotas"] if isinstance(q, dict)]
    if len(quota_codes) != len(payload["quotas"]) or len(quota_codes) != len(set(quota_codes)):
        raise ValueError("invalid or duplicate quota")
    for quota in payload["quotas"]:
        if (not isinstance(quota.get("limit"), int) or isinstance(quota.get("limit"), bool)
                or quota["limit"] < 0 or quota.get("period") not in {"hour","day","month","billing_period","concurrent","unlimited"}):
            raise ValueError("invalid quota limit or period")
    starts = instant(payload["effective_from"])
    ends = instant(payload["effective_until"]) if payload["effective_until"] else None
    grace = instant(payload["grace_until"]) if payload["grace_until"] else None
    if ends is not None and ends <= starts:
        raise ValueError("subscription validity window is inverted")
    if grace is not None and (ends is None or grace < ends):
        raise ValueError("grace period must not end before subscription validity")
    if payload["decision"] == "allow":
        if payload["subscription_status"] not in {"trial","active"}:
            raise ValueError("only trial or active subscriptions may allow")
        if payload["requested_feature"] not in payload["permitted_features"]:
            raise ValueError("requested feature is not entitled")
        if starts > now or (ends is not None and now >= ends):
            raise ValueError("subscription is outside its effective window")
    if payload["subscription_status"] in {"suspended","cancelled","expired","unknown"} and payload["decision"] != "deny":
        raise ValueError("suspended, cancelled, expired and unknown subscriptions must deny")
    return True


class SubscriptionEntitlementContractTests(unittest.TestCase):
    def test_schema_is_versioned_and_closed(self):
        self.assertEqual(SCHEMA["$schema"], "https://json-schema.org/draft/2020-12/schema")
        self.assertFalse(SCHEMA["additionalProperties"])
        self.assertIn("decision", SCHEMA["$defs"])

    def test_all_internal_schema_references_resolve(self):
        def walk(value):
            if isinstance(value, dict):
                ref=value.get("$ref","")
                if ref.startswith("#/$defs/"):
                    self.assertIn(ref.split("/",2)[2], SCHEMA["$defs"])
                for child in value.values(): walk(child)
            elif isinstance(value,list):
                for child in value: walk(child)
        walk(SCHEMA)

    def test_synthetic_fixtures_pass(self):
        self.assertEqual(len(MESSAGES),2)
        for message in MESSAGES.values():
            with self.subTest(message=message["message_id"]):
                self.assertTrue(validate_decision(message, CONTEXT, NOW))

    def test_unlisted_feature_is_denied(self):
        item=deepcopy(MESSAGES["subscription-decision-001"])
        item["payload"]["requested_feature"]="institutional_white_label"
        with self.assertRaisesRegex(ValueError,"not entitled"):
            validate_decision(item,CONTEXT,NOW)

    def test_non_active_subscription_cannot_allow(self):
        for status in ("past_due","suspended","cancelled","expired","unknown"):
            item=deepcopy(MESSAGES["subscription-decision-001"])
            item["payload"]["subscription_status"]=status
            with self.subTest(status=status),self.assertRaisesRegex(ValueError,"only trial or active"):
                validate_decision(item,CONTEXT,NOW)

    def test_inverted_or_future_subscription_window_is_rejected(self):
        item=deepcopy(MESSAGES["subscription-decision-001"])
        item["payload"]["effective_until"]="2026-12-01T00:00:00Z"
        with self.assertRaisesRegex(ValueError,"inverted"):
            validate_decision(item,CONTEXT,NOW)
        item=deepcopy(MESSAGES["subscription-decision-001"])
        item["payload"]["effective_from"]="2027-01-01T00:00:00Z"
        with self.assertRaisesRegex(ValueError,"effective window"):
            validate_decision(item,CONTEXT,NOW)

    def test_duplicate_or_invalid_quotas_are_rejected(self):
        item=deepcopy(MESSAGES["subscription-decision-001"])
        item["payload"]["quotas"].append(deepcopy(item["payload"]["quotas"][0]))
        with self.assertRaisesRegex(ValueError,"duplicate quota"):
            validate_decision(item,CONTEXT,NOW)
        item=deepcopy(MESSAGES["subscription-decision-001"])
        item["payload"]["quotas"][0]["limit"]=True
        with self.assertRaisesRegex(ValueError,"invalid quota"):
            validate_decision(item,CONTEXT,NOW)

    def test_scope_and_evidence_are_mandatory(self):
        item=deepcopy(MESSAGES["subscription-decision-001"])
        item["tenant_ref"]="attacker-tenant"
        with self.assertRaisesRegex(ValueError,"scope mismatch"):
            validate_decision(item,CONTEXT,NOW)
        item=deepcopy(MESSAGES["subscription-decision-001"])
        item["payload"]["evidence_refs"]=[]
        with self.assertRaisesRegex(ValueError,"requires geography"):
            validate_decision(item,CONTEXT,NOW)


if __name__ == "__main__":
    unittest.main()
