"""Tests for durable transactional MAC demo-data metadata persistence."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import tempfile
import unittest

from src.odeiqurbanos.mac.sqlite_demo_data import SQLiteDemoDataStore


class SQLiteDemoDataStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "mac-demo.sqlite3"
        self.store = SQLiteDemoDataStore(self.path)
        self.command = {
            "environment": "test", "tenant_ref": "tenant-a", "workspace_ref": "workspace-a",
            "synthetic_only": True, "external_side_effects": False,
            "payload": {
                "command_ref": "cmd-1", "action": "TURN_ON", "namespace_ref": "demo",
                "dataset_ref": None, "scope": "workspace", "expected_state_version": 0,
                "idempotency_key": "idempotency-key-0001", "policy_decision_ref": "policy-1",
                "approval_ref": None, "reason": "Enable isolated synthetic demo data",
            },
        }

    def tearDown(self):
        self.temp.cleanup()

    def run_command(self, command=None, store=None, **overrides):
        cmd = command or {
            **self.command, "payload": {**self.command["payload"], **overrides}
        }
        return (store or self.store).execute(
            cmd, trusted_tenant_ref="tenant-a", trusted_workspace_ref="workspace-a",
            authorize=lambda _: True,
            approval_valid=lambda ref, action: ref == "approval-independent",
            synthetic_dataset_exists=lambda ref: ref == "fixture-synthetic-v1",
        )

    def test_state_and_exact_replay_survive_restart(self):
        first = self.run_command()
        restarted = SQLiteDemoDataStore(self.path)
        state = restarted.get_namespace("demo", tenant_ref="tenant-a", workspace_ref="workspace-a")
        replay = self.run_command(store=restarted)
        self.assertTrue(state.enabled)
        self.assertEqual(state.version, 1)
        self.assertTrue(replay.replayed)
        self.assertEqual(replay.namespace, first.namespace)
        self.assertEqual(replay.namespace.version, 1)

    def test_replaying_older_command_does_not_roll_back_newer_namespace_state(self):
        first = self.run_command()
        hidden_command = {
            **self.command, "payload": {**self.command["payload"],
                "action": "HIDE", "expected_state_version": 1,
                "idempotency_key": "hide-demo-key-00001"}
        }
        hidden = self.run_command(hidden_command)
        replay = self.run_command()
        current = self.store.get_namespace(
            "demo", tenant_ref="tenant-a", workspace_ref="workspace-a"
        )
        self.assertTrue(replay.replayed)
        self.assertEqual(replay.namespace, first.namespace)
        self.assertFalse(hidden.namespace.visible)
        self.assertFalse(current.visible)
        self.assertEqual(current.version, 2)

    def test_concurrent_exact_replay_across_independent_connections(self):
        stores = [SQLiteDemoDataStore(self.path) for _ in range(8)]
        with ThreadPoolExecutor(max_workers=8) as pool:
            results = list(pool.map(lambda store: self.run_command(store=store), stores))
        self.assertEqual(sum(not result.replayed for result in results), 1)
        self.assertEqual(sum(result.replayed for result in results), 7)
        self.assertEqual({result.namespace.version for result in results}, {1})
        self.assertEqual(self.store.get_namespace(
            "demo", tenant_ref="tenant-a", workspace_ref="workspace-a"
        ).version, 1)

    def test_concurrent_stale_writers_are_serialized(self):
        stores = [SQLiteDemoDataStore(self.path), SQLiteDemoDataStore(self.path)]
        commands = [
            {**self.command, "payload": {**self.command["payload"],
                "idempotency_key": "writer-key-0000001", "action": "TURN_ON"}},
            {**self.command, "payload": {**self.command["payload"],
                "idempotency_key": "writer-key-0000002", "action": "HIDE"}},
        ]
        def invoke(index):
            try:
                return self.run_command(commands[index], stores[index])
            except ValueError as exc:
                return exc
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(invoke, range(2)))
        self.assertEqual(sum(not isinstance(item, Exception) for item in results), 1)
        self.assertEqual(sum(isinstance(item, ValueError) for item in results), 1)
        self.assertEqual(self.store.get_namespace(
            "demo", tenant_ref="tenant-a", workspace_ref="workspace-a"
        ).version, 1)

    def test_changed_payload_under_same_idempotency_key_is_rejected(self):
        self.run_command()
        with self.assertRaisesRegex(ValueError, "idempotency key reused"):
            self.run_command(action="TURN_OFF")

    def test_tenant_wide_namespace_is_separate_from_workspace_namespace(self):
        tenant_command = {
            **self.command, "payload": {**self.command["payload"],
                "scope": "tenant", "idempotency_key": "tenant-wide-key-0001"}
        }
        self.run_command(tenant_command)
        self.assertIsNotNone(self.store.get_namespace(
            "demo", tenant_ref="tenant-a", workspace_ref="*"
        ))
        self.assertIsNone(self.store.get_namespace(
            "demo", tenant_ref="tenant-a", workspace_ref="workspace-a"
        ))

    def test_destructive_actions_require_independent_approval(self):
        command = {
            **self.command, "payload": {**self.command["payload"],
                "action": "REMOVE", "idempotency_key": "remove-demo-key-001",
                "approval_ref": None}
        }
        with self.assertRaisesRegex(PermissionError, "independent approval"):
            self.run_command(command)

    def test_seed_requires_known_synthetic_dataset(self):
        command = {
            **self.command, "payload": {**self.command["payload"],
                "action": "SEED", "dataset_ref": "unknown-fixture",
                "idempotency_key": "seed-demo-key-0001"}
        }
        with self.assertRaisesRegex(ValueError, "known synthetic dataset"):
            self.run_command(command)

    def test_policy_denial_rolls_back_without_namespace(self):
        with self.assertRaisesRegex(PermissionError, "current policy"):
            self.store.execute(
                self.command, trusted_tenant_ref="tenant-a", trusted_workspace_ref="workspace-a",
                authorize=lambda _: False, approval_valid=lambda *_: True,
                synthetic_dataset_exists=lambda _: True,
            )
        self.assertIsNone(self.store.get_namespace(
            "demo", tenant_ref="tenant-a", workspace_ref="workspace-a"
        ))

    def test_requires_file_backed_database(self):
        with self.assertRaisesRegex(ValueError, "file-backed"):
            SQLiteDemoDataStore(":memory:")


    def test_rejects_nonfinite_or_nonpositive_sqlite_timeout(self):
        for timeout in (True, 0, -1, float("nan"), float("inf"), -float("inf")):
            with self.subTest(timeout=timeout):
                with self.assertRaisesRegex(ValueError, "finite and positive"):
                    SQLiteDemoDataStore(self.path, timeout_seconds=timeout)


if __name__ == "__main__":
    unittest.main()
