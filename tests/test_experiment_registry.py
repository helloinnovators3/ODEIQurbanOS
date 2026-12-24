"""Tests for the durable, scoped OQ-08 experiment registry."""
from copy import deepcopy
import tempfile
import unittest
from contextlib import closing
from unittest.mock import patch
from pathlib import Path

from src.odeiqurbanos.research.experiment_manifest import canonical_parameters_digest
from src.odeiqurbanos.research.experiment_registry import (
    ExperimentConflictError,
    SQLiteExperimentRegistry,
)


def sample_manifest():
    parameters = {"lookback": 20, "threshold": "1.25", "enabled": True}
    return {
        "experiment_ref": "experiment-001",
        "run_ref": "run-001",
        "tenant_ref": "tenant-001",
        "workspace_ref": "workspace-001",
        "dataset_ref": "dataset-001",
        "dataset_version": "v3",
        "dataset_digest": "sha256:" + "a" * 64,
        "dataset_rights_ref": "rights-decision-001",
        "strategy_ref": "strategy-001",
        "strategy_version": "v2",
        "strategy_digest": "sha256:" + "b" * 64,
        "engine_version": "backtest-engine/1.0.0",
        "code_commit": "c" * 40,
        "parameters": parameters,
        "parameters_digest": canonical_parameters_digest(parameters),
        "random_seed": 42,
        "environment": "paper-simulation",
        "started_at": "2026-12-24T10:00:00Z",
        "completed_at": "2026-12-24T10:01:00Z",
        "execution_mode": "research_only",
        "execution_authority": False,
    }


class SQLiteExperimentRegistryTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database = Path(self.temp_dir.name) / "research.sqlite3"
        self.registry = SQLiteExperimentRegistry(self.database)
        self.manifest = sample_manifest()

    def tearDown(self):
        self.temp_dir.cleanup()

    def register(self, manifest=None, **scope):
        return self.registry.register(
            self.manifest if manifest is None else manifest,
            trusted_tenant_ref=scope.get("tenant", "tenant-001"),
            trusted_workspace_ref=scope.get("workspace", "workspace-001"),
        )

    def test_register_and_read_after_reopening_registry(self):
        self.register()
        reopened = SQLiteExperimentRegistry(self.database)
        self.assertEqual(
            reopened.get_manifest(
                "experiment-001",
                trusted_tenant_ref="tenant-001",
                trusted_workspace_ref="workspace-001",
            ),
            self.manifest,
        )

    def test_exact_replay_is_idempotent(self):
        first = self.register()
        second = self.register(deepcopy(self.manifest))
        self.assertEqual(first, second)

    def test_reused_experiment_reference_with_changed_manifest_conflicts(self):
        self.register()
        changed = deepcopy(self.manifest)
        changed["run_ref"] = "run-002"
        with self.assertRaises(ExperimentConflictError):
            self.register(changed)

    def test_reused_run_reference_with_different_experiment_conflicts(self):
        self.register()
        changed = deepcopy(self.manifest)
        changed["experiment_ref"] = "experiment-002"
        with self.assertRaises(ExperimentConflictError):
            self.register(changed)

    def test_scope_mismatch_rejected_before_write(self):
        with self.assertRaises(PermissionError):
            self.register(workspace="workspace-other")
        self.assertIsNone(
            self.registry.get_manifest(
                "experiment-001",
                trusted_tenant_ref="tenant-001",
                trusted_workspace_ref="workspace-001",
            )
        )

    def test_reads_are_scope_isolated(self):
        self.register()
        self.assertIsNone(
            self.registry.get_manifest(
                "experiment-001",
                trusted_tenant_ref="tenant-other",
                trusted_workspace_ref="workspace-001",
            )
        )
        self.assertIsNone(
            self.registry.get_manifest(
                "experiment-001",
                trusted_tenant_ref="tenant-001",
                trusted_workspace_ref="workspace-other",
            )
        )

    def test_invalid_manifest_is_not_persisted(self):
        changed = deepcopy(self.manifest)
        changed["execution_authority"] = True
        with self.assertRaises(PermissionError):
            self.register(changed)
        self.assertIsNone(
            self.registry.get_manifest(
                "experiment-001",
                trusted_tenant_ref="tenant-001",
                trusted_workspace_ref="workspace-001",
            )
        )

    def test_read_operation_closes_sqlite_connection(self):
        self.register()
        with patch(
            "src.odeiqurbanos.research.experiment_registry.closing",
            wraps=closing,
        ) as close_context:
            result = self.registry.get_manifest(
                "experiment-001",
                trusted_tenant_ref="tenant-001",
                trusted_workspace_ref="workspace-001",
            )
        self.assertEqual(result, self.manifest)
        self.assertEqual(close_context.call_count, 1)

    def test_invalid_timeout_values_are_rejected(self):
        for value in (True, False, 0, -1, float("nan"), float("inf"), "1"):
            with self.subTest(value=value):
                with self.assertRaisesRegex(ValueError, "finite positive"):
                    SQLiteExperimentRegistry(self.database, timeout_seconds=value)

    def test_memory_database_is_rejected_to_avoid_false_durability_claim(self):
        with self.assertRaisesRegex(ValueError, "file-backed"):
            SQLiteExperimentRegistry(":memory:")


if __name__ == "__main__":
    unittest.main()
