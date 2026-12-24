"""Durable scoped SQLite identity-session revocation markers."""
from __future__ import annotations
from contextlib import closing
from datetime import datetime, timezone
import hashlib
import math
from pathlib import Path
import sqlite3


class SQLiteSessionRevocationStore:
    """Persist hashed session revocations; this is not an authenticator."""

    def __init__(self, database_path: str | Path, *, timeout_seconds: float = 10.0):
        if str(database_path) == ":memory:":
            raise ValueError("session revocation store requires a file-backed database")
        if (isinstance(timeout_seconds, bool) or not isinstance(timeout_seconds, (int, float))
                or not math.isfinite(timeout_seconds) or timeout_seconds <= 0):
            raise ValueError("timeout_seconds must be finite and positive")
        self.database_path = str(database_path)
        self.timeout_seconds = float(timeout_seconds)
        self._initialize()

    def _connect(self):
        connection = sqlite3.connect(self.database_path, timeout=self.timeout_seconds, isolation_level=None)
        connection.execute(f"PRAGMA busy_timeout = {int(self.timeout_seconds * 1000)}")
        connection.execute("PRAGMA synchronous = FULL")
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def _initialize(self):
        with closing(self._connect()) as connection:
            connection.execute("PRAGMA journal_mode = WAL")
            connection.execute("""
                CREATE TABLE IF NOT EXISTS revoked_identity_sessions (
                    session_digest TEXT NOT NULL,
                    tenant_ref TEXT NOT NULL,
                    workspace_ref TEXT NOT NULL,
                    revoked_at TEXT NOT NULL,
                    expires_at TEXT NOT NULL,
                    reason_code TEXT NOT NULL,
                    PRIMARY KEY (session_digest, tenant_ref, workspace_ref)
                )
            """)
            connection.execute("""
                CREATE INDEX IF NOT EXISTS revoked_identity_sessions_expiry
                ON revoked_identity_sessions (expires_at)
            """)

    @staticmethod
    def _timestamp(value: datetime, field: str) -> str:
        if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
            raise ValueError(f"{field} must include a timezone")
        return value.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")

    @staticmethod
    def _required(value: str, field: str, maximum: int = 512) -> str:
        if not isinstance(value, str) or not value.strip() or len(value) > maximum:
            raise ValueError(f"{field} must be a non-empty string of at most {maximum} characters")
        return value

    def revoke(self, session_id: str, *, tenant_ref: str, workspace_ref: str,
               revoked_at: datetime, expires_at: datetime, reason_code: str) -> bool:
        """Return True for a new revocation, False for exact replay."""
        session_id = self._required(session_id, "session_id")
        tenant_ref = self._required(tenant_ref, "tenant_ref")
        workspace_ref = self._required(workspace_ref, "workspace_ref")
        reason_code = self._required(reason_code, "reason_code", 128)
        revoked = self._timestamp(revoked_at, "revoked_at")
        expires = self._timestamp(expires_at, "expires_at")
        if expires <= revoked:
            raise ValueError("expires_at must be later than revoked_at")
        digest = hashlib.sha256(session_id.encode("utf-8")).hexdigest()
        with closing(self._connect()) as connection:
            connection.execute("BEGIN IMMEDIATE")
            try:
                cursor = connection.execute(
                    """INSERT OR IGNORE INTO revoked_identity_sessions
                    (session_digest, tenant_ref, workspace_ref, revoked_at, expires_at, reason_code)
                    VALUES (?, ?, ?, ?, ?, ?)""",
                    (digest, tenant_ref, workspace_ref, revoked, expires, reason_code),
                )
                if cursor.rowcount == 1:
                    connection.execute("COMMIT")
                    return True
                existing = connection.execute(
                    """SELECT revoked_at, expires_at, reason_code
                    FROM revoked_identity_sessions
                    WHERE session_digest = ? AND tenant_ref = ? AND workspace_ref = ?""",
                    (digest, tenant_ref, workspace_ref),
                ).fetchone()
                if existing != (revoked, expires, reason_code):
                    raise ValueError("session revocation replay conflicts with original evidence")
                connection.execute("COMMIT")
                return False
            except Exception:
                if connection.in_transaction:
                    connection.execute("ROLLBACK")
                raise

    def is_revoked(self, session_id: str, *, tenant_ref: str, workspace_ref: str,
                   now: datetime) -> bool:
        """Check the exact tenant/workspace session scope at a trusted instant."""
        session_id = self._required(session_id, "session_id")
        tenant_ref = self._required(tenant_ref, "tenant_ref")
        workspace_ref = self._required(workspace_ref, "workspace_ref")
        instant = self._timestamp(now, "now")
        digest = hashlib.sha256(session_id.encode("utf-8")).hexdigest()
        with closing(self._connect()) as connection:
            row = connection.execute(
                """SELECT 1 FROM revoked_identity_sessions
                WHERE session_digest = ? AND tenant_ref = ? AND workspace_ref = ?
                  AND revoked_at <= ? AND expires_at > ?""",
                (digest, tenant_ref, workspace_ref, instant, instant),
            ).fetchone()
        return row is not None

    def prune_expired(self, *, now: datetime) -> int:
        instant = self._timestamp(now, "now")
        with closing(self._connect()) as connection:
            connection.execute("BEGIN IMMEDIATE")
            try:
                cursor = connection.execute(
                    "DELETE FROM revoked_identity_sessions WHERE expires_at <= ?", (instant,)
                )
                removed = cursor.rowcount
                connection.execute("COMMIT")
                return removed
            except Exception:
                if connection.in_transaction:
                    connection.execute("ROLLBACK")
                raise
