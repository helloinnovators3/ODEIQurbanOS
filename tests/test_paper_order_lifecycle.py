"""Tests for fail-closed synthetic paper order lifecycle transitions."""
import unittest
from src.odeiqurbanos.paper.lifecycle import transition_paper_order


class PaperOrderLifecycleTests(unittest.TestCase):
    def transition(self, current, target, filled="0", next_filled=None, total="10"):
        return transition_paper_order(current, target, order_quantity=total,
            filled_quantity=filled, next_filled_quantity=next_filled)

    def test_received_to_validated(self):
        result = self.transition("RECEIVED", "VALIDATED")
        self.assertEqual(result["state"], "VALIDATED")
        self.assertEqual(result["remaining_quantity"], "10")

    def test_rejects_skipping_risk_approval(self):
        with self.assertRaisesRegex(ValueError, "not permitted"):
            self.transition("VALIDATED", "ACCEPTED")

    def test_partial_fill_tracks_remaining(self):
        result = self.transition("ACCEPTED", "PARTIALLY_FILLED", next_filled="3")
        self.assertEqual(result["filled_quantity"], "3")
        self.assertEqual(result["remaining_quantity"], "7")

    def test_full_fill_requires_exact_order_quantity(self):
        result = self.transition("PARTIALLY_FILLED", "FILLED",
            filled="3", next_filled="10")
        self.assertTrue(result["terminal"])
        self.assertEqual(result["remaining_quantity"], "0")

    def test_rejects_partial_fill_equal_to_total(self):
        with self.assertRaisesRegex(ValueError, "below order quantity"):
            self.transition("ACCEPTED", "PARTIALLY_FILLED", next_filled="10")

    def test_rejects_fill_exceeding_order_quantity(self):
        with self.assertRaisesRegex(ValueError, "cannot exceed"):
            self.transition("ACCEPTED", "FILLED", next_filled="11")

    def test_rejects_decreasing_or_unchanged_cumulative_fill(self):
        with self.assertRaisesRegex(ValueError, "must increase"):
            self.transition("PARTIALLY_FILLED", "PARTIALLY_FILLED",
                filled="4", next_filled="3")

    def test_cancel_requires_cancel_pending(self):
        with self.assertRaisesRegex(ValueError, "not permitted"):
            self.transition("ACCEPTED", "CANCELLED")

    def test_cancel_pending_can_cancel_without_losing_fills(self):
        result = self.transition("CANCEL_PENDING", "CANCELLED", filled="2")
        self.assertEqual(result["filled_quantity"], "2")
        self.assertEqual(result["remaining_quantity"], "8")

    def test_terminal_state_cannot_transition(self):
        with self.assertRaisesRegex(ValueError, "terminal"):
            self.transition("FILLED", "CANCEL_PENDING", filled="10")

    def test_non_fill_transition_cannot_mutate_fill_quantity(self):
        with self.assertRaisesRegex(ValueError, "cannot change"):
            self.transition("ACCEPTED", "CANCEL_PENDING",
                next_filled="1")

    def test_rejects_noncanonical_decimal(self):
        with self.assertRaisesRegex(ValueError, "canonical decimal"):
            self.transition("ACCEPTED", "FILLED", next_filled="1e1")


if __name__ == "__main__":
    unittest.main()
