"""Fail-closed conformance checks for MAC-managed demo-data lifecycle commands.

This validates a contract only; it is not a production MAC or data-plane service.
"""
from copy import deepcopy
from pathlib import Path
import json
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = json.loads((ROOT / "contracts/schemas/demo-data-lifecycle-v1.message.schema.json").read_text())
FIXTURES = json.loads((ROOT / "contracts/fixtures/demo-data-lifecycle-v1.valid-messages.json").read_text())
MESSAGES = FIXTURES["messages"]
DESTRUCTIVE = {"RESET", "REMOVE"}


def validate_command(message, trusted_tenant, trusted_workspace, consumed_keys=()):
    if message.get("schema_version") != "1.0.0" or message.get("message_type") != "DemoDataLifecycleCommand":
        raise ValueError("unsupported demo-data command contract")
    if message.get("environment") not in {"development", "test"}:
        raise ValueError("demo data is prohibited outside non-production environments")
    if message.get("tenant_ref") != trusted_tenant or message.get("workspace_ref") != trusted_workspace:
        raise ValueError("command does not match trusted tenant/workspace scope")
    payload = message.get("payload", {})
    if payload.get("synthetic_only") is not True or payload.get("external_side_effects") is not False:
        raise ValueError("demo-data commands must be synthetic-only with no external side effects")
    if payload.get("action") not in {"TURN_ON", "TURN_OFF", "HIDE", "SHOW", "SEED", "RESET", "REMOVE"}:
        raise ValueError("unknown demo-data lifecycle action")
    if not payload.get("policy_decision_ref"):
        raise ValueError("current policy decision is required")
    if len(payload.get("idempotency_key", "")) < 16 or payload["idempotency_key"] in consumed_keys:
        raise ValueError("idempotency key is missing, too short or replayed")
    if payload.get("expected_state_version", -1) < 0:
        raise ValueError("expected state version is invalid")
    if payload["action"] == "SEED" and not payload.get("dataset_ref"):
        raise ValueError("SEED requires a synthetic dataset reference")
    if payload["action"] in DESTRUCTIVE and not payload.get("approval_ref"):
        raise ValueError("RESET and REMOVE require independent approval")
    if len(payload.get("reason", "")) < 8:
        raise ValueError("auditable reason is required")
    return True


class DemoDataLifecycleContractTests(unittest.TestCase):
    def test_schema_declares_all_seven_mac_actions(self):
        actions = SCHEMA["$defs"]["command"]["properties"]["action"]["enum"]
        self.assertEqual(set(actions), {"TURN_ON", "TURN_OFF", "HIDE", "SHOW", "SEED", "RESET", "REMOVE"})

    def test_four_synthetic_lifecycle_examples_are_valid_at_contract_level(self):
        self.assertEqual(len(MESSAGES), 4)
        for message in MESSAGES:
            with self.subTest(action=message["payload"]["action"]):
                self.assertTrue(validate_command(message, "tenant-synthetic-001", "workspace-synthetic-001"))

    def test_production_and_unknown_environments_fail_closed(self):
        for environment in ("production", "paper-simulation", "unknown"):
            message = deepcopy(MESSAGES[0])
            message["environment"] = environment
            with self.subTest(environment=environment), self.assertRaisesRegex(ValueError, "prohibited"):
                validate_command(message, "tenant-synthetic-001", "workspace-synthetic-001")

    def test_tenant_and_workspace_are_taken_from_trusted_context(self):
        for field in ("tenant_ref", "workspace_ref"):
            message = deepcopy(MESSAGES[0])
            message[field] = "attacker-controlled-scope"
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "trusted tenant/workspace"):
                validate_command(message, "tenant-synthetic-001", "workspace-synthetic-001")

    def test_synthetic_only_and_no_external_side_effects_are_mandatory(self):
        for field, value in (("synthetic_only", False), ("external_side_effects", True)):
            message = deepcopy(MESSAGES[0])
            message["payload"][field] = value
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "synthetic-only"):
                validate_command(message, "tenant-synthetic-001", "workspace-synthetic-001")

    def test_seed_requires_dataset_reference(self):
        message = deepcopy(MESSAGES[1])
        message["payload"]["dataset_ref"] = None
        with self.assertRaisesRegex(ValueError, "SEED requires"):
            validate_command(message, "tenant-synthetic-001", "workspace-synthetic-001")

    def test_reset_and_remove_require_independent_approval(self):
        for message in MESSAGES[2:]:
            altered = deepcopy(message)
            altered["payload"]["approval_ref"] = None
            with self.subTest(action=altered["payload"]["action"]), self.assertRaisesRegex(ValueError, "independent approval"):
                validate_command(altered, "tenant-synthetic-001", "workspace-synthetic-001")

    def test_policy_decision_reason_and_state_version_are_required(self):
        for field, value, expected in (("policy_decision_ref", "", "policy decision"), ("reason", "short", "auditable reason"), ("expected_state_version", -1, "state version")):
            message = deepcopy(MESSAGES[0])
            message["payload"][field] = value
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, expected):
                validate_command(message, "tenant-synthetic-001", "workspace-synthetic-001")

    def test_idempotency_replay_is_rejected(self):
        message = MESSAGES[0]
        with self.assertRaisesRegex(ValueError, "replayed"):
            validate_command(message, "tenant-synthetic-001", "workspace-synthetic-001", {message["payload"]["idempotency_key"]})


if __name__ == "__main__":
    unittest.main()
