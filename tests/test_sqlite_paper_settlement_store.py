"""Tests for transactional SQLite paper settlement persistence."""
import tempfile
import unittest
from pathlib import Path

from src.odeiqurbanos.treasury.paper_settlement import create_paper_settlement_instruction
from src.odeiqurbanos.treasury.sqlite_settlement_store import SQLitePaperSettlementStore


class SQLitePaperSettlementStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "settlement.db"
        self.store = SQLitePaperSettlementStore(self.path)
        self.scope = dict(trusted_tenant_ref="tenant-1",
                          trusted_workspace_ref="workspace-1",
                          trusted_account_scope_ref="account-1")
        self.instruction = create_paper_settlement_instruction(
            instruction_ref="settle-1", tenant_ref="tenant-1",
            workspace_ref="workspace-1", account_scope_ref="account-1",
            source_trade_ref="paper-trade-1", amount="120.50", currency="USD",
            settlement_date="2026-12-29", created_at="2026-12-24T10:00:00Z")
        self.store.create(self.instruction, **self.scope, idempotency_key="create-1")

    def tearDown(self):
        self.temp.cleanup()

    def transition(self, action, version, key, **kwargs):
        return self.store.transition(
            "settle-1", **self.scope, action=action,
            event_ref=f"event-{version}-{action.lower()}",
            idempotency_key=key, actor_ref="operator-1",
            reason="synthetic lifecycle test",
            event_at=f"2026-12-24T10:{version:02d}:00Z",
            expected_version=version, **kwargs)

    def approved(self):
        self.transition("VALIDATE", 1, "validate-1")
        self.transition("APPROVE", 2, "approve-1",
                        approver_ref="approver-2", approval_ref="approval-1")

    def test_restart_safe_lifecycle_and_event_projection(self):
        self.approved()
        self.transition("SUBMIT", 3, "submit-1", evidence_refs=["submit-evidence"])
        self.transition("CONFIRM", 4, "confirm-1", evidence_refs=["confirm-evidence"])
        reopened = SQLitePaperSettlementStore(self.path)
        state = reopened.get("settle-1", **self.scope)
        self.assertEqual(state["status"], "SETTLED")
        self.assertEqual(state["version"], 5)
        self.assertEqual(len(state["events"]), 4)
        self.assertEqual(len(reopened.list_events("settle-1", **self.scope)), 4)

    def test_exact_create_and_transition_replay(self):
        first = self.store.get("settle-1", **self.scope)
        replay = self.store.create(self.instruction, **self.scope, idempotency_key="create-1")
        self.assertEqual(first, replay)
        event = self.transition("VALIDATE", 1, "validate-1")
        replayed = self.transition("VALIDATE", 1, "validate-1")
        self.assertEqual(event, replayed)

    def test_changed_payload_reuse_rejected(self):
        changed = dict(self.instruction, amount="121.00")
        with self.assertRaisesRegex(ValueError, "changed instruction"):
            self.store.create(changed, **self.scope, idempotency_key="create-1")
        self.transition("VALIDATE", 1, "validate-1")
        with self.assertRaisesRegex(ValueError, "changed request"):
            self.store.transition(
                "settle-1", **self.scope, action="VALIDATE", event_ref="other",
                idempotency_key="validate-1", actor_ref="operator-1",
                reason="changed", event_at="2026-12-24T10:01:00Z", expected_version=1)

    def test_scope_isolation_and_stale_version(self):
        with self.assertRaises(LookupError):
            self.store.get("settle-1", trusted_tenant_ref="other",
                           trusted_workspace_ref="workspace-1",
                           trusted_account_scope_ref="account-1")
        self.transition("VALIDATE", 1, "validate-1")
        with self.assertRaisesRegex(ValueError, "stale"):
            self.transition("APPROVE", 1, "stale",
                            approver_ref="approver-2", approval_ref="approval-1")

    def test_evidence_and_independent_approval_are_enforced(self):
        self.transition("VALIDATE", 1, "validate-1")
        with self.assertRaises(PermissionError):
            self.transition("APPROVE", 2, "approve-self",
                            approver_ref="operator-1", approval_ref="approval-1")
        with self.assertRaisesRegex(ValueError, "SUBMIT requires"):
            self.store.transition(
                "settle-1", **self.scope, action="APPROVE", event_ref="event-2-approve",
                idempotency_key="approve-1", actor_ref="operator-1",
                reason="test", event_at="2026-12-24T10:02:00Z", expected_version=2,
                approver_ref="approver-2", approval_ref="approval-1")

    def test_file_backed_only_and_bounded_event_listing(self):
        with self.assertRaisesRegex(ValueError, "file-backed"):
            SQLitePaperSettlementStore(":memory:")
        with self.assertRaisesRegex(ValueError, "between 1 and 1000"):
            self.store.list_events("settle-1", **self.scope, limit=0)


if __name__ == "__main__":
    unittest.main()
