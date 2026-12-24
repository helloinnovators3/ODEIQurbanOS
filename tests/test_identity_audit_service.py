"""Tests for audited authorization service boundary."""
from datetime import datetime, timezone
import unittest

from src.odeiqurbanos.identity.audit import InMemoryAuditSink
from src.odeiqurbanos.identity.policy import InMemoryNonceStore
from src.odeiqurbanos.identity.service import authorize_with_audit
from tests.test_identity_policy_runtime import actor, messages

NOW = datetime(2026, 12, 24, 14, 0, tzinfo=timezone.utc)


class BrokenSink:
    def append(self, event):
        raise OSError("audit storage unavailable")


class IdentityAuditServiceTests(unittest.TestCase):
    def setUp(self):
        self.request, self.decision = messages()
        self.context = actor()
        self.nonces = InMemoryNonceStore()
        self.sink = InMemoryAuditSink()

    def authorize(self, sink=None, event_id="audit-event-1"):
        return authorize_with_audit(
            self.request, self.decision, self.context,
            expected_audience="odeiqurbanos-api", now=NOW,
            nonce_store=self.nonces, audit_sink=sink or self.sink,
            event_id=event_id,
        )

    def test_permit_is_returned_only_after_audit_event_is_appended(self):
        self.assertTrue(self.authorize())
        self.assertEqual(len(self.sink.events), 1)
        self.assertEqual(self.sink.events[0].outcome, "PERMIT")
        self.assertTrue(self.sink.events[0].request_digest.startswith("sha256:"))

    def test_audit_storage_failure_prevents_permit_return(self):
        with self.assertRaisesRegex(OSError, "audit storage unavailable"):
            self.authorize(BrokenSink())

    def test_policy_denial_is_audited_and_re_raised(self):
        self.decision["payload"]["outcome"] = "DENY"
        with self.assertRaisesRegex(ValueError, "does not permit"):
            self.authorize()
        self.assertEqual(len(self.sink.events), 1)
        self.assertEqual(self.sink.events[0].outcome, "DENY")

    def test_duplicate_audit_event_id_is_rejected(self):
        self.authorize()
        with self.assertRaisesRegex(ValueError, "already been consumed"):
            self.authorize(event_id="audit-event-2")


    def test_revoked_session_is_denied_and_audited_before_policy_permit(self):
        from datetime import timedelta
        from tempfile import TemporaryDirectory
        from pathlib import Path
        from src.odeiqurbanos.identity.sqlite_session_revocation import SQLiteSessionRevocationStore

        with TemporaryDirectory() as directory:
            store = SQLiteSessionRevocationStore(Path(directory) / "revocations.db")
            store.revoke(
                "session-a", tenant_ref=self.context["tenant_ref"],
                workspace_ref=self.context["workspace_ref"], revoked_at=NOW,
                expires_at=NOW + timedelta(hours=1), reason_code="USER_LOGOUT",
            )
            with self.assertRaisesRegex(ValueError, "session has been revoked"):
                authorize_with_audit(
                    self.request, self.decision, self.context,
                    expected_audience="odeiqurbanos-api", now=NOW,
                    nonce_store=self.nonces, audit_sink=self.sink,
                    event_id="revoked-session-event",
                    session_revocation_store=store, session_id="session-a",
                )
        self.assertEqual(len(self.sink.events), 1)
        self.assertEqual(self.sink.events[0].outcome, "DENY")
        self.assertEqual(self.nonces._seen, set())

    def test_active_session_passes_revocation_gate(self):
        from tempfile import TemporaryDirectory
        from pathlib import Path
        from src.odeiqurbanos.identity.sqlite_session_revocation import SQLiteSessionRevocationStore

        with TemporaryDirectory() as directory:
            store = SQLiteSessionRevocationStore(Path(directory) / "revocations.db")
            self.assertTrue(authorize_with_audit(
                self.request, self.decision, self.context,
                expected_audience="odeiqurbanos-api", now=NOW,
                nonce_store=self.nonces, audit_sink=self.sink,
                event_id="active-session-event",
                session_revocation_store=store, session_id="session-a",
            ))
        self.assertEqual(self.sink.events[0].outcome, "PERMIT")

    def test_revocation_store_failure_fails_closed_and_is_audited(self):
        class BrokenRevocationStore:
            def is_revoked(self, *args, **kwargs):
                raise OSError("revocation storage unavailable")

        with self.assertRaisesRegex(OSError, "revocation storage unavailable"):
            authorize_with_audit(
                self.request, self.decision, self.context,
                expected_audience="odeiqurbanos-api", now=NOW,
                nonce_store=self.nonces, audit_sink=self.sink,
                event_id="revocation-store-failure",
                session_revocation_store=BrokenRevocationStore(), session_id="session-a",
            )
        self.assertEqual(self.sink.events[0].outcome, "DENY")
        self.assertEqual(self.nonces._seen, set())

    def test_revocation_integration_requires_both_arguments(self):
        with self.assertRaisesRegex(ValueError, "supplied together"):
            authorize_with_audit(
                self.request, self.decision, self.context,
                expected_audience="odeiqurbanos-api", now=NOW,
                nonce_store=self.nonces, audit_sink=self.sink,
                event_id="incomplete-revocation-integration",
                session_id="session-a",
            )
        self.assertEqual(self.sink.events[0].outcome, "DENY")


if __name__ == "__main__":
    unittest.main()
