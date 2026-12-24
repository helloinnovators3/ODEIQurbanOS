"""Tests for the OQ-01 in-memory tenant/workspace lifecycle registry."""
from copy import deepcopy
import unittest

from src.odeiqurbanos.tenancy.lifecycle import (
    InMemoryTenantWorkspaceRegistry, apply_lifecycle_event,
)


def event(target_type="tenant", action="TENANT_ACTIVATED", before="pending",
          after="active", target="tenant-a", workspace=None, version=0,
          key="lifecycle-idempotency-0001"):
    return {
        "schema_version": "1.0.0",
        "message_type": "TenantWorkspaceLifecycleEvent",
        "message_id": "event-001",
        "occurred_at": "2026-12-24T15:00:00+00:00",
        "correlation_id": "correlation-001",
        "tenant_ref": "tenant-a",
        "workspace_ref": workspace,
        "actor_ref": "operator-a",
        "environment": "test",
        "payload": {
            "target_type": target_type, "target_ref": target, "action": action,
            "before_status": before, "after_status": after,
            "expected_state_version": version, "resulting_state_version": version + 1,
            "idempotency_key": key, "policy_decision_ref": "policy-decision-001",
            "approval_ref": None, "reason": "Validated lifecycle transition",
            "evidence_refs": ["evidence-001"],
        },
    }


class TenantWorkspaceRegistryTests(unittest.TestCase):
    def setUp(self):
        self.registry = InMemoryTenantWorkspaceRegistry()
        self.registry.seed_tenant("tenant-a")

    def apply_event(self, message, **kwargs):
        return apply_lifecycle_event(
            message, trusted_tenant_ref="tenant-a",
            trusted_workspace_ref=kwargs.get("trusted_workspace_ref"),
            authorize=kwargs.get("authorize", lambda _: True),
            approval_valid=kwargs.get("approval_valid", lambda *_: True),
            audit=kwargs.get("audit", lambda _: None), registry=self.registry,
        )

    def activate_tenant(self):
        return self.apply_event(event())

    def test_tenant_activation_and_exact_replay(self):
        first = self.activate_tenant()
        replay = self.activate_tenant()
        self.assertEqual(first.record.status, "active")
        self.assertEqual(first.record.version, 1)
        self.assertTrue(replay.replayed)

    def test_changed_payload_cannot_reuse_idempotency_key(self):
        self.activate_tenant()
        changed = event()
        changed["payload"]["reason"] = "Changed event reason"
        with self.assertRaisesRegex(ValueError, "reused with changed"):
            self.apply_event(changed)

    def test_stale_version_is_rejected(self):
        self.activate_tenant()
        stale = event(key="lifecycle-idempotency-0002")
        with self.assertRaisesRegex(ValueError, "version or status conflict"):
            self.apply_event(stale)

    def test_policy_and_audit_fail_closed(self):
        with self.assertRaisesRegex(PermissionError, "current policy"):
            self.apply_event(event(), authorize=lambda _: "allow")
        with self.assertRaisesRegex(RuntimeError, "audit unavailable"):
            self.apply_event(event(), audit=lambda _: (_ for _ in ()).throw(RuntimeError("audit unavailable")))
        self.assertEqual(self.registry.records[("tenant", "tenant-a", "tenant-a")].status, "pending")

    def test_workspace_requires_active_tenant_and_exact_scope(self):
        self.registry.seed_workspace("tenant-a", "workspace-a")
        workspace_event = event("workspace", "WORKSPACE_ACTIVATED", "draft", "active",
                                "workspace-a", "workspace-a")
        with self.assertRaisesRegex(PermissionError, "active tenant"):
            self.apply_event(workspace_event, trusted_workspace_ref="workspace-a")
        self.activate_tenant()
        result = self.apply_event(workspace_event, trusted_workspace_ref="workspace-a")
        self.assertEqual(result.record.status, "active")

    def test_workspace_scope_mismatch_is_rejected(self):
        self.registry.seed_workspace("tenant-a", "workspace-a")
        message = event("workspace", "WORKSPACE_ACTIVATED", "draft", "active",
                        "workspace-a", "workspace-a")
        with self.assertRaisesRegex(PermissionError, "trusted workspace"):
            self.apply_event(message, trusted_workspace_ref="workspace-b")

    def test_sensitive_transition_requires_independent_approval(self):
        self.activate_tenant()
        message = event("tenant", "TENANT_SUSPENDED", "active", "suspended",
                        "tenant-a", version=1, key="lifecycle-idempotency-0002")
        message["payload"]["approval_ref"] = "approval-001"
        with self.assertRaisesRegex(PermissionError, "approval is invalid"):
            self.apply_event(message, approval_valid=lambda *_: False)

    def test_tenant_cannot_close_with_unarchived_workspaces(self):
        self.activate_tenant()
        self.registry.seed_workspace("tenant-a", "workspace-a")
        message = event("tenant", "TENANT_CLOSED", "active", "closed",
                        "tenant-a", version=1, key="lifecycle-idempotency-0002")
        message["payload"]["approval_ref"] = "approval-001"
        with self.assertRaisesRegex(ValueError, "all workspaces"):
            self.apply_event(message)

    def test_unhashable_enum_and_environment_values_fail_closed(self):
        message = event()
        message["payload"]["action"] = []
        with self.assertRaisesRegex(ValueError, "transition fields"):
            self.apply_event(message)
        message = event()
        message["environment"] = []
        with self.assertRaisesRegex(ValueError, "unsupported environment"):
            self.apply_event(message)

    def test_invalid_timestamp_and_version_types_fail_closed(self):
        message = event()
        message["occurred_at"] = "2026-12-24T15:00:00"
        with self.assertRaisesRegex(ValueError, "timezone-aware"):
            self.apply_event(message)
        message = event()
        message["payload"]["resulting_state_version"] = True
        with self.assertRaisesRegex(ValueError, "advance exactly once"):
            self.apply_event(message)


if __name__ == "__main__":
    unittest.main()
