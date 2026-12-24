"""File-backed SQLite audit sink for authorization decisions.

This adapter provides durable append operations for a single database file.
It is not tamper-evident against a privileged database operator and does not
replace external immutable retention, access controls or independent monitoring.
"""
from __future__ import annotations

from contextlib import closing
from dataclasses import asdict
import json
import math
from pathlib import Path
import sqlite3
from typing import Any

from .audit import AuthorizationAuditEvent


class SQLiteAuditSink:
    """Persist authorization audit events with duplicate-ID rejection."""

    def __init__(self, database_path: str | Path, *, timeout_seconds: float = 10.0):
        if str(database_path) == ":memory:":
            raise ValueError("authorization audit sink requires a file-backed database")
        if (isinstance(timeout_seconds, bool) or not isinstance(timeout_seconds, (int, float))
                or not math.isfinite(timeout_seconds) or timeout_seconds <= 0):
            raise ValueError("timeout_seconds must be finite and positive")
        self.database_path = str(database_path)
        self.timeout_seconds = float(timeout_seconds)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path, timeout=self.timeout_seconds,
                                     isolation_level=None)
        connection.row_factory = sqlite3.Row
        connection.execute(f"PRAGMA busy_timeout = {int(self.timeout_seconds * 1000)}")
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA synchronous = FULL")
        return connection

    def _initialize(self) -> None:
        with closing(self._connect()) as connection:
            connection.execute("PRAGMA journal_mode = WAL")
            connection.execute("""
                CREATE TABLE IF NOT EXISTS authorization_audit_events (
                    sequence INTEGER PRIMARY KEY AUTOINCREMENT,
                    event_id TEXT NOT NULL UNIQUE,
                    occurred_at TEXT NOT NULL,
                    tenant_ref TEXT NOT NULL,
                    workspace_ref TEXT NOT NULL,
                    outcome TEXT NOT NULL,
                    event_json TEXT NOT NULL
                )
            """)
            connection.execute("""
                CREATE INDEX IF NOT EXISTS authorization_audit_scope_sequence
                ON authorization_audit_events (tenant_ref, workspace_ref, sequence)
            """)

    def append(self, event: AuthorizationAuditEvent) -> None:
        if not isinstance(event, AuthorizationAuditEvent):
            raise TypeError("event must be an AuthorizationAuditEvent")
        payload = asdict(event)
        required = ("event_id", "occurred_at", "actor_ref", "tenant_ref",
                    "workspace_ref", "action", "resource_ref", "outcome",
                    "reason_code", "request_digest")
        if any(not isinstance(payload.get(field), str) or not payload[field].strip()
               for field in required):
            raise ValueError("audit event fields must be non-empty strings")
        if payload["outcome"] not in ("PERMIT", "DENY"):
            raise ValueError("audit outcome must be PERMIT or DENY")
        if payload["decision_ref"] is not None and (
                not isinstance(payload["decision_ref"], str) or not payload["decision_ref"].strip()):
            raise ValueError("decision_ref must be null or a non-empty string")
        encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"),
                             ensure_ascii=False, allow_nan=False)
        with closing(self._connect()) as connection:
            connection.execute("BEGIN IMMEDIATE")
            try:
                connection.execute(
                    """INSERT INTO authorization_audit_events
                    (event_id, occurred_at, tenant_ref, workspace_ref, outcome, event_json)
                    VALUES (?, ?, ?, ?, ?, ?)""",
                    (event.event_id, event.occurred_at, event.tenant_ref,
                     event.workspace_ref, event.outcome, encoded),
                )
                connection.execute("COMMIT")
            except Exception:
                if connection.in_transaction:
                    connection.execute("ROLLBACK")
                raise

    def list_events(self, *, trusted_tenant_ref: str, trusted_workspace_ref: str,
                    limit: int = 1000) -> list[dict[str, Any]]:
        for value, field in ((trusted_tenant_ref, "trusted_tenant_ref"),
                             (trusted_workspace_ref, "trusted_workspace_ref")):
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{field} is required")
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 10000:
            raise ValueError("limit must be an integer between 1 and 10000")
        with closing(self._connect()) as connection:
            rows = connection.execute(
                """SELECT event_json FROM authorization_audit_events
                WHERE tenant_ref=? AND workspace_ref=? ORDER BY sequence LIMIT ?""",
                (trusted_tenant_ref, trusted_workspace_ref, limit),
            ).fetchall()
            return [json.loads(row["event_json"]) for row in rows]
