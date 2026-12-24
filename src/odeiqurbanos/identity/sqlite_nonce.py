"""File-backed SQLite nonce consumption for authorization decisions.

The store makes nonce consumption atomic across processes sharing one SQLite
file. It stores only a SHA-256 digest of each nonce. It is not a substitute for
trusted identity, signed policy decisions, durable session revocation or an
independently protected audit trail.
"""
from __future__ import annotations

from contextlib import closing
from datetime import datetime, timezone
import hashlib
import math
from pathlib import Path
import sqlite3


class SQLiteNonceStore:
    """Atomically consume each policy-decision nonce once."""

    def __init__(self, database_path: str | Path, *, timeout_seconds: float = 10.0):
        if str(database_path) == ":memory:":
            raise ValueError("authorization nonce store requires a file-backed database")
        if (isinstance(timeout_seconds, bool) or not isinstance(timeout_seconds, (int, float))
                or not math.isfinite(timeout_seconds) or timeout_seconds <= 0):
            raise ValueError("timeout_seconds must be finite and positive")
        self.database_path = str(database_path)
        self.timeout_seconds = float(timeout_seconds)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(
            self.database_path, timeout=self.timeout_seconds, isolation_level=None
        )
        connection.execute(f"PRAGMA busy_timeout = {int(self.timeout_seconds * 1000)}")
        connection.execute("PRAGMA synchronous = FULL")
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def _initialize(self) -> None:
        with closing(self._connect()) as connection:
            connection.execute("PRAGMA journal_mode = WAL")
            connection.execute("""
                CREATE TABLE IF NOT EXISTS consumed_authorization_nonces (
                    nonce_digest TEXT PRIMARY KEY,
                    expires_at TEXT NOT NULL
                )
            """)
            connection.execute("""
                CREATE INDEX IF NOT EXISTS consumed_authorization_nonces_expiry
                ON consumed_authorization_nonces (expires_at)
            """)

    @staticmethod
    def _utc_timestamp(value: datetime, field: str) -> str:
        if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
            raise ValueError(f"{field} must include a timezone")
        return value.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")

    def consume_once(self, nonce: str, expires_at: datetime) -> bool:
        """Return False for a nonce already consumed; propagate storage failures."""
        if not isinstance(nonce, str) or not nonce.strip():
            raise ValueError("nonce must be a non-empty string")
        expiry = self._utc_timestamp(expires_at, "expires_at")
        digest = hashlib.sha256(nonce.encode("utf-8")).hexdigest()
        with closing(self._connect()) as connection:
            connection.execute("BEGIN IMMEDIATE")
            try:
                connection.execute(
                    """INSERT INTO consumed_authorization_nonces (nonce_digest, expires_at)
                    VALUES (?, ?)""",
                    (digest, expiry),
                )
                connection.execute("COMMIT")
                return True
            except sqlite3.IntegrityError:
                if connection.in_transaction:
                    connection.execute("ROLLBACK")
                return False
            except Exception:
                if connection.in_transaction:
                    connection.execute("ROLLBACK")
                raise

    def prune_expired(self, *, now: datetime) -> int:
        """Remove expired replay markers after callers supply a trusted UTC-aware time."""
        instant = self._utc_timestamp(now, "now")
        with closing(self._connect()) as connection:
            connection.execute("BEGIN IMMEDIATE")
            try:
                cursor = connection.execute(
                    "DELETE FROM consumed_authorization_nonces WHERE expires_at <= ?",
                    (instant,),
                )
                removed = cursor.rowcount
                connection.execute("COMMIT")
                return removed
            except Exception:
                if connection.in_transaction:
                    connection.execute("ROLLBACK")
                raise
