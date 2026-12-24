"""SQLite-backed, tenant-scoped metadata registry for OQ-06 market intelligence.

Stores validated event metadata and provenance references only. It does not
fetch or retain third-party article bodies, grant data rights, or authorize use.
"""
from __future__ import annotations

from contextlib import closing
import hashlib
import json
import math
from pathlib import Path
import sqlite3
from typing import Any

from .events import validate_market_intelligence_event


class MarketIntelligenceConflictError(ValueError):
    """Raised when an event identity is reused with different metadata."""


class SQLiteMarketIntelligenceRegistry:
    """Persist validated OQ-06 event metadata in a file-backed SQLite database."""

    def __init__(self, database: str | Path, *, timeout_seconds: float = 10.0) -> None:
        self._database = str(database)
        if not self._database or self._database == ":memory:":
            raise ValueError("a file-backed SQLite database path is required")
        if (
            isinstance(timeout_seconds, bool)
            or not isinstance(timeout_seconds, (int, float))
            or not math.isfinite(timeout_seconds)
            or timeout_seconds <= 0
        ):
            raise ValueError("timeout_seconds must be a finite positive number")
        self._timeout = float(timeout_seconds)
        with closing(self._connect()) as connection:
            connection.execute("PRAGMA journal_mode = WAL")
            connection.execute("PRAGMA synchronous = FULL")
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS market_intelligence_events (
                    tenant_ref TEXT NOT NULL,
                    workspace_ref TEXT NOT NULL,
                    message_id TEXT NOT NULL,
                    event_ref TEXT NOT NULL,
                    source_ref TEXT NOT NULL,
                    source_record_ref TEXT NOT NULL,
                    content_digest TEXT NOT NULL,
                    permitted_uses_json TEXT NOT NULL,
                    occurred_at TEXT NOT NULL,
                    recorded_at TEXT NOT NULL,
                    event_json TEXT NOT NULL,
                    event_digest TEXT NOT NULL,
                    PRIMARY KEY (tenant_ref, workspace_ref, message_id),
                    UNIQUE (tenant_ref, workspace_ref, event_ref),
                    UNIQUE (tenant_ref, workspace_ref, source_ref, source_record_ref)
                )
                """
            )
            connection.execute(
                """
                CREATE INDEX IF NOT EXISTS market_intelligence_scope_recorded
                ON market_intelligence_events
                    (tenant_ref, workspace_ref, recorded_at, message_id)
                """
            )

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(
            self._database, timeout=self._timeout, isolation_level=None
        )
        connection.row_factory = sqlite3.Row
        connection.execute(f"PRAGMA busy_timeout = {int(self._timeout * 1000)}")
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA synchronous = FULL")
        return connection

    @staticmethod
    def _canonical_json(value: dict[str, Any]) -> str:
        return json.dumps(
            value, sort_keys=True, separators=(",", ":"),
            ensure_ascii=False, allow_nan=False,
        )

    def register(
        self,
        message: dict[str, Any],
        *,
        trusted_tenant_ref: str,
        trusted_workspace_ref: str,
    ) -> dict[str, Any]:
        """Validate and atomically persist an event; exact replay is idempotent."""
        validated = validate_market_intelligence_event(
            message,
            trusted_tenant_ref=trusted_tenant_ref,
            trusted_workspace_ref=trusted_workspace_ref,
        )
        payload = self._canonical_json(validated)
        digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()
        provenance = validated["provenance"]
        event = validated["payload"]
        tenant = validated["tenant_ref"]
        workspace = validated["workspace_ref"]
        with closing(self._connect()) as connection:
            connection.execute("BEGIN IMMEDIATE")
            try:
                existing = connection.execute(
                    """
                    SELECT event_json, event_digest
                    FROM market_intelligence_events
                    WHERE tenant_ref = ? AND workspace_ref = ?
                      AND (message_id = ? OR event_ref = ?
                           OR (source_ref = ? AND source_record_ref = ?))
                    """,
                    (
                        tenant, workspace, validated["message_id"],
                        event["event_ref"], provenance["source_ref"],
                        provenance["source_record_ref"],
                    ),
                ).fetchall()
                if existing:
                    if (
                        len(existing) == 1
                        and existing[0]["event_digest"] == digest
                        and existing[0]["event_json"] == payload
                    ):
                        connection.execute("COMMIT")
                        return validated
                    raise MarketIntelligenceConflictError(
                        "message, event or source-record identity already exists with changed metadata"
                    )
                connection.execute(
                    """
                    INSERT INTO market_intelligence_events (
                        tenant_ref, workspace_ref, message_id, event_ref,
                        source_ref, source_record_ref, content_digest,
                        permitted_uses_json, occurred_at, recorded_at,
                        event_json, event_digest
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        tenant, workspace, validated["message_id"],
                        event["event_ref"], provenance["source_ref"],
                        provenance["source_record_ref"], provenance["content_digest"],
                        self._canonical_json(event["permitted_uses"]),
                        validated["occurred_at"], validated["recorded_at"],
                        payload, digest,
                    ),
                )
                connection.execute("COMMIT")
                return validated
            except Exception:
                if connection.in_transaction:
                    connection.execute("ROLLBACK")
                raise

    def get_event(
        self,
        event_ref: str,
        *,
        trusted_tenant_ref: str,
        trusted_workspace_ref: str,
    ) -> dict[str, Any] | None:
        """Read one event only within the supplied trusted tenant/workspace scope."""
        for value, field in (
            (event_ref, "event_ref"),
            (trusted_tenant_ref, "trusted_tenant_ref"),
            (trusted_workspace_ref, "trusted_workspace_ref"),
        ):
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{field} must be a non-empty string")
        with closing(self._connect()) as connection:
            row = connection.execute(
                """
                SELECT event_json FROM market_intelligence_events
                WHERE tenant_ref = ? AND workspace_ref = ? AND event_ref = ?
                """,
                (trusted_tenant_ref, trusted_workspace_ref, event_ref),
            ).fetchone()
        return json.loads(row["event_json"]) if row is not None else None

    def list_events(
        self,
        *,
        trusted_tenant_ref: str,
        trusted_workspace_ref: str,
        limit: int = 100,
    ) -> list[dict[str, Any]]:
        """Return bounded events ordered by recorded timestamp and message identity."""
        for value, field in (
            (trusted_tenant_ref, "trusted_tenant_ref"),
            (trusted_workspace_ref, "trusted_workspace_ref"),
        ):
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{field} must be a non-empty string")
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 1000:
            raise ValueError("limit must be an integer between 1 and 1000")
        with closing(self._connect()) as connection:
            rows = connection.execute(
                """
                SELECT event_json FROM market_intelligence_events
                WHERE tenant_ref = ? AND workspace_ref = ?
                ORDER BY recorded_at DESC, message_id ASC LIMIT ?
                """,
                (trusted_tenant_ref, trusted_workspace_ref, limit),
            ).fetchall()
        return [json.loads(row["event_json"]) for row in rows]

    def event_count(
        self, *, trusted_tenant_ref: str, trusted_workspace_ref: str
    ) -> int:
        with closing(self._connect()) as connection:
            row = connection.execute(
                """
                SELECT COUNT(*) AS count FROM market_intelligence_events
                WHERE tenant_ref = ? AND workspace_ref = ?
                """,
                (trusted_tenant_ref, trusted_workspace_ref),
            ).fetchone()
        return int(row["count"])
