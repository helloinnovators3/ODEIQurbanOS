"""Regression tests for durable, atomic SQLite authorization nonce consumption."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import sqlite3
import tempfile
import unittest
from pathlib import Path

from src.odeiqurbanos.identity.sqlite_nonce import SQLiteNonceStore


class SQLiteNonceStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "nonces.db"
        self.store = SQLiteNonceStore(self.path)
        self.expiry = datetime.now(timezone.utc) + timedelta(minutes=5)

    def tearDown(self):
        self.temp.cleanup()

    def test_restart_safe_single_consumption(self):
        self.assertTrue(self.store.consume_once("nonce-1", self.expiry))
        reopened = SQLiteNonceStore(self.path)
        self.assertFalse(reopened.consume_once("nonce-1", self.expiry))
        self.assertTrue(reopened.consume_once("nonce-2", self.expiry))

    def test_concurrent_connections_consume_nonce_once(self):
        def consume(_):
            return SQLiteNonceStore(self.path).consume_once("shared-nonce", self.expiry)
        with ThreadPoolExecutor(max_workers=8) as pool:
            results = list(pool.map(consume, range(16)))
        self.assertEqual(results.count(True), 1)
        self.assertEqual(results.count(False), 15)

    def test_nonce_is_not_stored_in_plaintext(self):
        self.store.consume_once("sensitive-nonce-value", self.expiry)
        with sqlite3.connect(self.path) as connection:
            row = connection.execute(
                "SELECT nonce_digest FROM consumed_authorization_nonces"
            ).fetchone()
        self.assertNotIn("sensitive-nonce-value", row[0])
        self.assertEqual(len(row[0]), 64)

    def test_expired_marker_cleanup(self):
        old_expiry = datetime.now(timezone.utc) - timedelta(seconds=1)
        self.store.consume_once("old-nonce", old_expiry)
        self.store.consume_once("current-nonce", self.expiry)
        removed = self.store.prune_expired(now=datetime.now(timezone.utc))
        self.assertEqual(removed, 1)
        self.assertFalse(self.store.consume_once("current-nonce", self.expiry))

    def test_invalid_inputs_and_file_backed_requirement(self):
        with self.assertRaisesRegex(ValueError, "file-backed"):
            SQLiteNonceStore(":memory:")
        for timeout in (True, 0, -1, float("nan"), float("inf")):
            with self.subTest(timeout=timeout):
                with self.assertRaisesRegex(ValueError, "finite and positive"):
                    SQLiteNonceStore(self.path, timeout_seconds=timeout)
        with self.assertRaisesRegex(ValueError, "non-empty"):
            self.store.consume_once(" ", self.expiry)
        with self.assertRaisesRegex(ValueError, "timezone"):
            self.store.consume_once("naive", datetime.now())

    def test_prune_requires_timezone_aware_time(self):
        with self.assertRaisesRegex(ValueError, "timezone"):
            self.store.prune_expired(now=datetime.now())


if __name__ == "__main__":
    unittest.main()
