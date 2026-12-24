"""Persistence, scope and idempotency tests for OQ-06 SQLite registry."""
from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest

from src.odeiqurbanos.intelligence.sqlite_registry import (
    MarketIntelligenceConflictError,
    SQLiteMarketIntelligenceRegistry,
)

ROOT = Path(__file__).resolve().parents[1]
MESSAGE = json.loads(
    (ROOT / "contracts/fixtures/market-intelligence-event-v1.valid-messages.json").read_text()
)["messages"][0]


class SQLiteMarketIntelligenceRegistryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.database = Path(self.temp.name) / "intelligence.sqlite3"
        self.registry = SQLiteMarketIntelligenceRegistry(self.database)

    def tearDown(self):
        self.temp.cleanup()

    def register(self, message=MESSAGE, registry=None, **scope):
        return (registry or self.registry).register(
            message,
            trusted_tenant_ref=scope.get("tenant", "tenant-demo-001"),
            trusted_workspace_ref=scope.get("workspace", "workspace-demo-001"),
        )

    def test_register_and_read_survive_restart(self):
        self.register()
        restarted = SQLiteMarketIntelligenceRegistry(self.database)
        event = restarted.get_event(
            "event-001", trusted_tenant_ref="tenant-demo-001",
            trusted_workspace_ref="workspace-demo-001",
        )
        self.assertEqual(event["message_id"], MESSAGE["message_id"])
        self.assertEqual(restarted.event_count(
            trusted_tenant_ref="tenant-demo-001",
            trusted_workspace_ref="workspace-demo-001",
        ), 1)

    def test_exact_replay_is_idempotent(self):
        first = self.register()
        second = self.register(registry=SQLiteMarketIntelligenceRegistry(self.database))
        self.assertEqual(first, second)
        self.assertEqual(self.registry.event_count(
            trusted_tenant_ref="tenant-demo-001",
            trusted_workspace_ref="workspace-demo-001",
        ), 1)

    def test_changed_event_or_source_identity_is_rejected(self):
        self.register()
        changed = deepcopy(MESSAGE)
        changed["payload"]["headline"] = "Changed headline"
        with self.assertRaises(MarketIntelligenceConflictError):
            self.register(changed)
        changed = deepcopy(MESSAGE)
        changed["message_id"] = "another-message"
        with self.assertRaises(MarketIntelligenceConflictError):
            self.register(changed)

    def test_tenant_workspace_reads_are_isolated(self):
        self.register()
        self.assertIsNone(self.registry.get_event(
            "event-001", trusted_tenant_ref="tenant-other",
            trusted_workspace_ref="workspace-demo-001",
        ))
        self.assertEqual(self.registry.list_events(
            trusted_tenant_ref="tenant-other",
            trusted_workspace_ref="workspace-demo-001",
        ), [])

    def test_registration_rejects_trusted_scope_mismatch(self):
        with self.assertRaises(PermissionError):
            self.register(tenant="tenant-other")

    def test_list_limit_is_bounded_and_validated(self):
        for value in (True, 0, -1, 1001, "10"):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "limit"):
                self.registry.list_events(
                    trusted_tenant_ref="tenant-demo-001",
                    trusted_workspace_ref="workspace-demo-001", limit=value,
                )

    def test_in_memory_database_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "file-backed"):
            SQLiteMarketIntelligenceRegistry(":memory:")

    def test_timeout_must_be_finite_positive_number(self):
        for value in (True, 0, -1, float("nan"), float("inf"), "1"):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "finite positive"):
                SQLiteMarketIntelligenceRegistry(self.database, timeout_seconds=value)


if __name__ == "__main__":
    unittest.main()
