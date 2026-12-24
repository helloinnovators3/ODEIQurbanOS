"""Transactional SQLite persistence for synthetic paper portfolio fills."""
from __future__ import annotations
from contextlib import closing
import hashlib
import json
import math
from pathlib import Path
import sqlite3
from typing import Any
from .paper_positions import project_paper_positions


class SQLitePaperPortfolioStore:
    """Persist scoped synthetic fills and rebuild deterministic paper positions."""
    def __init__(self, database_path: str | Path, *, timeout_seconds: float = 10.0):
        if str(database_path) == ":memory:":
            raise ValueError("paper portfolio store requires a file-backed database")
        if (isinstance(timeout_seconds, bool) or not isinstance(timeout_seconds, (int, float))
                or not math.isfinite(timeout_seconds) or timeout_seconds <= 0):
            raise ValueError("timeout_seconds must be finite and positive")
        self.database_path = str(database_path)
        self.timeout_seconds = float(timeout_seconds)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path, timeout=self.timeout_seconds, isolation_level=None)
        connection.row_factory = sqlite3.Row
        connection.execute(f"PRAGMA busy_timeout = {int(self.timeout_seconds * 1000)}")
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA synchronous = FULL")
        return connection

    def _initialize(self) -> None:
        with closing(self._connect()) as connection:
            connection.execute("PRAGMA journal_mode = WAL")
            connection.executescript("""
                CREATE TABLE IF NOT EXISTS paper_portfolio_fills (
                    sequence INTEGER PRIMARY KEY AUTOINCREMENT,
                    tenant_ref TEXT NOT NULL, workspace_ref TEXT NOT NULL,
                    account_scope_ref TEXT NOT NULL, fill_ref TEXT NOT NULL,
                    source_event_ref TEXT NOT NULL, idempotency_key TEXT NOT NULL,
                    request_digest TEXT NOT NULL, fill_json TEXT NOT NULL,
                    UNIQUE (tenant_ref, workspace_ref, account_scope_ref, fill_ref),
                    UNIQUE (tenant_ref, workspace_ref, account_scope_ref, source_event_ref),
                    UNIQUE (tenant_ref, workspace_ref, account_scope_ref, idempotency_key)
                );
                CREATE INDEX IF NOT EXISTS paper_portfolio_fills_scope_sequence
                ON paper_portfolio_fills (tenant_ref, workspace_ref, account_scope_ref, sequence);
            """)

    @staticmethod
    def _scope(tenant: str, workspace: str, account: str) -> tuple[str, str, str]:
        for value, field in ((tenant, "trusted_tenant_ref"), (workspace, "trusted_workspace_ref"),
                             (account, "trusted_account_scope_ref")):
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{field} is required")
        return tenant, workspace, account

    @staticmethod
    def _digest(value: dict) -> str:
        encoded = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
        return hashlib.sha256(encoded.encode("utf-8")).hexdigest()

    def append_fill(self, fill: dict, *, trusted_tenant_ref: str, trusted_workspace_ref: str,
                    trusted_account_scope_ref: str, idempotency_key: str) -> dict[str, Any]:
        scope = self._scope(trusted_tenant_ref, trusted_workspace_ref, trusted_account_scope_ref)
        if not isinstance(fill, dict):
            raise ValueError("fill must be an object")
        if (fill.get("tenant_ref"), fill.get("workspace_ref"), fill.get("account_scope_ref")) != scope:
            raise PermissionError("fill scope does not match trusted context")
        if fill.get("environment") != "paper-simulation" or fill.get("financial_domain") != "paper-simulation":
            raise ValueError("fill must be paper-simulation scoped")
        if not isinstance(idempotency_key, str) or not idempotency_key.strip():
            raise ValueError("idempotency_key is required")
        fill_ref, source_event_ref = fill.get("fill_ref"), fill.get("source_event_ref")
        if not isinstance(fill_ref, str) or not fill_ref.strip():
            raise ValueError("fill_ref is required")
        if not isinstance(source_event_ref, str) or not source_event_ref.strip():
            raise ValueError("source_event_ref is required")
        digest = self._digest(fill)
        payload = json.dumps(fill, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
        with closing(self._connect()) as connection:
            connection.execute("BEGIN IMMEDIATE")
            try:
                prior = connection.execute(
                    """SELECT request_digest, fill_json FROM paper_portfolio_fills
                    WHERE tenant_ref=? AND workspace_ref=? AND account_scope_ref=? AND idempotency_key=?""",
                    (*scope, idempotency_key)).fetchone()
                if prior:
                    if prior["request_digest"] != digest:
                        raise ValueError("idempotency key reused with changed fill")
                    result = json.loads(prior["fill_json"])
                    connection.execute("COMMIT")
                    return result
                rows = connection.execute(
                    """SELECT fill_json FROM paper_portfolio_fills
                    WHERE tenant_ref=? AND workspace_ref=? AND account_scope_ref=? ORDER BY sequence""",
                    scope).fetchall()
                existing = [json.loads(row["fill_json"]) for row in rows]
                project_paper_positions(existing + [fill], tenant_ref=scope[0],
                    workspace_ref=scope[1], account_scope_ref=scope[2])
                connection.execute(
                    """INSERT INTO paper_portfolio_fills
                    (tenant_ref, workspace_ref, account_scope_ref, fill_ref, source_event_ref,
                     idempotency_key, request_digest, fill_json) VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                    (*scope, fill_ref, source_event_ref, idempotency_key, digest, payload))
                connection.execute("COMMIT")
                return json.loads(payload)
            except Exception:
                if connection.in_transaction:
                    connection.execute("ROLLBACK")
                raise

    def list_fills(self, *, trusted_tenant_ref: str, trusted_workspace_ref: str,
                   trusted_account_scope_ref: str, limit: int = 1000) -> list[dict[str, Any]]:
        scope = self._scope(trusted_tenant_ref, trusted_workspace_ref, trusted_account_scope_ref)
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 10000:
            raise ValueError("limit must be an integer between 1 and 10000")
        with closing(self._connect()) as connection:
            rows = connection.execute(
                """SELECT fill_json FROM paper_portfolio_fills
                WHERE tenant_ref=? AND workspace_ref=? AND account_scope_ref=?
                ORDER BY sequence LIMIT ?""", (*scope, limit)).fetchall()
            return [json.loads(row["fill_json"]) for row in rows]

    def project(self, *, trusted_tenant_ref: str, trusted_workspace_ref: str,
                trusted_account_scope_ref: str) -> dict[str, Any]:
        """Build a complete bounded projection from one consistent read snapshot.

        Refuse oversized histories rather than silently returning a partial portfolio.
        """
        scope = self._scope(trusted_tenant_ref, trusted_workspace_ref, trusted_account_scope_ref)
        with closing(self._connect()) as connection:
            connection.execute("BEGIN")
            try:
                count = connection.execute(
                    """SELECT COUNT(*) FROM paper_portfolio_fills
                    WHERE tenant_ref=? AND workspace_ref=? AND account_scope_ref=?""",
                    scope,
                ).fetchone()[0]
                if count > 10000:
                    raise ValueError("portfolio projection exceeds the 10000-fill limit")
                rows = connection.execute(
                    """SELECT fill_json FROM paper_portfolio_fills
                    WHERE tenant_ref=? AND workspace_ref=? AND account_scope_ref=?
                    ORDER BY sequence""",
                    scope,
                ).fetchall()
                connection.execute("COMMIT")
            except Exception:
                if connection.in_transaction:
                    connection.execute("ROLLBACK")
                raise
        fills = [json.loads(row["fill_json"]) for row in rows]
        return project_paper_positions(fills, tenant_ref=scope[0],
            workspace_ref=scope[1], account_scope_ref=scope[2])
