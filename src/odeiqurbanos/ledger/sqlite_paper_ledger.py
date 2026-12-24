"""SQLite-backed synthetic paper-ledger persistence adapter.

This adapter persists only the isolated paper-simulation ledger. It is not
production accounting software and cannot access customer, broker, payment,
custody or corporate ledgers.
"""
from __future__ import annotations

import json
import math
import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Any

from .paper_journal import (
    InMemoryPaperLedger,
    post_paper_journal,
    project_paper_trial_balance,
)


class SQLitePaperLedger:
    """Transactional, restart-safe SQLite adapter for the paper ledger.

    Each write uses BEGIN IMMEDIATE so independent connections serialize
    acceptance and uniqueness checks. SQLite's unique indexes provide a
    second line of defense for scoped journal, source-event and idempotency
    identity. The existing validator remains the single source of journal
    semantics.
    """

    def __init__(self, database_path: str | Path, *, timeout_seconds: float = 10.0):
        if str(database_path) == ":memory:":
            raise ValueError("SQLite paper ledger requires a file-backed database")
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
            self.database_path,
            timeout=self.timeout_seconds,
            isolation_level=None,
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
                CREATE TABLE IF NOT EXISTS paper_journals (
                    sequence INTEGER PRIMARY KEY AUTOINCREMENT,
                    tenant_ref TEXT NOT NULL,
                    workspace_ref TEXT NOT NULL,
                    financial_domain TEXT NOT NULL CHECK (financial_domain = 'paper-simulation'),
                    journal_ref TEXT NOT NULL,
                    source_event_ref TEXT NOT NULL,
                    idempotency_key TEXT NOT NULL,
                    message_json TEXT NOT NULL,
                    UNIQUE (tenant_ref, workspace_ref, financial_domain, journal_ref),
                    UNIQUE (tenant_ref, workspace_ref, financial_domain, source_event_ref),
                    UNIQUE (tenant_ref, workspace_ref, financial_domain, idempotency_key)
                );
                CREATE INDEX IF NOT EXISTS paper_journals_scope_sequence
                    ON paper_journals (tenant_ref, workspace_ref, financial_domain, sequence);
                """
            )

    @staticmethod
    def _load_scope(connection: sqlite3.Connection, tenant_ref: str,
                    workspace_ref: str) -> InMemoryPaperLedger:
        store = InMemoryPaperLedger()
        rows = connection.execute(
            """
            SELECT message_json FROM paper_journals
            WHERE tenant_ref = ? AND workspace_ref = ?
              AND financial_domain = 'paper-simulation'
            ORDER BY sequence ASC
            """,
            (tenant_ref, workspace_ref),
        ).fetchall()
        # Rebuild indexes through the same validator and reversal rules. A
        # malformed persisted row fails closed instead of being projected.
        for row in rows:
            message = json.loads(row["message_json"])
            post_paper_journal(
                message, tenant_ref=tenant_ref, workspace_ref=workspace_ref,
                store=store,
            )
        return store

    def post(self, message: dict[str, Any], *, tenant_ref: str,
             workspace_ref: str) -> dict[str, Any]:
        if not isinstance(message, dict):
            raise ValueError("journal message must be an object")
        if message.get("tenant_ref") != tenant_ref or message.get("workspace_ref") != workspace_ref:
            raise PermissionError("trusted tenant/workspace scope mismatch")
        payload = message.get("payload")
        if not isinstance(payload, dict):
            raise ValueError("journal payload must be an object")
        canonical = json.dumps(
            message, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
            allow_nan=False,
        )
        with closing(self._connect()) as connection:
            connection.execute("PRAGMA synchronous = FULL")
            connection.execute("BEGIN IMMEDIATE")
            try:
                store = self._load_scope(connection, tenant_ref, workspace_ref)
                prior_idempotency = connection.execute(
                    """
                    SELECT 1 FROM paper_journals
                    WHERE tenant_ref = ? AND workspace_ref = ?
                      AND financial_domain = 'paper-simulation'
                      AND idempotency_key = ?
                    """,
                    (tenant_ref, workspace_ref, message["idempotency_key"]),
                ).fetchone()
                result = post_paper_journal(
                    message, tenant_ref=tenant_ref, workspace_ref=workspace_ref,
                    store=store,
                )
                # A valid exact replay returns the original accepted result.
                # It must not attempt a second INSERT; the serialized read
                # above is protected by BEGIN IMMEDIATE across connections.
                if result["status"] == "POSTED_PAPER" and prior_idempotency is None:
                    connection.execute(
                        """
                        INSERT INTO paper_journals (
                            tenant_ref, workspace_ref, financial_domain,
                            journal_ref, source_event_ref, idempotency_key,
                            message_json
                        ) VALUES (?, ?, 'paper-simulation', ?, ?, ?, ?)
                        """,
                        (
                            tenant_ref, workspace_ref, payload["journal_ref"],
                            payload["source_event_ref"], message["idempotency_key"],
                            canonical,
                        ),
                    )
                connection.commit()
                return result
            except Exception:
                connection.rollback()
                raise

    def trial_balance(self, *, tenant_ref: str, workspace_ref: str,
                      account_scope_ref: str, currency: str) -> dict[str, Any]:
        with closing(self._connect()) as connection:
            store = self._load_scope(connection, tenant_ref, workspace_ref)
        return project_paper_trial_balance(
            store, tenant_ref=tenant_ref, workspace_ref=workspace_ref,
            account_scope_ref=account_scope_ref, currency=currency,
        )

    def journal_count(self, *, tenant_ref: str, workspace_ref: str) -> int:
        with closing(self._connect()) as connection:
            row = connection.execute(
                """
                SELECT COUNT(*) AS count FROM paper_journals
                WHERE tenant_ref = ? AND workspace_ref = ?
                  AND financial_domain = 'paper-simulation'
                """,
                (tenant_ref, workspace_ref),
            ).fetchone()
        return int(row["count"])
