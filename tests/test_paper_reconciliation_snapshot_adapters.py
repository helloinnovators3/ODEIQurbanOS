"""Tests for explicit adapters from paper valuation/trial-balance projections."""
import unittest

from src.odeiqurbanos.ledger.paper_reconciliation_snapshots import (
    build_paper_ledger_trial_balance_snapshot,
    build_paper_portfolio_valuation_snapshot,
)


class PaperReconciliationSnapshotAdapterTests(unittest.TestCase):
    def setUp(self):
        self.scope = {
            "tenant_ref": "tenant-a",
            "workspace_ref": "workspace-a",
            "account_scope_ref": "account-a",
        }
        self.valuation = {
            "status": "VALUED_PAPER",
            **self.scope,
            "financial_domain": "paper-simulation",
            "as_of": "2026-12-24T10:00:00Z",
            "positions": [
                {"instrument_ref": "instrument-a", "currency": "USD", "market_value": "125.50"},
                {"instrument_ref": "instrument-b", "currency": "EUR", "market_value": "20.00"},
            ],
        }
        self.trial_balance = {
            "status": "PROJECTED_PAPER_TRIAL_BALANCE",
            **self.scope,
            "financial_domain": "paper-simulation",
            "currency": "USD",
            "is_balanced": True,
            "accounts": [
                {"account_ref": "asset-a", "net_debit_less_credit": "125.50"},
                {"account_ref": "offset-a", "net_debit_less_credit": "-125.50"},
            ],
        }

    def test_builds_portfolio_snapshot_from_explicit_position_refs(self):
        result = build_paper_portfolio_valuation_snapshot(
            self.valuation, snapshot_ref="portfolio-snapshot-1",
            position_balance_refs=[
                {"instrument_ref": "instrument-a", "currency": "USD", "balance_ref": "position-a"},
                {"instrument_ref": "instrument-b", "currency": "EUR", "balance_ref": "position-b"},
            ], **self.scope)
        self.assertEqual(result["financial_domain"], "paper-simulation")
        self.assertEqual(result["as_of"], self.valuation["as_of"])
        self.assertEqual(result["balances"], [
            {"balance_ref": "position-a", "currency": "USD", "amount": "125.50"},
            {"balance_ref": "position-b", "currency": "EUR", "amount": "20.00"},
        ])

    def test_portfolio_adapter_rejects_unmapped_and_duplicate_positions(self):
        with self.assertRaisesRegex(ValueError, "requires an explicit"):
            build_paper_portfolio_valuation_snapshot(
                self.valuation, snapshot_ref="p-1",
                position_balance_refs=[
                    {"instrument_ref": "instrument-a", "currency": "USD", "balance_ref": "p-a"}
                ], **self.scope)
        with self.assertRaisesRegex(ValueError, "unique"):
            build_paper_portfolio_valuation_snapshot(
                self.valuation, snapshot_ref="p-1",
                position_balance_refs=[
                    {"instrument_ref": "instrument-a", "currency": "USD", "balance_ref": "same"},
                    {"instrument_ref": "instrument-b", "currency": "EUR", "balance_ref": "same"},
                ], **self.scope)

    def test_portfolio_adapter_rejects_scope_and_noncanonical_market_value(self):
        changed = {**self.valuation, "tenant_ref": "tenant-b"}
        with self.assertRaises(PermissionError):
            build_paper_portfolio_valuation_snapshot(
                changed, snapshot_ref="p-1", position_balance_refs=[
                    {"instrument_ref": "instrument-a", "currency": "USD", "balance_ref": "p-a"},
                    {"instrument_ref": "instrument-b", "currency": "EUR", "balance_ref": "p-b"},
                ], **self.scope)
        changed = {**self.valuation, "positions": [
            {**self.valuation["positions"][0], "market_value": "1e3"}
        ]}
        with self.assertRaisesRegex(ValueError, "canonical decimal"):
            build_paper_portfolio_valuation_snapshot(
                changed, snapshot_ref="p-1", position_balance_refs=[
                    {"instrument_ref": "instrument-a", "currency": "USD", "balance_ref": "p-a"}
                ], **self.scope)

    def test_builds_ledger_snapshot_with_signed_account_balances(self):
        result = build_paper_ledger_trial_balance_snapshot(
            self.trial_balance, snapshot_ref="ledger-snapshot-1",
            as_of="2026-12-24T10:00:00Z", account_balance_refs=[
                {"account_ref": "asset-a", "balance_ref": "ledger-asset"},
                {"account_ref": "offset-a", "balance_ref": "ledger-offset"},
            ], **self.scope)
        self.assertEqual(result["balances"], [
            {"balance_ref": "ledger-asset", "currency": "USD", "amount": "125.50"},
            {"balance_ref": "ledger-offset", "currency": "USD", "amount": "-125.50"},
        ])

    def test_ledger_adapter_requires_balanced_trial_balance_and_explicit_mapping(self):
        changed = {**self.trial_balance, "is_balanced": False}
        with self.assertRaisesRegex(ValueError, "explicitly balanced"):
            build_paper_ledger_trial_balance_snapshot(
                changed, snapshot_ref="l-1", as_of="2026-12-24T10:00:00Z",
                account_balance_refs=[
                    {"account_ref": "asset-a", "balance_ref": "l-a"},
                    {"account_ref": "offset-a", "balance_ref": "l-b"},
                ], **self.scope)
        with self.assertRaisesRegex(ValueError, "requires an explicit"):
            build_paper_ledger_trial_balance_snapshot(
                self.trial_balance, snapshot_ref="l-1", as_of="2026-12-24T10:00:00Z",
                account_balance_refs=[
                    {"account_ref": "asset-a", "balance_ref": "l-a"}
                ], **self.scope)

    def test_ledger_adapter_rejects_naive_cutoff_and_scope_mismatch(self):
        with self.assertRaisesRegex(ValueError, "include a timezone"):
            build_paper_ledger_trial_balance_snapshot(
                self.trial_balance, snapshot_ref="l-1", as_of="2026-12-24T10:00:00",
                account_balance_refs=[
                    {"account_ref": "asset-a", "balance_ref": "l-a"},
                    {"account_ref": "offset-a", "balance_ref": "l-b"},
                ], **self.scope)
        changed = {**self.trial_balance, "workspace_ref": "workspace-b"}
        with self.assertRaises(PermissionError):
            build_paper_ledger_trial_balance_snapshot(
                changed, snapshot_ref="l-1", as_of="2026-12-24T10:00:00Z",
                account_balance_refs=[
                    {"account_ref": "asset-a", "balance_ref": "l-a"},
                    {"account_ref": "offset-a", "balance_ref": "l-b"},
                ], **self.scope)


if __name__ == "__main__":
    unittest.main()
