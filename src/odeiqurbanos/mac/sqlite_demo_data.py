"""Transactional SQLite persistence for MAC synthetic demo-data metadata.

This adapter persists namespace state and idempotency results atomically. It
does not load or delete application fixtures; callbacks must verify current
policy, independent approvals and synthetic dataset identity.
"""
from __future__ import annotations

from contextlib import closing
from dataclasses import asdict
from pathlib import Path
import json
import math
import sqlite3
from typing import Callable

from .demo_data import (
    DemoCommandResult,
    DemoNamespace,
    InMemoryDemoDataStore,
    execute_demo_data_command,
)


class SQLiteDemoDataStore:
    """File-backed, tenant-scoped durable metadata store for MAC demo data."""

    def __init__(self, database_path: str | Path, *, timeout_seconds: float = 10.0):
        if str(database_path) == ":memory:":
            raise ValueError("MAC demo-data persistence requires a file-backed database")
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
                CREATE TABLE IF NOT EXISTS mac_demo_namespaces (
                    tenant_ref TEXT NOT NULL,
                    workspace_ref TEXT NOT NULL,
                    namespace_ref TEXT NOT NULL,
                    enabled INTEGER NOT NULL CHECK (enabled IN (0, 1)),
                    visible INTEGER NOT NULL CHECK (visible IN (0, 1)),
                    dataset_ref TEXT,
                    removed INTEGER NOT NULL CHECK (removed IN (0, 1)),
                    version INTEGER NOT NULL CHECK (version >= 0),
                    PRIMARY KEY (tenant_ref, workspace_ref, namespace_ref)
                );
                CREATE TABLE IF NOT EXISTS mac_demo_idempotency (
                    tenant_ref TEXT NOT NULL,
                    workspace_ref TEXT NOT NULL,
                    namespace_ref TEXT NOT NULL,
                    idempotency_key TEXT NOT NULL,
                    command_digest TEXT NOT NULL,
                    result_json TEXT NOT NULL,
                    PRIMARY KEY (tenant_ref, workspace_ref, namespace_ref, idempotency_key)
                );
                CREATE INDEX IF NOT EXISTS mac_demo_namespace_scope
                    ON mac_demo_namespaces (tenant_ref, workspace_ref);
                """
            )

    @staticmethod
    def _namespace_from_row(row: sqlite3.Row) -> DemoNamespace:
        return DemoNamespace(
            tenant_ref=row["tenant_ref"],
            workspace_ref=row["workspace_ref"],
            namespace_ref=row["namespace_ref"],
            enabled=bool(row["enabled"]),
            visible=bool(row["visible"]),
            dataset_ref=row["dataset_ref"],
            removed=bool(row["removed"]),
            version=int(row["version"]),
        )

    def execute(
        self,
        command: dict,
        *,
        trusted_tenant_ref: str,
        trusted_workspace_ref: str,
        authorize: Callable[[dict], bool],
        approval_valid: Callable[[str, str], bool],
        synthetic_dataset_exists: Callable[[str], bool],
    ) -> DemoCommandResult:
        """Apply one command with atomic state and idempotency persistence.

        The SQLite write lock serializes competing processes and connections.
        Authorization callbacks should be bounded local verifiers, not network
        calls; all state mutation and replay evidence commit in one transaction.
        """
        with closing(self._connect()) as connection:
            connection.execute("PRAGMA synchronous = FULL")
            connection.execute("BEGIN IMMEDIATE")
            try:
                memory = InMemoryDemoDataStore()
                namespaces = connection.execute(
                    """SELECT * FROM mac_demo_namespaces
                    WHERE tenant_ref = ? AND workspace_ref IN (?, '*')""",
                    (trusted_tenant_ref, trusted_workspace_ref),
                ).fetchall()
                for row in namespaces:
                    namespace = self._namespace_from_row(row)
                    key = (namespace.tenant_ref, namespace.workspace_ref, namespace.namespace_ref)
                    memory.namespaces[key] = namespace

                idempotency_rows = connection.execute(
                    """SELECT * FROM mac_demo_idempotency
                    WHERE tenant_ref = ? AND workspace_ref IN (?, '*')""",
                    (trusted_tenant_ref, trusted_workspace_ref),
                ).fetchall()
                for row in idempotency_rows:
                    data = json.loads(row["result_json"])
                    namespace = DemoNamespace(**data["namespace"])
                    result = DemoCommandResult(namespace=namespace, replayed=False)
                    key = (
                        row["tenant_ref"], row["workspace_ref"], row["namespace_ref"],
                        row["idempotency_key"],
                    )
                    memory.idempotency[key] = (row["command_digest"], result)

                result = execute_demo_data_command(
                    command,
                    trusted_tenant_ref=trusted_tenant_ref,
                    trusted_workspace_ref=trusted_workspace_ref,
                    authorize=authorize,
                    approval_valid=approval_valid,
                    synthetic_dataset_exists=synthetic_dataset_exists,
                    store=memory,
                )
                if not result.replayed:
                    namespace = result.namespace
                    connection.execute(
                        """INSERT INTO mac_demo_namespaces (
                            tenant_ref, workspace_ref, namespace_ref, enabled, visible,
                            dataset_ref, removed, version
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                        ON CONFLICT (tenant_ref, workspace_ref, namespace_ref) DO UPDATE SET
                            enabled=excluded.enabled, visible=excluded.visible,
                            dataset_ref=excluded.dataset_ref, removed=excluded.removed,
                            version=excluded.version""",
                        (
                            namespace.tenant_ref, namespace.workspace_ref, namespace.namespace_ref,
                            int(namespace.enabled), int(namespace.visible), namespace.dataset_ref,
                            int(namespace.removed), namespace.version,
                        ),
                    )
                    idem_key = (
                        namespace.tenant_ref, namespace.workspace_ref, namespace.namespace_ref,
                        command["payload"]["idempotency_key"],
                    )
                    digest, original = memory.idempotency[idem_key]
                    connection.execute(
                        """INSERT INTO mac_demo_idempotency (
                            tenant_ref, workspace_ref, namespace_ref, idempotency_key,
                            command_digest, result_json
                        ) VALUES (?, ?, ?, ?, ?, ?)""",
                        (
                            *idem_key, digest,
                            json.dumps({"namespace": asdict(original.namespace)},
                                       sort_keys=True, separators=(",", ":"), allow_nan=False),
                        ),
                    )
                connection.execute("COMMIT")
                return result
            except Exception:
                if connection.in_transaction:
                    connection.execute("ROLLBACK")
                raise

    def get_namespace(
        self, namespace_ref: str, *, tenant_ref: str, workspace_ref: str
    ) -> DemoNamespace | None:
        """Return one exact workspace or tenant-wide namespace projection."""
        with closing(self._connect()) as connection:
            row = connection.execute(
                """SELECT * FROM mac_demo_namespaces
                WHERE tenant_ref = ? AND workspace_ref = ? AND namespace_ref = ?""",
                (tenant_ref, workspace_ref, namespace_ref),
            ).fetchone()
        return self._namespace_from_row(row) if row is not None else None
