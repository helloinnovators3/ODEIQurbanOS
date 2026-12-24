"""Conformance checks for the architecture-neutral AI model governance contract.

This validates synthetic lifecycle evidence only. It is not a model registry,
evaluation runtime, policy engine or production approval service.
"""
from copy import deepcopy
from datetime import datetime
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = json.loads((ROOT / "contracts/schemas/ai-model-governance-v1.message.schema.json").read_text(encoding="utf-8"))
FIXTURES = json.loads((ROOT / "contracts/fixtures/ai-model-governance-v1.valid-messages.json").read_text(encoding="utf-8"))
CONTEXT = FIXTURES["authenticated_context"]
MESSAGES = {item["message_type"]: item for item in FIXTURES["messages"]}
DIGEST = re.compile(r"^sha256:[a-f0-9]{64}$")


def validate(message, context, now):
    if message["tenant_ref"] != context["tenant_ref"] or message["workspace_ref"] != context["workspace_ref"]:
        raise ValueError("AI model tenant/workspace scope mismatch")
    if message["environment"] not in {"development", "test", "paper-simulation"}:
        raise ValueError("AI model governance is not permitted in this environment")
    payload = message["payload"]
    kind = message["message_type"]
    if kind == "ModelInventoryRecord":
        if payload["risk_tier"] == "prohibited" or payload["status"] == "approved" and payload["risk_tier"] == "high":
            raise ValueError("model risk tier requires rejection or additional approval controls")
        if "direct_order_submission" not in payload["forbidden_capabilities"] or "risk_override" not in payload["forbidden_capabilities"]:
            raise ValueError("AI model cannot hold execution or risk-override authority")
        if not DIGEST.fullmatch(payload["model_digest"]):
            raise ValueError("model artifact must be digest-bound")
    elif kind == "ModelEvaluation":
        if payload["data_rights_verified"] is not True:
            raise ValueError("model evaluation requires verified data rights")
        if payload["outcome"] == "pass" and any(not item["passed"] for item in payload["metrics"]):
            raise ValueError("failed evaluation metric cannot produce pass")
        if not payload["limitations"]:
            raise ValueError("evaluation limitations must be disclosed")
    elif kind == "ModelApproval":
        if payload["requester_ref"] == payload["approver_ref"]:
            raise ValueError("model requester cannot approve own model")
        if payload["expires_at"] <= now.isoformat().replace("+00:00", "Z"):
            raise ValueError("model approval has expired")
        if payload["decision"] == "approved" and not payload["evaluation_digest"]:
            raise ValueError("approval must bind evaluation evidence")
    elif kind == "ModelMonitoringEvent":
        if datetime.fromisoformat(payload["window_start"].replace("Z", "+00:00")) >= datetime.fromisoformat(payload["window_end"].replace("Z", "+00:00")):
            raise ValueError("monitoring window must be increasing")
        if payload["drift_detected"] or not payload["data_quality_passed"] or payload["policy_violations"] > 0:
            if payload["action"] == "continue":
                raise ValueError("unsafe monitoring state cannot continue")
    elif kind == "ModelIncident":
        if payload["severity"] in {"high", "critical"} and payload["containment"] == "none":
            raise ValueError("high-severity model incident requires containment")
        if payload["status"] == "resolved" and payload["containment"] == "none":
            raise ValueError("incident cannot resolve without containment evidence")
    else:
        raise ValueError("unknown AI model governance message type")


class AIModelGovernanceContractTests(unittest.TestCase):
    def test_schema_defines_all_five_lifecycle_evidence_types(self):
        self.assertEqual(set(MESSAGES), {"ModelInventoryRecord", "ModelEvaluation", "ModelApproval", "ModelMonitoringEvent", "ModelIncident"})
        self.assertTrue({"inventory", "evaluation", "approval", "monitoring", "incident"}.issubset(SCHEMA["$defs"]))

    def test_internal_schema_references_resolve(self):
        def walk(value):
            if isinstance(value, dict):
                if value.get("$ref", "").startswith("#/$defs/"):
                    self.assertIn(value["$ref"].split("/")[-1], SCHEMA["$defs"])
                for child in value.values():
                    walk(child)
            elif isinstance(value, list):
                for child in value:
                    walk(child)
        walk(SCHEMA)

    def test_all_synthetic_lifecycle_fixtures_pass(self):
        now = datetime.fromisoformat("2026-12-24T13:00:00+00:00")
        for item in MESSAGES.values():
            with self.subTest(message_type=item["message_type"]):
                validate(item, CONTEXT, now)

    def test_cross_tenant_and_live_environment_are_rejected(self):
        item = deepcopy(MESSAGES["ModelInventoryRecord"])
        item["tenant_ref"] = "tenant-other"
        with self.assertRaisesRegex(ValueError, "scope mismatch"):
            validate(item, CONTEXT, datetime.fromisoformat("2026-12-24T13:00:00+00:00"))
        item = deepcopy(MESSAGES["ModelInventoryRecord"])
        item["environment"] = "production"
        with self.assertRaisesRegex(ValueError, "environment"):
            validate(item, CONTEXT, datetime.fromisoformat("2026-12-24T13:00:00+00:00"))

    def test_ai_cannot_gain_order_submission_or_risk_override(self):
        for capability in ("direct_order_submission", "risk_override"):
            item = deepcopy(MESSAGES["ModelInventoryRecord"])
            item["payload"]["forbidden_capabilities"].remove(capability)
            with self.subTest(capability=capability), self.assertRaisesRegex(ValueError, "execution or risk-override"):
                validate(item, CONTEXT, datetime.fromisoformat("2026-12-24T13:00:00+00:00"))

    def test_model_must_be_digest_bound(self):
        item = deepcopy(MESSAGES["ModelInventoryRecord"])
        item["payload"]["model_digest"] = "latest"
        with self.assertRaisesRegex(ValueError, "digest-bound"):
            validate(item, CONTEXT, datetime.fromisoformat("2026-12-24T13:00:00+00:00"))

    def test_failed_metrics_and_unverified_data_rights_cannot_pass(self):
        item = deepcopy(MESSAGES["ModelEvaluation"])
        item["payload"]["data_rights_verified"] = False
        with self.assertRaisesRegex(ValueError, "data rights"):
            validate(item, CONTEXT, datetime.fromisoformat("2026-12-24T13:00:00+00:00"))
        item = deepcopy(MESSAGES["ModelEvaluation"])
        item["payload"]["metrics"][0]["passed"] = False
        item["payload"]["outcome"] = "pass"
        with self.assertRaisesRegex(ValueError, "failed evaluation"):
            validate(item, CONTEXT, datetime.fromisoformat("2026-12-24T13:00:00+00:00"))

    def test_self_approval_and_expired_approval_are_rejected(self):
        item = deepcopy(MESSAGES["ModelApproval"])
        item["payload"]["approver_ref"] = item["payload"]["requester_ref"]
        with self.assertRaisesRegex(ValueError, "cannot approve own"):
            validate(item, CONTEXT, datetime.fromisoformat("2026-12-24T13:00:00+00:00"))
        item = deepcopy(MESSAGES["ModelApproval"])
        item["payload"]["expires_at"] = "2026-12-24T12:59:00Z"
        with self.assertRaisesRegex(ValueError, "expired"):
            validate(item, CONTEXT, datetime.fromisoformat("2026-12-24T13:00:00+00:00"))

    def test_drift_and_policy_violation_require_restriction(self):
        for field, value in (("drift_detected", True), ("data_quality_passed", False), ("policy_violations", 1)):
            item = deepcopy(MESSAGES["ModelMonitoringEvent"])
            item["payload"][field] = value
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "cannot continue"):
                validate(item, CONTEXT, datetime.fromisoformat("2026-12-24T13:00:00+00:00"))

    def test_high_severity_incident_requires_containment(self):
        item = deepcopy(MESSAGES["ModelIncident"])
        item["payload"]["severity"] = "critical"
        item["payload"]["containment"] = "none"
        with self.assertRaisesRegex(ValueError, "requires containment"):
            validate(item, CONTEXT, datetime.fromisoformat("2026-12-24T13:00:00+00:00"))


if __name__ == "__main__":
    unittest.main()
