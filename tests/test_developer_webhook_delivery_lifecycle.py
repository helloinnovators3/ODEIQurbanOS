"""Tests for the OQ-22 webhook delivery lifecycle state machine."""
import unittest

from odeiqurbanos.developer.delivery_lifecycle import transition_webhook_delivery


class WebhookDeliveryLifecycleTests(unittest.TestCase):
    def test_first_attempt_increments_only_when_dispatched(self):
        result = transition_webhook_delivery("PENDING", "IN_FLIGHT", attempt_count=0, max_attempts=3, transitioned_at="2026-12-24T10:00:00Z")
        self.assertEqual(result["attempt_count"], 1)
        self.assertFalse(result["terminal"])

    def test_success_is_terminal(self):
        result = transition_webhook_delivery("IN_FLIGHT", "DELIVERED", attempt_count=1, max_attempts=3, transitioned_at="2026-12-24T10:00:10Z", previous_transition_at="2026-12-24T10:00:00Z")
        self.assertTrue(result["terminal"])
        with self.assertRaisesRegex(ValueError, "terminal"):
            transition_webhook_delivery("DELIVERED", "IN_FLIGHT", attempt_count=1, max_attempts=3, transitioned_at="2026-12-24T10:01:00Z")

    def test_retry_requires_future_due_time_and_remaining_budget(self):
        result = transition_webhook_delivery("IN_FLIGHT", "RETRY_SCHEDULED", attempt_count=1, max_attempts=3, transitioned_at="2026-12-24T10:00:00Z", next_attempt_at="2026-12-24T10:01:00Z")
        self.assertEqual(result["state"], "RETRY_SCHEDULED")
        for due in (None, "2026-12-24T10:00:00Z", "2026-12-24T09:59:00Z"):
            with self.subTest(due=due), self.assertRaises(ValueError):
                transition_webhook_delivery("IN_FLIGHT", "RETRY_SCHEDULED", attempt_count=1, max_attempts=3, transitioned_at="2026-12-24T10:00:00Z", next_attempt_at=due)
        with self.assertRaisesRegex(ValueError, "maximum"):
            transition_webhook_delivery("IN_FLIGHT", "RETRY_SCHEDULED", attempt_count=3, max_attempts=3, transitioned_at="2026-12-24T10:00:00Z", next_attempt_at="2026-12-24T10:01:00Z")

    def test_attempt_budget_is_enforced_on_dispatch(self):
        with self.assertRaisesRegex(ValueError, "maximum"):
            transition_webhook_delivery("RETRY_SCHEDULED", "IN_FLIGHT", attempt_count=3, max_attempts=3, transitioned_at="2026-12-24T10:00:00Z")

    def test_dead_letter_replay_requires_independent_approval(self):
        args = dict(current_state="DEAD_LETTER", next_state="RETRY_SCHEDULED", attempt_count=1, max_attempts=3, transitioned_at="2026-12-24T10:00:00Z", next_attempt_at="2026-12-24T10:01:00Z", operator_ref="operator-approval-01")
        with self.assertRaisesRegex(ValueError, "independent approval"):
            transition_webhook_delivery(**args, independently_approved=1)
        with self.assertRaisesRegex(ValueError, "operator_ref"):
            transition_webhook_delivery("DEAD_LETTER", "RETRY_SCHEDULED", attempt_count=1, max_attempts=3, transitioned_at="2026-12-24T10:00:00Z", next_attempt_at="2026-12-24T10:01:00Z", independently_approved=True)
        result = transition_webhook_delivery(**args, independently_approved=True)
        self.assertEqual(result["state"], "RETRY_SCHEDULED")
        self.assertEqual(result["attempt_count"], 1)

    def test_state_graph_rejects_skipping_dispatch_or_retry(self):
        for current, nxt in (("PENDING", "DELIVERED"), ("RETRY_SCHEDULED", "DELIVERED"), ("IN_FLIGHT", "IN_FLIGHT"), ("DEAD_LETTER", "IN_FLIGHT")):
            with self.subTest(current=current, nxt=nxt), self.assertRaises(ValueError):
                transition_webhook_delivery(current, nxt, attempt_count=1, max_attempts=3, transitioned_at="2026-12-24T10:00:00Z")

    def test_timestamp_and_counter_validation_fails_closed(self):
        for timestamp in ("not-a-time", "2026-12-24T10:00:00", "2026-02-30T10:00:00Z"):
            with self.subTest(timestamp=timestamp), self.assertRaises(ValueError):
                transition_webhook_delivery("PENDING", "IN_FLIGHT", attempt_count=0, max_attempts=3, transitioned_at=timestamp)
        for attempts, maximum in ((True, 3), (-1, 3), (0, True), (4, 3)):
            with self.subTest(attempts=attempts, maximum=maximum), self.assertRaises(ValueError):
                transition_webhook_delivery("PENDING", "IN_FLIGHT", attempt_count=attempts, max_attempts=maximum, transitioned_at="2026-12-24T10:00:00Z")

    def test_transition_time_cannot_move_backwards(self):
        with self.assertRaisesRegex(ValueError, "backwards"):
            transition_webhook_delivery("IN_FLIGHT", "DELIVERED", attempt_count=1, max_attempts=3, transitioned_at="2026-12-24T09:59:00Z", previous_transition_at="2026-12-24T10:00:00Z")


if __name__ == "__main__":
    unittest.main()
