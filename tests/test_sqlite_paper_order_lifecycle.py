"""Tests for durable synthetic paper OMS lifecycle events."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import tempfile
import unittest

from src.odeiqurbanos.paper.sqlite_paper_orders import SQLitePaperOrderStore
from src.odeiqurbanos.paper.sqlite_order_lifecycle import SQLitePaperOrderLifecycleStore


class SQLitePaperOrderLifecycleTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "paper-oms.sqlite3"
        self.orders = SQLitePaperOrderStore(self.path)
        self.lifecycle = SQLitePaperOrderLifecycleStore(self.path)
        self.intent = {
            "message_type": "PaperOrderIntent", "environment": "paper-simulation",
            "tenant_ref": "tenant-a", "workspace_ref": "workspace-a",
            "provenance": {"synthetic": True},
            "payload": {
                "order_ref": "paper-oms-001", "instrument_ref": "instrument-x",
                "side": "buy", "quantity": "10", "limit_price": "100",
                "intent_digest": "sha256:" + "a" * 64,
                "account_scope_ref": "paper-account",
                "idempotency_key": "paper-order-oms-idem-001",
            },
        }
        self.risk = {
            "message_type": "IndependentRiskDecision",
            "environment": "paper-simulation", "tenant_ref": "tenant-a",
            "workspace_ref": "workspace-a", "provenance": {"synthetic": True},
            "payload": {
                "outcome": "APPROVE_PAPER",
                "intent_digest": self.intent["payload"]["intent_digest"],
                "account_scope_ref": "paper-account",
                "issued_at": "2026-12-24T00:00:00Z",
                "expires_at": "2099-12-31T00:00:00Z",
            },
        }
        self.orders.submit(
            self.intent, self.risk, trusted_tenant_ref="tenant-a",
            trusted_workspace_ref="workspace-a", authorize=lambda *_: True,
        )

    def tearDown(self):
        self.temp.cleanup()

    def transition(self, state, *, version=1, key="event-1", filled=None, store=None):
        return (store or self.lifecycle).transition(
            "paper-oms-001", state, trusted_tenant_ref="tenant-a",
            trusted_workspace_ref="workspace-a", expected_version=version,
            idempotency_key=key, next_filled_quantity=filled,
        )

    def test_rejects_invalid_busy_timeout_values(self):
        for timeout in (True, 0, -1, float("nan"), float("inf"), -float("inf")):
            with self.subTest(timeout=timeout):
                with self.assertRaisesRegex(ValueError, "finite and positive"):
                    SQLitePaperOrderLifecycleStore(self.path, timeout_seconds=timeout)

    def test_persists_partial_then_full_fill_across_restart(self):
        partial = self.transition("PARTIALLY_FILLED", filled="3")
        restarted = SQLitePaperOrderLifecycleStore(self.path)
        full = restarted.transition(
            "paper-oms-001", "FILLED", trusted_tenant_ref="tenant-a",
            trusted_workspace_ref="workspace-a", expected_version=2,
            idempotency_key="event-2", next_filled_quantity="10",
        )
        self.assertEqual(partial["version"], 2)
        self.assertEqual(full["version"], 3)
        self.assertEqual(restarted.get_state(
            "paper-oms-001", tenant_ref="tenant-a", workspace_ref="workspace-a"
        )["state"], "FILLED")
        self.assertEqual(restarted.event_count(
            "paper-oms-001", tenant_ref="tenant-a", workspace_ref="workspace-a"
        ), 2)

    def test_exact_replay_returns_original_event(self):
        first = self.transition("CANCEL_PENDING")
        replay = self.transition("CANCEL_PENDING", store=SQLitePaperOrderLifecycleStore(self.path))
        self.assertEqual(first, replay)
        self.assertEqual(self.lifecycle.event_count(
            "paper-oms-001", tenant_ref="tenant-a", workspace_ref="workspace-a"
        ), 1)

    def test_changed_idempotency_replay_rejected(self):
        self.transition("CANCEL_PENDING")
        with self.assertRaisesRegex(ValueError, "changed transition"):
            self.transition("EXPIRED", key="event-1")

    def test_stale_version_rejected(self):
        self.transition("CANCEL_PENDING")
        with self.assertRaisesRegex(ValueError, "stale"):
            self.transition("CANCELLED", version=1, key="event-2")

    def test_terminal_transition_rejected(self):
        self.transition("CANCEL_PENDING")
        self.transition("CANCELLED", version=2, key="event-2")
        with self.assertRaisesRegex(ValueError, "terminal"):
            self.transition("FILLED", version=3, key="event-3", filled="10")

    def test_tenant_workspace_scope_isolation(self):
        self.assertIsNone(self.lifecycle.get_state(
            "paper-oms-001", tenant_ref="tenant-b", workspace_ref="workspace-a"
        ))
        with self.assertRaisesRegex(LookupError, "trusted scope"):
            self.lifecycle.transition(
                "paper-oms-001", "CANCEL_PENDING", trusted_tenant_ref="tenant-b",
                trusted_workspace_ref="workspace-a", expected_version=1,
                idempotency_key="wrong-scope",
            )

    def test_concurrent_same_version_transitions_serialize(self):
        stores = [SQLitePaperOrderLifecycleStore(self.path) for _ in range(4)]
        def run(index):
            try:
                return stores[index].transition(
                    "paper-oms-001", "CANCEL_PENDING",
                    trusted_tenant_ref="tenant-a", trusted_workspace_ref="workspace-a",
                    expected_version=1, idempotency_key=f"concurrent-{index}",
                )["status"]
            except ValueError as exc:
                return str(exc)
        with ThreadPoolExecutor(max_workers=4) as pool:
            results = list(pool.map(run, range(4)))
        self.assertEqual(results.count("PAPER_ORDER_TRANSITION_RECORDED"), 1)
        self.assertEqual(results.count("stale paper order version"), 3)
        self.assertEqual(self.lifecycle.event_count(
            "paper-oms-001", tenant_ref="tenant-a", workspace_ref="workspace-a"
        ), 1)


    def test_bounded_event_history_pages_are_scoped_and_chronological(self):
        self.transition("PARTIALLY_FILLED", filled="2", key="fill-1")
        self.transition("PARTIALLY_FILLED", version=2, filled="5", key="fill-2")
        self.transition("FILLED", version=3, filled="10", key="fill-3")

        first_page = self.lifecycle.list_events(
            "paper-oms-001", tenant_ref="tenant-a", workspace_ref="workspace-a",
            limit=2,
        )
        second_page = self.lifecycle.list_events(
            "paper-oms-001", tenant_ref="tenant-a", workspace_ref="workspace-a",
            limit=2, before_version=first_page[0]["version"],
        )
        self.assertEqual([event["version"] for event in first_page], [3, 4])
        self.assertEqual([event["version"] for event in second_page], [2])
        self.assertEqual([event["state"] for event in second_page], ["PARTIALLY_FILLED"])
        self.assertEqual(self.lifecycle.list_events(
            "paper-oms-001", tenant_ref="tenant-b", workspace_ref="workspace-a"
        ), [])

    def test_event_history_validates_bounded_pagination(self):
        for limit in (0, 501, True, 1.5):
            with self.subTest(limit=limit):
                with self.assertRaisesRegex(ValueError, "limit"):
                    self.lifecycle.list_events(
                        "paper-oms-001", tenant_ref="tenant-a",
                        workspace_ref="workspace-a", limit=limit,
                    )
        for cursor in (1, True, 2.5, "3"):
            with self.subTest(cursor=cursor):
                with self.assertRaisesRegex(ValueError, "before_version"):
                    self.lifecycle.list_events(
                        "paper-oms-001", tenant_ref="tenant-a",
                        workspace_ref="workspace-a", before_version=cursor,
                    )

    def test_rejects_in_memory_database(self):
        with self.assertRaisesRegex(ValueError, "file-backed"):
            SQLitePaperOrderLifecycleStore(":memory:")


if __name__ == "__main__":
    unittest.main()
