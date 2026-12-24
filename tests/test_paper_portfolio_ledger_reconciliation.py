"""Regression tests for read-only synthetic portfolio/ledger reconciliation."""
import copy
import unittest

from src.odeiqurbanos.ledger.paper_reconciliation import reconcile_paper_balances


class PaperReconciliationTests(unittest.TestCase):
    def setUp(self):
        self.portfolio = {
            "snapshot_ref": "portfolio-1", "tenant_ref": "tenant-a",
            "workspace_ref": "workspace-a", "account_scope_ref": "account-a",
            "environment": "paper-simulation", "financial_domain": "paper-simulation",
            "as_of": "2026-12-24T10:00:00Z",
            "balances": [{"balance_ref": "portfolio-cash", "currency": "USD", "amount": "1000.00"},
                         {"balance_ref": "portfolio-position", "currency": "USD", "amount": "250.00"}],
        }
        self.ledger = {
            "snapshot_ref": "ledger-1", "tenant_ref": "tenant-a",
            "workspace_ref": "workspace-a", "account_scope_ref": "account-a",
            "environment": "paper-simulation", "financial_domain": "paper-simulation",
            "as_of": "2026-12-24T10:00:00Z",
            "balances": [{"balance_ref": "ledger-cash", "currency": "USD", "amount": "-1000.00"},
                         {"balance_ref": "ledger-position", "currency": "USD", "amount": "250.00"}],
        }
        self.mappings = [
            {"mapping_ref": "cash-map", "portfolio_balance_ref": "portfolio-cash",
             "ledger_balance_ref": "ledger-cash", "currency": "USD",
             "portfolio_sign": 1, "ledger_sign": -1, "policy_version": "mapping-v1"},
            {"mapping_ref": "position-map", "portfolio_balance_ref": "portfolio-position",
             "ledger_balance_ref": "ledger-position", "currency": "USD",
             "portfolio_sign": 1, "ledger_sign": 1, "policy_version": "mapping-v1"},
        ]

    def run_reconciliation(self, portfolio=None, ledger=None, mappings=None, tolerances=None):
        return reconcile_paper_balances(
            portfolio or self.portfolio, ledger or self.ledger,
            self.mappings if mappings is None else mappings,
            {"USD": "0.01"} if tolerances is None else tolerances,
            tenant_ref="tenant-a", workspace_ref="workspace-a",
            account_scope_ref="account-a", run_ref="recon-1")

    def test_explicit_sign_mapping_reconciles_balances(self):
        result = self.run_reconciliation()
        self.assertEqual(result["status"], "MATCHED")
        self.assertEqual(result["comparison_count"], 2)
        self.assertEqual(result["break_count"], 0)

    def test_difference_above_explicit_tolerance_is_a_break(self):
        changed = copy.deepcopy(self.ledger)
        changed["balances"][0]["amount"] = "-999.00"
        result = self.run_reconciliation(ledger=changed)
        self.assertEqual(result["status"], "BREAKS")
        self.assertEqual(result["break_count"], 1)

    def test_difference_within_explicit_tolerance_matches(self):
        changed = copy.deepcopy(self.ledger)
        changed["balances"][0]["amount"] = "-999.995"
        result = self.run_reconciliation(ledger=changed, tolerances={"USD": "0.01"})
        self.assertEqual(result["comparisons"][0]["status"], "MATCHED")

    def test_rejects_cross_tenant_workspace_and_account_scope(self):
        for field, value in (("tenant_ref", "tenant-b"), ("workspace_ref", "workspace-b"),
                             ("account_scope_ref", "account-b")):
            changed = copy.deepcopy(self.portfolio)
            changed[field] = value
            with self.subTest(field=field), self.assertRaises(PermissionError):
                self.run_reconciliation(portfolio=changed)

    def test_rejects_live_or_non_paper_domains(self):
        for field, value in (("environment", "production"), ("financial_domain", "customer-assets")):
            changed = copy.deepcopy(self.portfolio)
            changed[field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.run_reconciliation(portfolio=changed)

    def test_rejects_malformed_or_timezone_naive_snapshot_cutoffs(self):
        for value in ("not-a-time", "2026-12-24T10:00:00", "2026-02-30T10:00:00Z"):
            changed = copy.deepcopy(self.portfolio)
            changed["as_of"] = value
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.run_reconciliation(portfolio=changed)

    def test_rejects_malformed_or_timezone_naive_ledger_cutoffs(self):
        for value in ("not-a-time", "2026-12-24T10:00:00", "2026-02-30T10:00:00Z"):
            changed = copy.deepcopy(self.ledger)
            changed["as_of"] = value
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.run_reconciliation(ledger=changed)

    def test_rejects_mismatched_snapshot_cutoff(self):
        changed = copy.deepcopy(self.ledger)
        changed["as_of"] = "2026-12-24T10:01:00Z"
        with self.assertRaisesRegex(ValueError, "same as_of"):
            self.run_reconciliation(ledger=changed)

    def test_rejects_implicit_or_invalid_sign_conventions(self):
        changed = copy.deepcopy(self.mappings)
        changed[0].pop("ledger_sign")
        with self.assertRaisesRegex(ValueError, "sign conventions"):
            self.run_reconciliation(mappings=changed)
        changed = copy.deepcopy(self.mappings)
        changed[0]["portfolio_sign"] = 0
        with self.assertRaisesRegex(ValueError, "sign conventions"):
            self.run_reconciliation(mappings=changed)
        changed = copy.deepcopy(self.mappings)
        changed[0]["portfolio_sign"] = True
        with self.assertRaisesRegex(ValueError, "integer"):
            self.run_reconciliation(mappings=changed)

    def test_rejects_unknown_or_reused_source_balance(self):
        changed = copy.deepcopy(self.mappings)
        changed[1]["portfolio_balance_ref"] = "missing"
        with self.assertRaisesRegex(ValueError, "unknown"):
            self.run_reconciliation(mappings=changed)
        changed = copy.deepcopy(self.mappings)
        changed[1]["portfolio_balance_ref"] = changed[0]["portfolio_balance_ref"]
        with self.assertRaisesRegex(ValueError, "only once"):
            self.run_reconciliation(mappings=changed)

    def test_rejects_unmapped_source_balances(self):
        changed = copy.deepcopy(self.mappings[:1])
        with self.assertRaisesRegex(ValueError, "every source balance"):
            self.run_reconciliation(mappings=changed)

    def test_rejects_missing_currency_tolerance_and_cross_currency_mapping(self):
        with self.assertRaisesRegex(ValueError, "no explicit tolerance"):
            self.run_reconciliation(tolerances={"EUR": "0.01"})
        changed = copy.deepcopy(self.mappings)
        changed[0]["currency"] = "EUR"
        with self.assertRaisesRegex(ValueError, "does not match"):
            self.run_reconciliation(mappings=changed, tolerances={"USD": "0.01", "EUR": "0.01"})

    def test_rejects_negative_currency_tolerances(self):
        for tolerance in ("-0.01", "-1"):
            with self.subTest(tolerance=tolerance), self.assertRaisesRegex(
                ValueError, "non-negative"
            ):
                self.run_reconciliation(tolerances={"USD": tolerance})

    def test_accepts_zero_currency_tolerance(self):
        changed = copy.deepcopy(self.ledger)
        changed["balances"][0]["amount"] = "-1000.00"
        result = self.run_reconciliation(ledger=changed, tolerances={"USD": "0"})
        self.assertEqual(result["comparisons"][0]["status"], "MATCHED")

    def test_rejects_float_exponent_and_noncanonical_amounts(self):
        for value in (1000.0, "1e3", "NaN", "+1000", "01.00"):
            changed = copy.deepcopy(self.portfolio)
            changed["balances"][0]["amount"] = value
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.run_reconciliation(portfolio=changed)

    def test_does_not_mutate_source_snapshots_or_mappings(self):
        portfolio_before = copy.deepcopy(self.portfolio)
        ledger_before = copy.deepcopy(self.ledger)
        mappings_before = copy.deepcopy(self.mappings)
        self.run_reconciliation()
        self.assertEqual(self.portfolio, portfolio_before)
        self.assertEqual(self.ledger, ledger_before)
        self.assertEqual(self.mappings, mappings_before)


if __name__ == "__main__":
    unittest.main()
