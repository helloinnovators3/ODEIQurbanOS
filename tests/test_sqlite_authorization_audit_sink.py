"""Regression tests for the durable SQLite authorization audit sink."""
from datetime import datetime, timezone
import tempfile
import unittest
from pathlib import Path

from src.odeiqurbanos.identity.audit import AuthorizationAuditEvent
from src.odeiqurbanos.identity.sqlite_audit import SQLiteAuditSink


class SQLiteAuditSinkTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "audit.db"
        self.sink = SQLiteAuditSink(self.path)
        self.event = AuthorizationAuditEvent(
            event_id="audit-1", occurred_at=datetime.now(timezone.utc).isoformat(),
            actor_ref="actor-1", tenant_ref="tenant-1", workspace_ref="workspace-1",
            action="paper.order.submit", resource_ref="order-1",
            decision_ref="decision-1", outcome="PERMIT", reason_code="POLICY_ALLOW",
            request_digest="sha256:" + "a" * 64,
        )

    def tearDown(self):
        self.temp.cleanup()

    def test_restart_safe_append_and_scoped_read(self):
        self.sink.append(self.event)
        reopened = SQLiteAuditSink(self.path)
        events = reopened.list_events(trusted_tenant_ref="tenant-1",
                                      trusted_workspace_ref="workspace-1")
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]["event_id"], "audit-1")
        self.assertEqual(events[0]["request_digest"], self.event.request_digest)
        self.assertEqual(reopened.list_events(trusted_tenant_ref="other",
                                              trusted_workspace_ref="workspace-1"), [])

    def test_duplicate_event_id_rejected(self):
        self.sink.append(self.event)
        with self.assertRaises(Exception):
            self.sink.append(self.event)
        self.assertEqual(len(self.sink.list_events(trusted_tenant_ref="tenant-1",
                                                   trusted_workspace_ref="workspace-1")), 1)

    def test_invalid_event_and_outcome_rejected(self):
        with self.assertRaises(TypeError):
            self.sink.append({"event_id": "bad"})
        invalid = AuthorizationAuditEvent(**{**self.event.__dict__, "outcome": "UNKNOWN"})
        with self.assertRaisesRegex(ValueError, "outcome"):
            self.sink.append(invalid)

    def test_file_backed_and_bounded_reads(self):
        with self.assertRaisesRegex(ValueError, "file-backed"):
            SQLiteAuditSink(":memory:")
        with self.assertRaisesRegex(ValueError, "between 1 and 10000"):
            self.sink.list_events(trusted_tenant_ref="tenant-1",
                                  trusted_workspace_ref="workspace-1", limit=0)

    def test_audit_append_is_transactional(self):
        self.sink.append(self.event)
        invalid = AuthorizationAuditEvent(**{**self.event.__dict__, "event_id": ""})
        with self.assertRaisesRegex(ValueError, "non-empty"):
            self.sink.append(invalid)
        self.assertEqual(len(self.sink.list_events(trusted_tenant_ref="tenant-1",
                                                   trusted_workspace_ref="workspace-1")), 1)


if __name__ == "__main__":
    unittest.main()
