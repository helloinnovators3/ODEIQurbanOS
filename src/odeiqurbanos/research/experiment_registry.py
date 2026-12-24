"""SQLite-backed, tenant-scoped immutable OQ-08 experiment manifest registry.

This is a persistence foundation, not an experiment execution engine. Callers must
supply trusted tenant/workspace scope from an authenticated policy boundary.
"""
from __future__ import annotations

import json
import math
import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Any

from .experiment_manifest import ExperimentManifestResult, validate_experiment_manifest


class ExperimentConflictError(ValueError):
    """Raised when an existing experiment/run reference is reused with new data."""


class SQLiteExperimentRegistry:
    """Persist validated manifests in a file-backed SQLite database.

    Each write uses BEGIN IMMEDIATE and a unique tenant/workspace-scoped key.
    SQLite serializes competing writers across connections/processes. The database
    must reside on a filesystem whose locking and durability semantics are suitable
    for SQLite; network filesystems and ephemeral deployment disks are not implied
    to provide production durability.
    """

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
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS research_experiments (
                    tenant_ref TEXT NOT NULL,
                    workspace_ref TEXT NOT NULL,
                    experiment_ref TEXT NOT NULL,
                    run_ref TEXT NOT NULL,
                    manifest_json TEXT NOT NULL,
                    parameters_digest TEXT NOT NULL,
                    reproducibility_key TEXT NOT NULL,
                    PRIMARY KEY (tenant_ref, workspace_ref, experiment_ref),
                    UNIQUE (tenant_ref, workspace_ref, run_ref)
                )
                """
            )

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(
            self._database, timeout=self._timeout, isolation_level=None
        )
        connection.row_factory = sqlite3.Row
        connection.execute(f"PRAGMA busy_timeout = {int(self._timeout * 1000)}")
        connection.execute("PRAGMA synchronous = FULL")
        return connection

    @staticmethod
    def _canonical_json(value: dict[str, Any]) -> str:
        return json.dumps(
            value,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
            allow_nan=False,
        )

    def register(
        self,
        manifest: dict[str, Any],
        *,
        trusted_tenant_ref: str,
        trusted_workspace_ref: str,
    ) -> ExperimentManifestResult:
        """Validate and atomically persist a manifest; exact replay is idempotent."""
        validated = validate_experiment_manifest(
            manifest,
            trusted_tenant_ref=trusted_tenant_ref,
            trusted_workspace_ref=trusted_workspace_ref,
        )
        payload = self._canonical_json(manifest)
        tenant = manifest["tenant_ref"]
        workspace = manifest["workspace_ref"]
        experiment = manifest["experiment_ref"]
        run = manifest["run_ref"]

        with closing(self._connect()) as connection:
            connection.execute("BEGIN IMMEDIATE")
            existing = connection.execute(
                """
                SELECT manifest_json, parameters_digest, reproducibility_key
                FROM research_experiments
                WHERE tenant_ref = ? AND workspace_ref = ?
                  AND (experiment_ref = ? OR run_ref = ?)
                """,
                (tenant, workspace, experiment, run),
            ).fetchall()
            if existing:
                if (
                    len(existing) == 1
                    and existing[0]["manifest_json"] == payload
                    and existing[0]["parameters_digest"] == validated.parameters_digest
                    and existing[0]["reproducibility_key"] == validated.reproducibility_key
                ):
                    connection.execute("COMMIT")
                    return validated
                connection.execute("ROLLBACK")
                raise ExperimentConflictError(
                    "experiment_ref or run_ref already exists with different provenance"
                )

            connection.execute(
                """
                INSERT INTO research_experiments (
                    tenant_ref, workspace_ref, experiment_ref, run_ref,
                    manifest_json, parameters_digest, reproducibility_key
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    tenant,
                    workspace,
                    experiment,
                    run,
                    payload,
                    validated.parameters_digest,
                    validated.reproducibility_key,
                ),
            )
            connection.execute("COMMIT")
        return validated

    def get_manifest(
        self,
        experiment_ref: str,
        *,
        trusted_tenant_ref: str,
        trusted_workspace_ref: str,
    ) -> dict[str, Any] | None:
        """Read only within the caller's trusted tenant/workspace scope."""
        if not isinstance(experiment_ref, str) or not experiment_ref.strip():
            raise ValueError("experiment_ref must be a non-empty string")
        if not isinstance(trusted_tenant_ref, str) or not trusted_tenant_ref.strip():
            raise ValueError("trusted_tenant_ref must be a non-empty string")
        if not isinstance(trusted_workspace_ref, str) or not trusted_workspace_ref.strip():
            raise ValueError("trusted_workspace_ref must be a non-empty string")
        with closing(self._connect()) as connection:
            row = connection.execute(
                """
                SELECT manifest_json FROM research_experiments
                WHERE tenant_ref = ? AND workspace_ref = ? AND experiment_ref = ?
                """,
                (trusted_tenant_ref, trusted_workspace_ref, experiment_ref),
            ).fetchone()
        return json.loads(row["manifest_json"]) if row is not None else None
