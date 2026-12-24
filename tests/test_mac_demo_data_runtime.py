"""Tests for MAC demo-data lifecycle runtime foundation."""
import unittest
from src.odeiqurbanos.mac.demo_data import InMemoryDemoDataStore, execute_demo_data_command


class DemoDataRuntimeTests(unittest.TestCase):
    def setUp(self):
        self.store = InMemoryDemoDataStore()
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

    def run_command(self, **overrides):
        environment = overrides.pop("environment", self.command["environment"])
        cmd = {**self.command, "environment": environment, "payload": {**self.command["payload"], **overrides}}
        return execute_demo_data_command(
            cmd, trusted_tenant_ref="tenant-a", trusted_workspace_ref="workspace-a",
            authorize=lambda _: True, approval_valid=lambda ref, action: ref == "approval-independent",
            synthetic_dataset_exists=lambda ref: ref == "fixture-synthetic-v1", store=self.store,
        )


    def test_concurrent_same_command_is_idempotent(self):
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(max_workers=8) as pool:
            results = list(pool.map(lambda _: self.run_command(), range(8)))
        self.assertEqual(sum(not item.replayed for item in results), 1)
        self.assertEqual(sum(item.replayed for item in results), 7)
        self.assertEqual({item.namespace.version for item in results}, {1})

    def test_concurrent_stale_writers_cannot_overwrite_each_other(self):
        from concurrent.futures import ThreadPoolExecutor
        def invoke(action, key):
            return self.run_command(action=action, idempotency_key=key)
        with ThreadPoolExecutor(max_workers=2) as pool:
            futures = [
                pool.submit(invoke, "TURN_ON", "concurrent-key-0001"),
                pool.submit(invoke, "HIDE", "concurrent-key-0002"),
            ]
        outcomes = []
        for future in futures:
            try:
                outcomes.append(future.result())
            except ValueError as exc:
                outcomes.append(exc)
        self.assertEqual(sum(not isinstance(item, Exception) for item in outcomes), 1)
        self.assertEqual(sum(isinstance(item, ValueError) for item in outcomes), 1)
        self.assertEqual(next(iter(self.store.namespaces.values())).version, 1)

    def test_turn_on_and_idempotent_replay(self):
        first = self.run_command()
        self.assertTrue(first.namespace.enabled)
        replay = self.run_command()
        self.assertTrue(replay.replayed)
        self.assertEqual(first.namespace.version, replay.namespace.version)

    def test_reused_idempotency_key_with_changed_command_is_rejected(self):
        self.run_command()
        with self.assertRaisesRegex(ValueError, "idempotency key reused"):
            self.run_command(action="TURN_OFF")
        with self.assertRaisesRegex(ValueError, "idempotency key reused"):
            self.run_command(reason="Change the command intent")

    def test_command_and_payload_must_be_objects(self):
        with self.assertRaisesRegex(ValueError, "command must be an object"):
            execute_demo_data_command(None, trusted_tenant_ref="tenant-a",
                trusted_workspace_ref="workspace-a", authorize=lambda _: True,
                approval_valid=lambda *_: True, synthetic_dataset_exists=lambda _: True, store=self.store)
        malformed = {**self.command, "payload": []}
        with self.assertRaisesRegex(ValueError, "payload must be an object"):
            execute_demo_data_command(malformed, trusted_tenant_ref="tenant-a",
                trusted_workspace_ref="workspace-a", authorize=lambda _: True,
                approval_valid=lambda *_: True, synthetic_dataset_exists=lambda _: True, store=self.store)

    def test_unhashable_enum_values_fail_with_validation_errors(self):
        for overrides, message in (
            ({"action": []}, "unsupported demo-data action"),
            ({"scope": {}}, "unsupported demo-data scope"),
            ({"environment": []}, "development and test"),
        ):
            with self.subTest(overrides=overrides), self.assertRaisesRegex(ValueError, message):
                self.run_command(**overrides)

    def test_invalid_callbacks_and_negative_state_version_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "must be callable"):
            execute_demo_data_command(self.command, trusted_tenant_ref="tenant-a",
                trusted_workspace_ref="workspace-a", authorize=None,
                approval_valid=lambda *_: True, synthetic_dataset_exists=lambda _: True, store=self.store)
        with self.assertRaisesRegex(ValueError, "non-negative integer"):
            self.run_command(expected_state_version=-1)

    def test_tenant_workspace_and_environment_are_restricted(self):
        cmd = {**self.command, "tenant_ref": "tenant-b"}
        with self.assertRaisesRegex(ValueError, "trusted tenant/workspace"):
            execute_demo_data_command(cmd, trusted_tenant_ref="tenant-a",
                trusted_workspace_ref="workspace-a", authorize=lambda _: True,
                approval_valid=lambda *_: True, synthetic_dataset_exists=lambda _: True, store=self.store)
        with self.assertRaisesRegex(ValueError, "development and test"):
            self.run_command(environment="production")

    def test_policy_and_approval_callbacks_require_literal_true(self):
        with self.assertRaisesRegex(PermissionError, "current policy"):
            execute_demo_data_command(self.command, trusted_tenant_ref="tenant-a",
                trusted_workspace_ref="workspace-a", authorize=lambda _: "allow",
                approval_valid=lambda *_: True, synthetic_dataset_exists=lambda _: True, store=self.store)
        destructive = {**self.command, "payload": {**self.command["payload"],
            "action": "REMOVE", "approval_ref": "approval-independent"}}
        with self.assertRaisesRegex(PermissionError, "independent approval"):
            execute_demo_data_command(destructive, trusted_tenant_ref="tenant-a",
                trusted_workspace_ref="workspace-a", authorize=lambda _: True,
                approval_valid=lambda *_: "approved", synthetic_dataset_exists=lambda _: True, store=self.store)

    def test_seed_dataset_callback_requires_literal_true(self):
        cmd = {**self.command, "payload": {**self.command["payload"], "action": "SEED",
            "dataset_ref": "fixture-synthetic-v1"}}
        with self.assertRaisesRegex(ValueError, "known synthetic dataset"):
            execute_demo_data_command(cmd, trusted_tenant_ref="tenant-a",
                trusted_workspace_ref="workspace-a", authorize=lambda _: True,
                approval_valid=lambda *_: True, synthetic_dataset_exists=lambda _: "yes", store=self.store)

    def test_policy_denial_fails_closed(self):
        with self.assertRaises(PermissionError):
            execute_demo_data_command(self.command, trusted_tenant_ref="tenant-a",
                trusted_workspace_ref="workspace-a", authorize=lambda _: False,
                approval_valid=lambda *_: True, synthetic_dataset_exists=lambda _: True, store=self.store)

    def test_seed_requires_known_synthetic_dataset(self):
        with self.assertRaisesRegex(ValueError, "known synthetic dataset"):
            self.run_command(action="SEED", dataset_ref="untrusted-dataset")

    def test_reset_and_remove_require_independent_approval(self):
        for action in ("RESET", "REMOVE"):
            with self.subTest(action=action), self.assertRaisesRegex(PermissionError, "independent approval"):
                self.run_command(action=action, approval_ref=None)

    def test_state_version_prevents_lost_updates(self):
        self.run_command()
        with self.assertRaisesRegex(ValueError, "version conflict"):
            self.run_command(idempotency_key="another-idempotency-key", expected_state_version=0)

    def test_hide_is_not_delete(self):
        hidden = self.run_command(action="HIDE")
        self.assertFalse(hidden.namespace.visible)
        self.assertFalse(hidden.namespace.removed)

    def test_remove_is_terminal(self):
        removed = self.run_command(action="REMOVE", approval_ref="approval-independent")
        self.assertTrue(removed.namespace.removed)
        with self.assertRaisesRegex(ValueError, "removed"):
            self.run_command(action="SHOW", idempotency_key="another-idempotency-key",
                             expected_state_version=removed.namespace.version)


if __name__ == "__main__":
    unittest.main()
