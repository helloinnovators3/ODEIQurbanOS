"""Tests for durable, scoped SQLite identity-session revocation."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import sqlite3
import tempfile
import unittest
from pathlib import Path

from src.odeiqurbanos.identity.sqlite_session_revocation import SQLiteSessionRevocationStore


class SQLiteSessionRevocationStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "revocations.db"
        self.store = SQLiteSessionRevocationStore(self.path)
        self.now = datetime.now(timezone.utc)
        self.expiry = self.now + timedelta(hours=1)
        self.scope = {
            "tenant_ref": "tenant-a", "workspace_ref": "workspace-a",
            "revoked_at": self.now, "expires_at": self.expiry,
            "reason_code": "USER_LOGOUT",
        }

    def tearDown(self):
        self.temp.cleanup()

    def revoke(self, session_id="session-secret", **overrides):
        return self.store.revoke(session_id, **(self.scope | overrides))

    def test_restart_safe_revocation_and_exact_replay(self):
        self.assertTrue(self.revoke())
        reopened = SQLiteSessionRevocationStore(self.path)
        self.assertTrue(reopened.is_revoked(
            "session-secret", tenant_ref="tenant-a", workspace_ref="workspace-a",
            now=self.now + timedelta(seconds=1),
        ))
        self.assertFalse(reopened.revoke("session-secret", **self.scope))

    def test_revocation_is_scoped_to_tenant_and_workspace(self):
        self.revoke()
        args = {"session_id": "session-secret", "now": self.now + timedelta(seconds=1)}
        self.assertFalse(self.store.is_revoked(
            **args, tenant_ref="tenant-b", workspace_ref="workspace-a"
        ))
        self.assertFalse(self.store.is_revoked(
            **args, tenant_ref="tenant-a", workspace_ref="workspace-b"
        ))
        self.assertTrue(self.store.is_revoked(
            **args, tenant_ref="tenant-a", workspace_ref="workspace-a"
        ))

    def test_changed_replay_evidence_is_rejected(self):
        self.revoke()
        with self.assertRaisesRegex(ValueError, "conflicts"):
            self.revoke(reason_code="ADMIN_REVOKE")

    def test_concurrent_connections_record_one_revocation(self):
        def revoke(_):
            return SQLiteSessionRevocationStore(self.path).revoke(
                "shared-session", **self.scope
            )
        with ThreadPoolExecutor(max_workers=8) as pool:
            results = list(pool.map(revoke, range(16)))
        self.assertEqual(results.count(True), 1)
        self.assertEqual(results.count(False), 15)

    def test_only_session_digest_is_stored(self):
        self.revoke("sensitive-session-id")
        with sqlite3.connect(self.path) as connection:
            row = connection.execute(
                "SELECT session_digest FROM revoked_identity_sessions"
            ).fetchone()
        self.assertNotIn("sensitive-session-id", row[0])
        self.assertEqual(len(row[0]), 64)

    def test_revocation_effective_window(self):
        future = self.now + timedelta(minutes=5)
        self.store.revoke(
            "future-session", tenant_ref="tenant-a", workspace_ref="workspace-a",
            revoked_at=future, expires_at=future + timedelta(hours=1),
            reason_code="SCHEDULED",
        )
        self.assertFalse(self.store.is_revoked(
            "future-session", tenant_ref="tenant-a", workspace_ref="workspace-a",
            now=self.now,
        ))
        self.assertTrue(self.store.is_revoked(
            "future-session", tenant_ref="tenant-a", workspace_ref="workspace-a",
            now=future,
        ))

    def test_expired_marker_cleanup(self):
        old = self.now - timedelta(hours=2)
        self.store.revoke(
            "old-session", tenant_ref="tenant-a", workspace_ref="workspace-a",
            revoked_at=old, expires_at=self.now - timedelta(hours=1),
            reason_code="EXPIRED",
        )
        self.revoke("current-session")
        self.assertEqual(self.store.prune_expired(now=self.now), 1)
        self.assertTrue(self.store.is_revoked(
            "current-session", tenant_ref="tenant-a", workspace_ref="workspace-a",
            now=self.now,
        ))

    def test_invalid_inputs_and_file_backed_requirement(self):
        with self.assertRaisesRegex(ValueError, "file-backed"):
            SQLiteSessionRevocationStore(":memory:")
        with self.assertRaisesRegex(ValueError, "finite and positive"):
            SQLiteSessionRevocationStore(self.path, timeout_seconds=float("inf"))
        with self.assertRaisesRegex(ValueError, "session_id"):
            self.revoke(" ")
        with self.assertRaisesRegex(ValueError, "timezone"):
            self.store.is_revoked(
                "session", tenant_ref="tenant-a", workspace_ref="workspace-a",
                now=datetime.now(),
            )
        with self.assertRaisesRegex(ValueError, "later"):
            self.store.revoke(
                "bad-expiry", tenant_ref="tenant-a", workspace_ref="workspace-a",
                revoked_at=self.now, expires_at=self.now, reason_code="INVALID",
            )


if __name__ == "__main__":
    unittest.main()
