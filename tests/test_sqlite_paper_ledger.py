"""Tests for durable, isolated SQLite paper-ledger persistence."""
import copy
import tempfile
import unittest
from contextlib import closing
from unittest.mock import patch
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from src.odeiqurbanos.ledger.sqlite_paper_ledger import SQLitePaperLedger


class SQLitePaperLedgerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "paper-ledger.sqlite3"
        self.ledger = SQLitePaperLedger(self.path)
        self.message = {
            "message_type": "LedgerJournal", "message_id": "msg-1",
            "tenant_ref": "tenant-a", "workspace_ref": "workspace-a",
            "environment": "paper-simulation", "financial_domain": "paper-simulation",
            "correlation_id": "corr-1", "idempotency_key": "idem-1",
            "payload": {
                "journal_ref": "journal-1", "source_event_ref": "fill-1",
                "source_event_digest": "sha256:" + "b" * 64,
                "account_scope_ref": "paper-account-a", "currency": "USD",
                "currency_precision": 2, "policy_version": "paper-ledger-v1",
                "effective_at": "2026-12-24T00:00:00Z",
                "entries": [
                    {"account_ref": "paper-position", "side": "debit", "amount": "125.00"},
                    {"account_ref": "paper-cash", "side": "credit", "amount": "125.00"},
                ],
                "reversal_of": None,
            },
        }

    def tearDown(self):
        self.temp.cleanup()

    def post(self, message=None, ledger=None):
        return (ledger or self.ledger).post(
            message or self.message, tenant_ref="tenant-a", workspace_ref="workspace-a"
        )

    def test_persists_across_adapter_restart(self):
        self.post()
        restarted = SQLitePaperLedger(self.path)
        self.assertEqual(restarted.journal_count(tenant_ref="tenant-a", workspace_ref="workspace-a"), 1)
        self.assertEqual(
            restarted.trial_balance(
                tenant_ref="tenant-a", workspace_ref="workspace-a",
                account_scope_ref="paper-account-a", currency="USD",
            )["total_debits"],
            "125.00",
        )

    def test_exact_idempotent_replay_after_restart(self):
        first = self.post()
        second = self.post(ledger=SQLitePaperLedger(self.path))
        self.assertEqual(first, second)
        self.assertEqual(self.ledger.journal_count(tenant_ref="tenant-a", workspace_ref="workspace-a"), 1)

    def test_changed_idempotency_replay_rejected(self):
        self.post()
        changed = copy.deepcopy(self.message)
        changed["payload"]["entries"][0]["amount"] = "126.00"
        with self.assertRaisesRegex(ValueError, "changed journal payload"):
            self.post(changed, SQLitePaperLedger(self.path))

    def test_source_event_cannot_be_posted_twice(self):
        self.post()
        changed = copy.deepcopy(self.message)
        changed["idempotency_key"] = "idem-2"
        changed["payload"]["journal_ref"] = "journal-2"
        with self.assertRaisesRegex(ValueError, "source event already posted"):
            self.post(changed, SQLitePaperLedger(self.path))

    def test_scope_isolation(self):
        self.post()
        other = copy.deepcopy(self.message)
        other["tenant_ref"] = "tenant-b"
        other["workspace_ref"] = "workspace-b"
        other["idempotency_key"] = "idem-1"
        other["payload"]["journal_ref"] = "journal-1"
        other["payload"]["source_event_ref"] = "fill-1"
        self.ledger.post(other, tenant_ref="tenant-b", workspace_ref="workspace-b")
        self.assertEqual(self.ledger.journal_count(tenant_ref="tenant-b", workspace_ref="workspace-b"), 1)
        self.assertEqual(self.ledger.journal_count(tenant_ref="tenant-a", workspace_ref="workspace-a"), 1)

    def test_reversal_survives_restart_and_offsets_trial_balance(self):
        self.post()
        reversal = copy.deepcopy(self.message)
        reversal["message_id"] = "msg-2"
        reversal["idempotency_key"] = "idem-2"
        reversal["payload"]["journal_ref"] = "journal-2"
        reversal["payload"]["source_event_ref"] = "reversal-event-1"
        reversal["payload"]["reversal_of"] = "journal-1"
        reversal["payload"]["entries"] = [
            {"account_ref": "paper-position", "side": "credit", "amount": "125.00"},
            {"account_ref": "paper-cash", "side": "debit", "amount": "125.00"},
        ]
        self.post(reversal, SQLitePaperLedger(self.path))
        result = SQLitePaperLedger(self.path).trial_balance(
            tenant_ref="tenant-a", workspace_ref="workspace-a",
            account_scope_ref="paper-account-a", currency="USD",
        )
        self.assertEqual(result["journal_count"], 2)
        self.assertTrue(result["is_balanced"])
        self.assertTrue(all(row["net_debit_less_credit"] == "0.00" for row in result["accounts"]))

    def test_concurrent_exact_replays_post_only_once(self):
        ledgers = [SQLitePaperLedger(self.path) for _ in range(6)]
        with ThreadPoolExecutor(max_workers=6) as pool:
            results = list(pool.map(
                lambda ledger: self.post(ledger=ledger), ledgers
            ))
        self.assertTrue(all(result == results[0] for result in results))
        self.assertEqual(self.ledger.journal_count(
            tenant_ref="tenant-a", workspace_ref="workspace-a"
        ), 1)

    def test_public_operations_close_sqlite_connections(self):
        with patch("src.odeiqurbanos.ledger.sqlite_paper_ledger.closing", wraps=closing) as close_context:
            self.post()
            self.ledger.trial_balance(
                tenant_ref="tenant-a", workspace_ref="workspace-a",
                account_scope_ref="paper-account-a", currency="USD",
            )
            self.ledger.journal_count(tenant_ref="tenant-a", workspace_ref="workspace-a")
        self.assertEqual(close_context.call_count, 3)

    def test_rejects_in_memory_database(self):
        with self.assertRaisesRegex(ValueError, "file-backed"):
            SQLitePaperLedger(":memory:")


    def test_rejects_nonfinite_or_nonpositive_sqlite_timeout(self):
        for timeout in (True, 0, -1, float("nan"), float("inf"), -float("inf")):
            with self.subTest(timeout=timeout):
                with self.assertRaisesRegex(ValueError, "finite and positive"):
                    SQLitePaperLedger(self.path, timeout_seconds=timeout)


if __name__ == "__main__":
    unittest.main()
