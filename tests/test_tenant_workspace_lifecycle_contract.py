"""Conformance tests for OQ-01 tenant/workspace lifecycle events."""
from copy import deepcopy
from datetime import datetime
import json
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]
SCHEMA=json.loads((ROOT/"contracts/schemas/tenant-workspace-lifecycle-v1.message.schema.json").read_text())
FIXTURES=json.loads((ROOT/"contracts/fixtures/tenant-workspace-lifecycle-v1.valid-messages.json").read_text())
EVENTS=FIXTURES["events"]
NOW=datetime.fromisoformat("2026-12-24T12:02:00+00:00")

TRANSITIONS={
 ("tenant","TENANT_ACTIVATED","pending","active"),
 ("tenant","TENANT_SUSPENDED","active","suspended"),
 ("tenant","TENANT_REACTIVATED","suspended","active"),
 ("tenant","TENANT_CLOSED","active","closed"),
 ("tenant","TENANT_CLOSED","suspended","closed"),
 ("workspace","WORKSPACE_ACTIVATED","draft","active"),
 ("workspace","WORKSPACE_SUSPENDED","active","suspended"),
 ("workspace","WORKSPACE_REACTIVATED","suspended","active"),
 ("workspace","WORKSPACE_ARCHIVED","active","archived"),
 ("workspace","WORKSPACE_ARCHIVED","suspended","archived"),
}
APPROVAL_ACTIONS={"TENANT_SUSPENDED","TENANT_CLOSED","WORKSPACE_SUSPENDED","WORKSPACE_ARCHIVED"}


def validate_event(message):
    required={"schema_version","message_type","message_id","occurred_at","correlation_id","tenant_ref","workspace_ref","actor_ref","environment","payload"}
    if not isinstance(message,dict) or not required.issubset(message):
        raise ValueError("lifecycle event envelope is incomplete")
    if message["schema_version"]!="1.0.0" or message["message_type"]!="TenantWorkspaceLifecycleEvent":
        raise ValueError("unsupported lifecycle contract")
    if message["environment"] not in {"development","test","paper-simulation","production"}:
        raise ValueError("unsupported environment")
    payload=message["payload"]
    fields={"target_type","target_ref","action","before_status","after_status","expected_state_version","resulting_state_version","idempotency_key","policy_decision_ref","approval_ref","reason","evidence_refs"}
    if not isinstance(payload,dict) or not fields.issubset(payload):
        raise ValueError("lifecycle payload is incomplete")
    transition=(payload["target_type"],payload["action"],payload["before_status"],payload["after_status"])
    if transition not in TRANSITIONS:
        raise ValueError("invalid lifecycle state transition")
    if not isinstance(message["tenant_ref"],str) or not message["tenant_ref"].strip():
        raise ValueError("trusted tenant reference is required")
    if payload["target_type"]=="tenant" and message["workspace_ref"] is not None:
        raise ValueError("tenant lifecycle event must not claim workspace scope")
    if payload["target_type"]=="workspace" and (not isinstance(message["workspace_ref"],str) or message["workspace_ref"]!=payload["target_ref"]):
        raise ValueError("workspace target must match envelope workspace scope")
    expected=payload["expected_state_version"]
    resulting=payload["resulting_state_version"]
    if (isinstance(expected,bool) or not isinstance(expected,int) or expected<0\n            or isinstance(resulting,bool) or not isinstance(resulting,int) or resulting!=expected+1):
        raise ValueError("state version must advance exactly once")
    if not isinstance(payload["idempotency_key"],str) or len(payload["idempotency_key"])<16:
        raise ValueError("idempotency key is too short")
    if (not isinstance(payload["policy_decision_ref"],str) or not payload["policy_decision_ref"].strip()\n            or not isinstance(payload["reason"],str) or len(payload["reason"])<8\n            or not isinstance(payload["evidence_refs"],list) or not payload["evidence_refs"]\n            or any(not isinstance(item,str) or not item.strip() for item in payload["evidence_refs"])):\n        raise ValueError("policy, reason and evidence are required")\n    if payload["action"] in APPROVAL_ACTIONS and (not isinstance(payload["approval_ref"],str) or not payload["approval_ref"].strip()):\n        raise ValueError("independent approval is required")\n    occurred=datetime.fromisoformat(message["occurred_at"].replace("Z","+00:00"))\n    if occurred.tzinfo is None or occurred.utcoffset() is None:\n        raise ValueError("event timestamp must include a timezone")
    return True


class TenantWorkspaceLifecycleContractTests(unittest.TestCase):
    def test_schema_is_versioned_and_closed(self):
        self.assertEqual(SCHEMA["$schema"],"https://json-schema.org/draft/2020-12/schema")
        self.assertFalse(SCHEMA["additionalProperties"])
        self.assertIn("event",SCHEMA["$defs"])

    def test_internal_schema_references_resolve(self):
        def walk(value):
            if isinstance(value,dict):
                ref=value.get("$ref","")
                if ref.startswith("#/$defs/"): self.assertIn(ref.split("/",2)[2],SCHEMA["$defs"])
                for child in value.values(): walk(child)
            elif isinstance(value,list):
                for child in value: walk(child)
        walk(SCHEMA)

    def test_synthetic_fixtures_pass(self):
        self.assertEqual(len(EVENTS),2)
        for event in EVENTS: self.assertTrue(validate_event(event))

    def test_invalid_state_transition_is_rejected(self):
        event=deepcopy(EVENTS[0]);event["payload"]["before_status"]="closed"
        with self.assertRaisesRegex(ValueError,"invalid lifecycle state transition"): validate_event(event)

    def test_workspace_scope_must_match_target(self):
        event=deepcopy(EVENTS[1]);event["payload"]["target_ref"]="workspace-other"
        with self.assertRaisesRegex(ValueError,"match envelope"): validate_event(event)

    def test_tenant_event_cannot_claim_workspace_scope(self):
        event=deepcopy(EVENTS[0]);event["workspace_ref"]="workspace-demo-001"
        with self.assertRaisesRegex(ValueError,"must not claim workspace"): validate_event(event)

    def test_suspension_and_closure_require_independent_approval(self):
        for action,before,after in (("TENANT_SUSPENDED","active","suspended"),("TENANT_CLOSED","active","closed")):
            event=deepcopy(EVENTS[0]);event["payload"].update(action=action,before_status=before,after_status=after)
            with self.subTest(action=action),self.assertRaisesRegex(ValueError,"independent approval"): validate_event(event)

    def test_state_version_must_advance_exactly_once(self):
        event=deepcopy(EVENTS[0]);event["payload"]["resulting_state_version"]=3
        with self.assertRaisesRegex(ValueError,"advance exactly once"): validate_event(event)

    def test_malformed_tenant_version_and_timestamp_types_fail_closed(self):\n        event=deepcopy(EVENTS[0]);event["tenant_ref"]=7\n        with self.assertRaisesRegex(ValueError,"tenant reference"): validate_event(event)\n        event=deepcopy(EVENTS[0]);event["payload"]["resulting_state_version"]=True\n        with self.assertRaisesRegex(ValueError,"advance exactly once"): validate_event(event)\n        event=deepcopy(EVENTS[0]);event["occurred_at"]="2026-12-24T12:00:00"\n        with self.assertRaisesRegex(ValueError,"timezone"): validate_event(event)\n\n    def test_policy_evidence_and_idempotency_are_required(self):
        event=deepcopy(EVENTS[0]);event["payload"]["idempotency_key"]="short"
        with self.assertRaisesRegex(ValueError,"too short"): validate_event(event)
        event=deepcopy(EVENTS[0]);event["payload"]["evidence_refs"]=[]
        with self.assertRaisesRegex(ValueError,"policy, reason and evidence"): validate_event(event)


if __name__=="__main__": unittest.main()
