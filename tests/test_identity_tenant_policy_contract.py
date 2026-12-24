"""Conformance tests for identity, tenant isolation and policy-decision contracts.

This is a standard-library contract test harness, not a production identity
provider, token verifier, policy engine or approval service.
"""
from copy import deepcopy
from datetime import datetime
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "contracts" / "schemas" / "identity-policy-v1.message.schema.json"
FIXTURE_PATH = ROOT / "contracts" / "fixtures" / "identity-policy-v1.valid-messages.json"
SCHEMA = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
FIXTURES = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
MESSAGES = {item["message_type"]: item for item in FIXTURES["messages"]}
EXPECTED_AUDIENCE = FIXTURES["expected_audience"]
DIGEST = re.compile(r"^sha256:[a-f0-9]{64}$")
HIGH_RISK = {"high", "critical"}
SECRET_KEYS = {"password", "access_token", "refresh_token", "api_secret", "private_key", "client_secret"}


def as_datetime(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def validate_actor_context(context, expected_audience, now):
    if context.get("session_status") != "active":
        raise ValueError("session is not active")
    if context.get("audience") != expected_audience:
        raise ValueError("token audience mismatch")
    if as_datetime(context["issued_at"]) > now or as_datetime(context["expires_at"]) <= now:
        raise ValueError("session is not currently valid")
    if not context.get("tenant_ref") or not context.get("workspace_ref") or not context.get("actor_ref"):
        raise ValueError("trusted tenant/workspace/actor context is incomplete")


def authorize(request, decision, actor_context, expected_audience, now, consumed_nonces=()):
    validate_actor_context(actor_context, expected_audience, now)
    payload = request["payload"]
    result = decision["payload"]
    for field in ("actor_ref", "tenant_ref", "workspace_ref"):
        if payload[field] != actor_context[field]:
            raise ValueError("request does not match trusted actor scope")
    if payload["risk_class"] in HIGH_RISK and not (
        actor_context.get("mfa_satisfied") is True
        and actor_context.get("assurance_level") == "high"
    ):
        raise ValueError("high-risk action requires high-assurance MFA")
    if not DIGEST.fullmatch(payload.get("parameter_digest", "")):
        raise ValueError("request parameter digest is invalid")
    bindings = {
        "actor_ref": "actor_ref",
        "tenant_ref": "tenant_ref",
        "workspace_ref": "workspace_ref",
        "action": "action",
        "resource_ref": "resource_ref",
        "environment": "environment",
        "parameter_digest": "parameter_digest",
    }
    for request_field, decision_field in bindings.items():
        if payload[request_field] != result[decision_field]:
            raise ValueError("policy decision does not bind exact request")
    if result["outcome"] != "PERMIT":
        raise ValueError("policy decision does not permit the action")
    if as_datetime(result["issued_at"]) > now or as_datetime(result["expires_at"]) <= now:
        raise ValueError("policy permit is not currently valid")
    if result["nonce"] in consumed_nonces:
        raise ValueError("policy decision nonce has already been consumed")
    return True


def validate_approval(approval, requester_ref, now):
    payload = approval["payload"]
    if payload["requester_ref"] != requester_ref:
        raise ValueError("approval requester mismatch")
    if payload["approver_ref"] == payload["requester_ref"]:
        raise ValueError("self-approval is prohibited")
    if payload["outcome"] != "APPROVED":
        raise ValueError("approval was not granted")
    if as_datetime(payload["expires_at"]) <= now or as_datetime(payload["issued_at"]) > now:
        raise ValueError("approval is not currently valid")


def validate_audit_event(event):
    payload = event["payload"]
    if payload.get("redacted") is not True:
        raise ValueError("audit event must be redacted")
    def inspect(value):
        if isinstance(value, dict):
            for key, child in value.items():
                if key.lower() in SECRET_KEYS:
                    raise ValueError("secret material must not appear in audit events")
                inspect(child)
        elif isinstance(value, list):
            for child in value:
                inspect(child)
    inspect(payload)


class IdentityTenantPolicyContractTests(unittest.TestCase):
    def test_schema_contains_five_message_definitions(self):
        expected = {"actor_context", "authorization_request", "policy_decision", "approval_record", "security_audit_event"}
        self.assertTrue(expected.issubset(SCHEMA["$defs"]))

    def test_all_internal_schema_references_resolve(self):
        def walk(value):
            if isinstance(value, dict):
                if "$ref" in value and value["$ref"].startswith("#/$defs/"):
                    definition = value["$ref"].split("/", 2)[2]
                    self.assertIn(definition, SCHEMA["$defs"])
                for child in value.values():
                    walk(child)
            elif isinstance(value, list):
                for child in value:
                    walk(child)
        walk(SCHEMA)

    def test_five_fixture_message_families_are_present(self):
        self.assertEqual(set(MESSAGES), {"AuthenticatedActorContext", "AuthorizationRequest", "PolicyDecision", "ApprovalRecord", "SecurityAuditEvent"})

    def test_valid_high_assurance_paper_request_is_permitted(self):
        actor = MESSAGES["AuthenticatedActorContext"]["payload"]
        request = MESSAGES["AuthorizationRequest"]
        decision = MESSAGES["PolicyDecision"]
        now = as_datetime("2026-12-24T08:10:30Z")
        self.assertTrue(authorize(request, decision, actor, EXPECTED_AUDIENCE, now))

    def test_expired_revoked_or_wrong_audience_sessions_are_rejected(self):
        actor = deepcopy(MESSAGES["AuthenticatedActorContext"]["payload"])
        now = as_datetime("2026-12-24T08:10:30Z")
        actor["expires_at"] = "2026-12-24T08:10:00Z"
        with self.assertRaisesRegex(ValueError, "not currently valid"):
            validate_actor_context(actor, EXPECTED_AUDIENCE, now)
        actor = deepcopy(MESSAGES["AuthenticatedActorContext"]["payload"])
        actor["session_status"] = "revoked"
        with self.assertRaisesRegex(ValueError, "not active"):
            validate_actor_context(actor, EXPECTED_AUDIENCE, now)
        actor = deepcopy(MESSAGES["AuthenticatedActorContext"]["payload"])
        with self.assertRaisesRegex(ValueError, "audience"):
            validate_actor_context(actor, "different-service", now)

    def test_caller_supplied_tenant_or_workspace_cannot_override_context(self):
        actor = MESSAGES["AuthenticatedActorContext"]["payload"]
        for field in ("tenant_ref", "workspace_ref", "actor_ref"):
            request = deepcopy(MESSAGES["AuthorizationRequest"])
            request["payload"][field] = "spoofed-scope"
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "trusted actor scope"):
                authorize(request, MESSAGES["PolicyDecision"], actor, EXPECTED_AUDIENCE, as_datetime("2026-12-24T08:10:30Z"))

    def test_high_risk_action_requires_mfa_and_high_assurance(self):
        actor = deepcopy(MESSAGES["AuthenticatedActorContext"]["payload"])
        actor["mfa_satisfied"] = False
        with self.assertRaisesRegex(ValueError, "MFA"):
            authorize(MESSAGES["AuthorizationRequest"], MESSAGES["PolicyDecision"], actor, EXPECTED_AUDIENCE, as_datetime("2026-12-24T08:10:30Z"))
        actor["mfa_satisfied"] = True
        actor["assurance_level"] = "substantial"
        with self.assertRaisesRegex(ValueError, "MFA"):
            authorize(MESSAGES["AuthorizationRequest"], MESSAGES["PolicyDecision"], actor, EXPECTED_AUDIENCE, as_datetime("2026-12-24T08:10:30Z"))

    def test_policy_permit_must_bind_action_resource_environment_and_digest(self):
        actor = MESSAGES["AuthenticatedActorContext"]["payload"]
        now = as_datetime("2026-12-24T08:10:30Z")
        for field, value in (("action", "mac.role.assign"), ("resource_ref", "other-resource"), ("environment", "production"), ("parameter_digest", "sha256:" + "b" * 64)):
            decision = deepcopy(MESSAGES["PolicyDecision"])
            decision["payload"][field] = value
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "exact request"):
                authorize(MESSAGES["AuthorizationRequest"], decision, actor, EXPECTED_AUDIENCE, now)

    def test_deny_challenge_review_expiry_and_replay_never_permit(self):
        actor = MESSAGES["AuthenticatedActorContext"]["payload"]
        request = MESSAGES["AuthorizationRequest"]
        now = as_datetime("2026-12-24T08:10:30Z")
        decision = deepcopy(MESSAGES["PolicyDecision"])
        decision["payload"]["outcome"] = "DENY"
        with self.assertRaisesRegex(ValueError, "does not permit"):
            authorize(request, decision, actor, EXPECTED_AUDIENCE, now)
        decision = deepcopy(MESSAGES["PolicyDecision"])
        decision["payload"]["expires_at"] = "2026-12-24T08:10:20Z"
        with self.assertRaisesRegex(ValueError, "not currently valid"):
            authorize(request, decision, actor, EXPECTED_AUDIENCE, now)
        decision = deepcopy(MESSAGES["PolicyDecision"])
        with self.assertRaisesRegex(ValueError, "already been consumed"):
            authorize(request, decision, actor, EXPECTED_AUDIENCE, now, {"nonce-001"})

    def test_requester_cannot_approve_own_high_risk_action(self):
        approval = deepcopy(MESSAGES["ApprovalRecord"])
        approval["payload"]["approver_ref"] = approval["payload"]["requester_ref"]
        with self.assertRaisesRegex(ValueError, "self-approval"):
            validate_approval(approval, "actor-001", as_datetime("2026-12-24T08:10:30Z"))

    def test_approval_is_bound_to_requester_and_expiry(self):
        approval = MESSAGES["ApprovalRecord"]
        with self.assertRaisesRegex(ValueError, "requester mismatch"):
            validate_approval(approval, "different-requester", as_datetime("2026-12-24T08:10:30Z"))
        with self.assertRaisesRegex(ValueError, "not currently valid"):
            validate_approval(approval, "actor-001", as_datetime("2026-12-24T08:16:00Z"))

    def test_audit_events_are_redacted_and_reject_secret_material(self):
        event = deepcopy(MESSAGES["SecurityAuditEvent"])
        validate_audit_event(event)
        event["payload"]["access_token"] = "do-not-log"
        with self.assertRaisesRegex(ValueError, "secret material"):
            validate_audit_event(event)
        event = deepcopy(MESSAGES["SecurityAuditEvent"])
        event["payload"]["redacted"] = False
        with self.assertRaisesRegex(ValueError, "must be redacted"):
            validate_audit_event(event)


if __name__ == "__main__":
    unittest.main()
