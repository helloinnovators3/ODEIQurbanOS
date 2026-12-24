"""Tests for isolated synthetic paper portfolio projections."""
import unittest
from src.odeiqurbanos.portfolio import project_paper_positions


class PaperPortfolioProjectionTests(unittest.TestCase):
    def setUp(self):
        base = {
            "environment": "paper-simulation",
            "financial_domain": "paper-simulation",
            "tenant_ref": "tenant-a",
            "workspace_ref": "workspace-a",
            "account_scope_ref": "paper-account-a",
            "instrument_ref": "instrument-a",
            "currency": "USD",
            "source_event_digest": "sha256:" + "b" * 64,
        }
        self.fills = [
            {**base, "source_event_ref": "event-1", "fill_ref": "fill-1", "side": "BUY", "quantity": "10", "price": "100"},
            {**base, "source_event_ref": "event-2", "fill_ref": "fill-2", "side": "BUY", "quantity": "10", "price": "120"},
            {**base, "source_event_ref": "event-3", "fill_ref": "fill-3", "side": "SELL", "quantity": "5", "price": "130"},
        ]

    def project(self, fills=None):
        return project_paper_positions(fills or self.fills, tenant_ref="tenant-a",
            workspace_ref="workspace-a", account_scope_ref="paper-account-a")

    def test_weighted_average_cost_and_realized_pnl(self):
        position = self.project()["positions"][0]
        self.assertEqual(position["quantity"], "15")
        self.assertEqual(position["average_cost"], "110")
        self.assertEqual(position["realized_pnl"], "100")
        self.assertEqual(position["fill_count"], 3)

    def test_rejects_cross_tenant_scope(self):
        changed = [dict(x) for x in self.fills]
        changed[0]["tenant_ref"] = "tenant-b"
        with self.assertRaises(PermissionError):
            self.project(changed)

    def test_rejects_non_paper_domain(self):
        changed = [dict(x) for x in self.fills]
        changed[0]["financial_domain"] = "live"
        with self.assertRaisesRegex(ValueError, "paper-simulation"):
            self.project(changed)

    def test_rejects_duplicate_source_event_reference(self):
        changed = [dict(x) for x in self.fills]
        changed[1]["source_event_ref"] = changed[0]["source_event_ref"]
        with self.assertRaisesRegex(ValueError, "duplicate source event"):
            self.project(changed)

    def test_rejects_duplicate_fill_reference(self):
        changed = self.fills + [dict(self.fills[0])]
        with self.assertRaisesRegex(ValueError, "duplicate fill"):
            self.project(changed)

    def test_rejects_sell_that_would_create_short_position(self):
        changed = [dict(self.fills[0])]
        changed.append({**self.fills[0], "source_event_ref": "event-short",
                        "fill_ref": "fill-short", "side": "SELL",
                        "quantity": "11", "price": "90"})
        with self.assertRaisesRegex(ValueError, "exceeds available"):
            self.project(changed)

    def test_rejects_noncanonical_decimal(self):
        changed = [dict(self.fills[0])]
        changed[0]["quantity"] = "1e1"
        with self.assertRaises(ValueError):
            self.project(changed)


    def test_position_retains_ordered_fill_and_source_event_provenance(self):
        position = self.project()["positions"][0]
        self.assertEqual(position["fill_refs"], ["fill-1", "fill-2", "fill-3"])
        self.assertEqual(position["source_event_refs"], ["event-1", "event-2", "event-3"])

    def test_projection_does_not_mutate_input_fills(self):
        original = [{**fill} for fill in self.fills]
        self.project(original)
        self.assertEqual(original, self.fills)


if __name__ == "__main__":
    unittest.main()
