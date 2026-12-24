"""Transactional SQLite persistence for synthetic OQ-14 paper orders.

This adapter persists only paper-simulation orders. It has no broker,
exchange, customer-funds, payment or live-execution connectivity.
"""
from __future__ import annotations

from contextlib import closing
from decimal import Decimal
import json
import math
from pathlib import Path
import sqlite3
from typing import Any, Callable

from .simulator import InMemoryPaperOrderStore, PaperOrder, submit_paper_order


class SQLitePaperOrderStore:
    """File-backed, transactionally serialized paper-order acceptance store."""

    def __init__(self, database_path: str | Path, *, timeout_seconds: float = 10.0):
        if str(database_path) == ":memory:":
            raise ValueError("SQLite paper orders require a file-backed database")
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
                CREATE TABLE IF NOT EXISTS paper_orders (
                    sequence INTEGER PRIMARY KEY AUTOINCREMENT,
                    tenant_ref TEXT NOT NULL,
                    workspace_ref TEXT NOT NULL,
                    financial_domain TEXT NOT NULL
                        CHECK (financial_domain = 'paper-simulation'),
                    order_ref TEXT NOT NULL,
                    idempotency_key TEXT NOT NULL,
                    intent_json TEXT NOT NULL,
                    instrument_ref TEXT NOT NULL,
                    side TEXT NOT NULL CHECK (side IN ('buy', 'sell')),
                    quantity TEXT NOT NULL,
                    limit_price TEXT NOT NULL,
                    filled_quantity TEXT NOT NULL DEFAULT '0',
                    status TEXT NOT NULL CHECK (status = 'ACCEPTED'),
                    version INTEGER NOT NULL CHECK (version = 1),
                    UNIQUE (tenant_ref, workspace_ref, financial_domain, order_ref),
                    UNIQUE (tenant_ref, workspace_ref, financial_domain, idempotency_key)
                );
                CREATE INDEX IF NOT EXISTS paper_orders_scope_sequence
                    ON paper_orders (tenant_ref, workspace_ref, financial_domain, sequence);
                """
            )

    @staticmethod
    def _load_scope(connection: sqlite3.Connection, tenant_ref: str,
                    workspace_ref: str) -> InMemoryPaperOrderStore:
        store = InMemoryPaperOrderStore()
        rows = connection.execute(
            """
            SELECT * FROM paper_orders
            WHERE tenant_ref = ? AND workspace_ref = ?
              AND financial_domain = 'paper-simulation'
            ORDER BY sequence ASC
            """,
            (tenant_ref, workspace_ref),
        ).fetchall()
        for row in rows:
            order = PaperOrder(
                order_ref=row["order_ref"],
                tenant_ref=row["tenant_ref"],
                workspace_ref=row["workspace_ref"],
                instrument_ref=row["instrument_ref"],
                side=row["side"],
                quantity=Decimal(row["quantity"]),
                limit_price=Decimal(row["limit_price"]),
                filled_quantity=Decimal(row["filled_quantity"]),
                status=row["status"],
                version=row["version"],
            )
            order_key = (tenant_ref, workspace_ref, order.order_ref)
            idempotency_key = (tenant_ref, workspace_ref, row["idempotency_key"])
            store.orders[order_key] = order
            store.idempotency[idempotency_key] = order
            store.idempotency_payloads[idempotency_key] = row["intent_json"]
        return store

    def submit(self, intent: dict[str, Any], risk_decision: dict[str, Any], *,
               trusted_tenant_ref: str, trusted_workspace_ref: str,
               authorize: Callable[[dict, dict], bool]) -> PaperOrder:
        if not isinstance(intent, dict):
            raise ValueError("paper order intent must be an object")
        canonical_intent = json.dumps(
            intent, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
            allow_nan=False,
        )
        payload = intent.get("payload")
        if not isinstance(payload, dict):
            raise ValueError("paper order payload must be an object")
        with closing(self._connect()) as connection:
            connection.execute("PRAGMA synchronous = FULL")
            connection.execute("BEGIN IMMEDIATE")
            try:
                store = self._load_scope(
                    connection, trusted_tenant_ref, trusted_workspace_ref
                )
                result = submit_paper_order(
                    intent, risk_decision,
                    trusted_tenant_ref=trusted_tenant_ref,
                    trusted_workspace_ref=trusted_workspace_ref,
                    authorize=authorize, store=store,
                )
                order_key = (
                    trusted_tenant_ref, trusted_workspace_ref, payload["order_ref"]
                )
                prior = connection.execute(
                    """
                    SELECT 1 FROM paper_orders
                    WHERE tenant_ref = ? AND workspace_ref = ?
                      AND financial_domain = 'paper-simulation'
                      AND order_ref = ?
                    """,
                    order_key,
                ).fetchone()
                if prior is None:
                    connection.execute(
                        """
                        INSERT INTO paper_orders (
                            tenant_ref, workspace_ref, financial_domain,
                            order_ref, idempotency_key, intent_json,
                            instrument_ref, side, quantity, limit_price,
                            filled_quantity, status, version
                        ) VALUES (?, ?, 'paper-simulation', ?, ?, ?, ?, ?, ?, ?, '0', 'ACCEPTED', 1)
                        """,
                        (
                            trusted_tenant_ref, trusted_workspace_ref,
                            result.order_ref, payload["idempotency_key"],
                            canonical_intent, result.instrument_ref, result.side,
                            str(result.quantity), str(result.limit_price),
                        ),
                    )
                connection.commit()
                return result
            except Exception:
                connection.rollback()
                raise

    def get_order(self, order_ref: str, *, tenant_ref: str,
                  workspace_ref: str) -> PaperOrder | None:
        with closing(self._connect()) as connection:
            row = connection.execute(
                """
                SELECT * FROM paper_orders
                WHERE tenant_ref = ? AND workspace_ref = ?
                  AND financial_domain = 'paper-simulation' AND order_ref = ?
                """,
                (tenant_ref, workspace_ref, order_ref),
            ).fetchone()
        if row is None:
            return None
        return PaperOrder(
            order_ref=row["order_ref"], tenant_ref=row["tenant_ref"],
            workspace_ref=row["workspace_ref"], instrument_ref=row["instrument_ref"],
            side=row["side"], quantity=Decimal(row["quantity"]),
            limit_price=Decimal(row["limit_price"]),
            filled_quantity=Decimal(row["filled_quantity"]),
            status=row["status"], version=row["version"],
        )

    def order_count(self, *, tenant_ref: str, workspace_ref: str) -> int:
        with closing(self._connect()) as connection:
            row = connection.execute(
                """
                SELECT COUNT(*) AS count FROM paper_orders
                WHERE tenant_ref = ? AND workspace_ref = ?
                  AND financial_domain = 'paper-simulation'
                """,
                (tenant_ref, workspace_ref),
            ).fetchone()
        return int(row["count"])
