"""Tests for durable synthetic OQ-14 paper-order acceptance."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import tempfile
import unittest

from src.odeiqurbanos.paper.sqlite_paper_orders import SQLitePaperOrderStore


class SQLitePaperOrderTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "paper-orders.sqlite3"
        self.store = SQLitePaperOrderStore(self.path)
        self.intent = {
            "message_type": "PaperOrderIntent",
            "environment": "paper-simulation",
            "tenant_ref": "tenant-a",
            "workspace_ref": "workspace-a",
            "provenance": {"synthetic": True},
            "payload": {
                "order_ref": "paper-001", "instrument_ref": "instrument-x",
                "side": "buy", "quantity": "2.5", "limit_price": "100.25",
                "intent_digest": "sha256:" + "a" * 64,
                "account_scope_ref": "paper-account",
                "idempotency_key": "paper-order-idempotency-0001",
            },
        }
        self.risk = {
            "message_type": "IndependentRiskDecision",
            "environment": "paper-simulation",
            "tenant_ref": "tenant-a", "workspace_ref": "workspace-a",
            "provenance": {"synthetic": True},
            "payload": {
                "outcome": "APPROVE_PAPER",
                "intent_digest": self.intent["payload"]["intent_digest"],
                "account_scope_ref": "paper-account",
                "issued_at": "2026-12-24T00:00:00Z",
                "expires_at": "2099-12-31T00:00:00Z",
            },
        }

    def tearDown(self):
        self.temp.cleanup()

    def submit(self, store=None, intent=None, tenant="tenant-a", workspace="workspace-a"):
        return (store or self.store).submit(
            intent or self.intent, self.risk,
            trusted_tenant_ref=tenant, trusted_workspace_ref=workspace,
            authorize=lambda *_: True,
        )

    def test_accepts_and_persists_synthetic_paper_order(self):
        order = self.submit()
        self.assertEqual(order.status, "ACCEPTED")
        self.assertEqual(order.filled_quantity, 0)
        self.assertEqual(self.store.order_count(
            tenant_ref="tenant-a", workspace_ref="workspace-a"
        ), 1)

    def test_order_survives_store_restart(self):
        self.submit()
        restarted = SQLitePaperOrderStore(self.path)
        order = restarted.get_order(
            "paper-001", tenant_ref="tenant-a", workspace_ref="workspace-a"
        )
        self.assertIsNotNone(order)
        self.assertEqual(order.quantity, order.quantity.__class__("2.5"))

    def test_exact_replay_is_idempotent_after_restart(self):
        first = self.submit()
        replay = self.submit(store=SQLitePaperOrderStore(self.path))
        self.assertEqual(first, replay)
        self.assertEqual(self.store.order_count(
            tenant_ref="tenant-a", workspace_ref="workspace-a"
        ), 1)

    def test_changed_payload_with_same_idempotency_key_is_rejected(self):
        self.submit()
        changed = {**self.intent, "payload": {
            **self.intent["payload"], "quantity": "3"
        }}
        with self.assertRaisesRegex(ValueError, "different order intent"):
            self.submit(intent=changed)

    def test_duplicate_order_ref_with_new_key_is_rejected(self):
        self.submit()
        changed = {**self.intent, "payload": {
            **self.intent["payload"], "idempotency_key": "paper-order-idempotency-0002"
        }}
        with self.assertRaisesRegex(ValueError, "already exists"):
            self.submit(intent=changed)

    def test_scope_isolation(self):
        self.submit()
        self.assertIsNone(self.store.get_order(
            "paper-001", tenant_ref="tenant-b", workspace_ref="workspace-a"
        ))
        self.assertEqual(self.store.order_count(
            tenant_ref="tenant-b", workspace_ref="workspace-a"
        ), 0)

    def test_concurrent_exact_replays_create_one_order(self):
        stores = [SQLitePaperOrderStore(self.path) for _ in range(6)]
        with ThreadPoolExecutor(max_workers=6) as pool:
            orders = list(pool.map(lambda store: self.submit(store=store), stores))
        self.assertTrue(all(order == orders[0] for order in orders))
        self.assertEqual(self.store.order_count(
            tenant_ref="tenant-a", workspace_ref="workspace-a"
        ), 1)

    def test_rejects_in_memory_database(self):
        with self.assertRaisesRegex(ValueError, "file-backed"):
            SQLitePaperOrderStore(":memory:")


    def test_rejects_nonfinite_or_nonpositive_sqlite_timeout(self):
        for timeout in (True, 0, -1, float("nan"), float("inf"), -float("inf")):
            with self.subTest(timeout=timeout):
                with self.assertRaisesRegex(ValueError, "finite and positive"):
                    SQLitePaperOrderStore(self.path, timeout_seconds=timeout)


if __name__ == "__main__":
    unittest.main()
