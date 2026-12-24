"""SQLite synthetic paper portfolio persistence tests."""
import tempfile
import unittest
from pathlib import Path
from src.odeiqurbanos.portfolio.sqlite_paper_portfolio import SQLitePaperPortfolioStore

class SQLitePaperPortfolioStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.store = SQLitePaperPortfolioStore(Path(self.temp.name) / "portfolio.db")
        self.scope = dict(trusted_tenant_ref="tenant-a", trusted_workspace_ref="workspace-a", trusted_account_scope_ref="account-a")
        self.base = dict(environment="paper-simulation", financial_domain="paper-simulation", tenant_ref="tenant-a", workspace_ref="workspace-a", account_scope_ref="account-a", instrument_ref="instrument-a", currency="USD", source_event_digest="sha256:" + "a" * 64)

    def tearDown(self):
        self.temp.cleanup()

    def fill(self, ref, event, side, quantity, price):
        return {**self.base, "fill_ref": ref, "source_event_ref": event, "side": side, "quantity": quantity, "price": price}

    def test_restart_exact_replay_and_projection(self):
        buy = self.fill("fill-1", "event-1", "BUY", "10", "100")
        sell = self.fill("fill-2", "event-2", "SELL", "4", "120")
        self.assertEqual(self.store.append_fill(buy, **self.scope, idempotency_key="key-1"), buy)
        self.assertEqual(self.store.append_fill(buy, **self.scope, idempotency_key="key-1"), buy)
        self.store.append_fill(sell, **self.scope, idempotency_key="key-2")
        reopened = SQLitePaperPortfolioStore(self.store.path)
        position = reopened.project(**self.scope)["positions"][0]
        self.assertEqual(position["quantity"], "6")
        self.assertEqual(position["average_cost"], "100")
        self.assertEqual(position["realized_pnl"], "80")

    def test_changed_payload_and_duplicate_references_rejected(self):
        buy = self.fill("fill-1", "event-1", "BUY", "10", "100")
        self.store.append_fill(buy, **self.scope, idempotency_key="key-1")
        with self.assertRaisesRegex(ValueError, "changed fill"):
            self.store.append_fill({**buy, "price": "101"}, **self.scope, idempotency_key="key-1")
        with self.assertRaises(Exception):
            self.store.append_fill(self.fill("fill-1", "event-2", "BUY", "1", "100"), **self.scope, idempotency_key="key-2")

    def test_scope_mismatch_and_short_sell_rejected(self):
        buy = self.fill("fill-1", "event-1", "BUY", "2", "100")
        with self.assertRaises(PermissionError):
            self.store.append_fill(buy, **{**self.scope, "trusted_tenant_ref": "tenant-b"}, idempotency_key="key-1")
        self.store.append_fill(buy, **self.scope, idempotency_key="key-1")
        with self.assertRaisesRegex(ValueError, "exceeds available"):
            self.store.append_fill(self.fill("fill-2", "event-2", "SELL", "3", "90"), **self.scope, idempotency_key="key-2")

    def test_file_backed_only_and_bounded_reads(self):
        with self.assertRaisesRegex(ValueError, "file-backed"):
            SQLitePaperPortfolioStore(":memory:")
        with self.assertRaisesRegex(ValueError, "between 1 and 1000"):
            self.store.list_fills(**self.scope, limit=0)

if __name__ == "__main__":
    unittest.main()
