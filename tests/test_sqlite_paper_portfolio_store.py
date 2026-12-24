"""Tests for durable synthetic paper portfolio fill persistence."""
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from src.odeiqurbanos.portfolio.sqlite_paper_portfolio_store import SQLitePaperPortfolioStore


class SQLitePaperPortfolioStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "portfolio.db"
        self.store = SQLitePaperPortfolioStore(self.path)
        self.scope = dict(trusted_tenant_ref="tenant-a", trusted_workspace_ref="workspace-a",
                          trusted_account_scope_ref="account-a")
        base = {"environment":"paper-simulation","financial_domain":"paper-simulation",
                "tenant_ref":"tenant-a","workspace_ref":"workspace-a","account_scope_ref":"account-a",
                "instrument_ref":"ABC","currency":"USD","source_event_digest":"sha256:"+"a"*64}
        self.buy = {**base,"fill_ref":"fill-1","source_event_ref":"event-1","side":"BUY","quantity":"10","price":"100"}
        self.buy2 = {**base,"fill_ref":"fill-2","source_event_ref":"event-2","side":"BUY","quantity":"10","price":"120"}
        self.sell = {**base,"fill_ref":"fill-3","source_event_ref":"event-3","side":"SELL","quantity":"5","price":"130"}

    def tearDown(self):
        self.temp.cleanup()

    def append(self, fill, key):
        return self.store.append_fill(fill, **self.scope, idempotency_key=key)

    def test_restart_safe_projection_and_ordered_provenance(self):
        self.append(self.buy,"key-1"); self.append(self.buy2,"key-2"); self.append(self.sell,"key-3")
        position = SQLitePaperPortfolioStore(self.path).project(**self.scope)["positions"][0]
        self.assertEqual(position["quantity"],"15")
        self.assertEqual(position["average_cost"],"110")
        self.assertEqual(position["realized_pnl"],"100")
        self.assertEqual(position["fill_refs"],["fill-1","fill-2","fill-3"])
        self.assertEqual(position["source_event_refs"],["event-1","event-2","event-3"])

    def test_exact_replay_and_changed_payload_rejection(self):
        first=self.append(self.buy,"key-1")
        self.assertEqual(first,self.append(self.buy,"key-1"))
        with self.assertRaisesRegex(ValueError,"changed fill"):
            self.append(dict(self.buy,price="101"),"key-1")

    def test_duplicate_fill_and_source_event_rejected(self):
        self.append(self.buy,"key-1")
        with self.assertRaises(Exception):
            self.append(dict(self.buy,source_event_ref="event-2"),"key-2")
        with self.assertRaises(Exception):
            self.append(dict(self.buy,fill_ref="fill-2"),"key-3")

    def test_sell_cannot_create_short_and_failed_write_rolls_back(self):
        with self.assertRaisesRegex(ValueError,"exceeds available"):
            self.append(self.sell,"sell-first")
        self.assertEqual(self.store.list_fills(**self.scope),[])

    def test_scope_and_paper_only_guards(self):
        with self.assertRaises(PermissionError):
            self.store.append_fill(self.buy,trusted_tenant_ref="other",trusted_workspace_ref="workspace-a",
                trusted_account_scope_ref="account-a",idempotency_key="wrong")
        with self.assertRaisesRegex(ValueError,"paper-simulation"):
            self.append(dict(self.buy,environment="live"),"live")

    def test_file_backed_and_bounded_reads(self):
        with self.assertRaisesRegex(ValueError,"file-backed"):
            SQLitePaperPortfolioStore(":memory:")
        with self.assertRaisesRegex(ValueError,"between 1 and 10000"):
            self.store.list_fills(**self.scope,limit=0)


    def test_concurrent_exact_replay_across_independent_connections(self):
        other = SQLitePaperPortfolioStore(self.path)
        def append(store):
            return store.append_fill(self.buy, **self.scope, idempotency_key="shared-key")
        with ThreadPoolExecutor(max_workers=2) as pool:
            first = pool.submit(append, self.store)
            second = pool.submit(append, other)
            self.assertEqual(first.result(timeout=10), second.result(timeout=10))
        self.assertEqual(len(self.store.list_fills(**self.scope)), 1)

    def test_projection_refuses_oversized_history_instead_of_truncating(self):
        import sqlite3
        with sqlite3.connect(self.path) as connection:
            connection.executemany(
                """INSERT INTO paper_portfolio_fills
                (tenant_ref, workspace_ref, account_scope_ref, fill_ref, source_event_ref,
                 idempotency_key, request_digest, fill_json)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                [
                    ("tenant-a", "workspace-a", "account-a", f"fill-{i}", f"event-{i}",
                     f"key-{i}", "digest", "{}")
                    for i in range(10001)
                ],
            )
        with self.assertRaisesRegex(ValueError, "exceeds the 10000-fill limit"):
            self.store.project(**self.scope)

    def test_input_is_not_mutated(self):
        original=dict(self.buy); self.append(original,"key-1")
        self.assertEqual(original,self.buy)


if __name__ == "__main__":
    unittest.main()
