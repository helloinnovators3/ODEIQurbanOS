"""Transactional, event-backed persistence for synthetic paper OMS transitions.

Requires the OQ-14 SQLite paper-order schema in the same file-backed database.
This is a paper-simulation foundation, not a live OMS or execution gateway.
"""
from __future__ import annotations

from contextlib import closing
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import sqlite3
from typing import Any

from .lifecycle import transition_paper_order


class SQLitePaperOrderLifecycleStore:
    """Persist append-only, versioned paper-order lifecycle transitions."""

    def __init__(self, database_path: str | Path, *, timeout_seconds: float = 10.0):
        if str(database_path) == ":memory:":
            raise ValueError("SQLite paper OMS requires a file-backed database")
        if (
            isinstance(timeout_seconds, bool)
            or not isinstance(timeout_seconds, (int, float))
            or not math.isfinite(timeout_seconds)
            or timeout_seconds <= 0
        ):
            raise ValueError("timeout_seconds must be finite and positive")
        self.database_path = str(database_path)
        self.timeout_seconds = float(timeout_seconds)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(
            self.database_path, timeout=self.timeout_seconds, isolation_level=None
        )
        connection.row_factory = sqlite3.Row
        connection.execute(f"PRAGMA busy_timeout = {int(self.timeout_seconds * 1000)}")
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def _initialize(self) -> None:
        with closing(self._connect()) as connection:
            connection.execute("PRAGMA journal_mode = WAL")
            connection.execute("PRAGMA synchronous = FULL")
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS paper_order_lifecycle_events (
                    sequence INTEGER PRIMARY KEY AUTOINCREMENT,
                    tenant_ref TEXT NOT NULL,
                    workspace_ref TEXT NOT NULL,
                    financial_domain TEXT NOT NULL
                        CHECK (financial_domain = 'paper-simulation'),
                    order_ref TEXT NOT NULL,
                    version INTEGER NOT NULL CHECK (version >= 2),
                    from_state TEXT NOT NULL,
                    to_state TEXT NOT NULL,
                    order_quantity TEXT NOT NULL,
                    filled_quantity TEXT NOT NULL,
                    remaining_quantity TEXT NOT NULL,
                    idempotency_key TEXT NOT NULL,
                    request_digest TEXT NOT NULL,
                    event_json TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    UNIQUE (tenant_ref, workspace_ref, financial_domain, order_ref, version),
                    UNIQUE (tenant_ref, workspace_ref, financial_domain, order_ref, idempotency_key),
                    FOREIGN KEY (tenant_ref, workspace_ref, financial_domain, order_ref)
                        REFERENCES paper_orders
                            (tenant_ref, workspace_ref, financial_domain, order_ref)
                        ON DELETE RESTRICT
                );
                CREATE INDEX IF NOT EXISTS paper_order_lifecycle_scope_sequence
                    ON paper_order_lifecycle_events
                        (tenant_ref, workspace_ref, financial_domain, order_ref, sequence);
                """
            )

    def transition(
        self,
        order_ref: str,
        next_state: str,
        *,
        trusted_tenant_ref: str,
        trusted_workspace_ref: str,
        expected_version: int,
        idempotency_key: str,
        next_filled_quantity: str | None = None,
    ) -> dict[str, Any]:
        """Append one versioned transition; caller must validate external evidence first."""
        for value, field in (
            (order_ref, "order_ref"),
            (trusted_tenant_ref, "trusted_tenant_ref"),
            (trusted_workspace_ref, "trusted_workspace_ref"),
            (idempotency_key, "idempotency_key"),
        ):
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{field} is required")
        if isinstance(expected_version, bool) or not isinstance(expected_version, int) or expected_version < 1:
            raise ValueError("expected_version must be a positive integer")

        request = {
            "order_ref": order_ref,
            "next_state": next_state,
            "expected_version": expected_version,
            "next_filled_quantity": next_filled_quantity,
        }
        canonical_request = json.dumps(
            request, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
            allow_nan=False,
        )
        request_digest = hashlib.sha256(canonical_request.encode("utf-8")).hexdigest()

        with closing(self._connect()) as connection:
            connection.execute("PRAGMA synchronous = FULL")
            connection.execute("BEGIN IMMEDIATE")
            try:
                scope = (trusted_tenant_ref, trusted_workspace_ref, "paper-simulation", order_ref)
                prior = connection.execute(
                    """
                    SELECT request_digest, event_json
                    FROM paper_order_lifecycle_events
                    WHERE tenant_ref = ? AND workspace_ref = ?
                      AND financial_domain = ? AND order_ref = ?
                      AND idempotency_key = ?
                    """,
                    (*scope, idempotency_key),
                ).fetchone()
                if prior is not None:
                    if prior["request_digest"] != request_digest:
                        raise ValueError("lifecycle idempotency key reused with changed transition")
                    event = json.loads(prior["event_json"])
                    connection.commit()
                    return event

                order = connection.execute(
                    """
                    SELECT quantity, filled_quantity, status, version
                    FROM paper_orders
                    WHERE tenant_ref = ? AND workspace_ref = ?
                      AND financial_domain = 'paper-simulation' AND order_ref = ?
                    """,
                    (trusted_tenant_ref, trusted_workspace_ref, order_ref),
                ).fetchone()
                if order is None:
                    raise LookupError("paper order does not exist in trusted scope")

                latest = connection.execute(
                    """
                    SELECT version, to_state, filled_quantity
                    FROM paper_order_lifecycle_events
                    WHERE tenant_ref = ? AND workspace_ref = ?
                      AND financial_domain = 'paper-simulation' AND order_ref = ?
                    ORDER BY version DESC LIMIT 1
                    """,
                    (trusted_tenant_ref, trusted_workspace_ref, order_ref),
                ).fetchone()
                current_version = int(latest["version"]) if latest else int(order["version"])
                current_state = latest["to_state"] if latest else order["status"]
                current_filled = latest["filled_quantity"] if latest else order["filled_quantity"]
                if current_version != expected_version:
                    raise ValueError("stale paper order version")

                transition = transition_paper_order(
                    current_state, next_state, order_quantity=order["quantity"],
                    filled_quantity=current_filled,
                    next_filled_quantity=next_filled_quantity,
                )
                created_at = datetime.now(timezone.utc).isoformat()
                event = {
                    "status": "PAPER_ORDER_TRANSITION_RECORDED",
                    "tenant_ref": trusted_tenant_ref,
                    "workspace_ref": trusted_workspace_ref,
                    "financial_domain": "paper-simulation",
                    "order_ref": order_ref,
                    "version": current_version + 1,
                    "from_state": current_state,
                    **transition,
                    "idempotency_key": idempotency_key,
                    "created_at": created_at,
                }
                event_json = json.dumps(
                    event, sort_keys=True, separators=(",", ":"),
                    ensure_ascii=False, allow_nan=False,
                )
                connection.execute(
                    """
                    INSERT INTO paper_order_lifecycle_events (
                        tenant_ref, workspace_ref, financial_domain, order_ref,
                        version, from_state, to_state, order_quantity,
                        filled_quantity, remaining_quantity, idempotency_key,
                        request_digest, event_json, created_at
                    ) VALUES (?, ?, 'paper-simulation', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        trusted_tenant_ref, trusted_workspace_ref, order_ref,
                        current_version + 1, current_state, next_state,
                        transition["order_quantity"], transition["filled_quantity"],
                        transition["remaining_quantity"], idempotency_key,
                        request_digest, event_json, created_at,
                    ),
                )
                connection.commit()
                return event
            except Exception:
                connection.rollback()
                raise

    def get_state(self, order_ref: str, *, tenant_ref: str, workspace_ref: str) -> dict[str, Any] | None:
        """Return the latest lifecycle projection, or the accepted OQ-14 state."""
        with closing(self._connect()) as connection:
            order = connection.execute(
                """
                SELECT quantity, filled_quantity, status, version
                FROM paper_orders
                WHERE tenant_ref = ? AND workspace_ref = ?
                  AND financial_domain = 'paper-simulation' AND order_ref = ?
                """,
                (tenant_ref, workspace_ref, order_ref),
            ).fetchone()
            if order is None:
                return None
            latest = connection.execute(
                """
                SELECT event_json FROM paper_order_lifecycle_events
                WHERE tenant_ref = ? AND workspace_ref = ?
                  AND financial_domain = 'paper-simulation' AND order_ref = ?
                ORDER BY version DESC LIMIT 1
                """,
                (tenant_ref, workspace_ref, order_ref),
            ).fetchone()
        if latest is not None:
            return json.loads(latest["event_json"])
        return {
            "status": "PAPER_ORDER_LIFECYCLE_PROJECTED",
            "tenant_ref": tenant_ref,
            "workspace_ref": workspace_ref,
            "financial_domain": "paper-simulation",
            "order_ref": order_ref,
            "version": int(order["version"]),
            "state": order["status"],
            "order_quantity": order["quantity"],
            "filled_quantity": order["filled_quantity"],
        }

    def event_count(self, order_ref: str, *, tenant_ref: str, workspace_ref: str) -> int:
        with closing(self._connect()) as connection:
            row = connection.execute(
                """
                SELECT COUNT(*) AS count FROM paper_order_lifecycle_events
                WHERE tenant_ref = ? AND workspace_ref = ?
                  AND financial_domain = 'paper-simulation' AND order_ref = ?
                """,
                (tenant_ref, workspace_ref, order_ref),
            ).fetchone()
        return int(row["count"])

    def list_events(
        self,
        order_ref: str,
        *,
        tenant_ref: str,
        workspace_ref: str,
        limit: int = 100,
        before_version: int | None = None,
    ) -> list[dict[str, Any]]:
        """Return a bounded, chronological event page in one exact tenant scope.

        before_version is an exclusive version cursor. Results are returned
        oldest-first within the selected page so callers can replay transitions.
        A maximum page size of 500 bounds memory and database work.
        """
        for value, field in (
            (order_ref, "order_ref"),
            (tenant_ref, "tenant_ref"),
            (workspace_ref, "workspace_ref"),
        ):
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{field} is required")
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 500:
            raise ValueError("limit must be an integer between 1 and 500")
        if before_version is not None and (
            isinstance(before_version, bool)
            or not isinstance(before_version, int)
            or before_version < 2
        ):
            raise ValueError("before_version must be an integer >= 2")

        query = """
            SELECT event_json FROM paper_order_lifecycle_events
            WHERE tenant_ref = ? AND workspace_ref = ?
              AND financial_domain = 'paper-simulation' AND order_ref = ?
        """
        parameters: list[Any] = [tenant_ref, workspace_ref, order_ref]
        if before_version is not None:
            query += " AND version < ?"
            parameters.append(before_version)
        query += " ORDER BY version DESC LIMIT ?"
        parameters.append(limit)

        with closing(self._connect()) as connection:
            rows = connection.execute(query, parameters).fetchall()
        return [json.loads(row["event_json"]) for row in reversed(rows)]
