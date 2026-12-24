"""Tests for the isolated synthetic paper-ledger foundation."""
import copy
import unittest
from src.odeiqurbanos.ledger.paper_journal import (
    InMemoryPaperLedger, post_paper_journal, validate_paper_journal,
)


class PaperLedgerTests(unittest.TestCase):
    def setUp(self):
        self.store = InMemoryPaperLedger()
        self.message = {
            "message_type": "LedgerJournal", "message_id": "ledger-msg-1",
            "tenant_ref": "tenant-a", "workspace_ref": "workspace-a",
            "environment": "paper-simulation", "financial_domain": "paper-simulation",
            "correlation_id": "corr-1", "idempotency_key": "idem-1",
            "payload": {
                "journal_ref": "journal-1", "source_event_ref": "fill-1",
                "source_event_digest": "sha256:" + "a" * 64,
                "account_scope_ref": "paper-account-a", "currency": "USD",
                "currency_precision": 2, "policy_version": "paper-ledger-v1",
                "effective_at": "2026-12-24T00:00:00Z",
                "entries": [
                    {"account_ref": "paper-position", "side": "debit", "amount": "500.00"},
                    {"account_ref": "paper-cash", "side": "credit", "amount": "500.00"},
                ],
                "reversal_of": None,
            },
        }

    def post(self, message=None):
        return post_paper_journal(message or self.message, tenant_ref="tenant-a",
            workspace_ref="workspace-a", store=self.store)

    def test_posts_balanced_paper_journal(self):
        result = self.post()
        self.assertEqual(result["status"], "POSTED_PAPER")
        self.assertEqual(result["summary"]["debit_total"], "500.00")

    def test_same_idempotency_replay_returns_original(self):
        first = self.post()
        second = self.post()
        self.assertEqual(first, second)

    def test_changed_payload_under_same_idempotency_key_conflicts(self):
        self.post()
        changed = copy.deepcopy(self.message)
        changed["payload"]["entries"][0]["amount"] = "501.00"
        with self.assertRaisesRegex(ValueError, "changed journal payload"):
            self.post(changed)

    def test_same_source_cannot_post_twice_under_new_key(self):
        self.post()
        changed = copy.deepcopy(self.message)
        changed["idempotency_key"] = "idem-2"
        with self.assertRaisesRegex(ValueError, "source event already posted"):
            self.post(changed)

    def test_rejects_unbalanced_entries(self):
        changed = copy.deepcopy(self.message)
        changed["payload"]["entries"][0]["amount"] = "499.99"
        with self.assertRaisesRegex(ValueError, "balance"):
            validate_paper_journal(changed, tenant_ref="tenant-a", workspace_ref="workspace-a")

    def test_rejects_cross_tenant_and_workspace(self):
        for field, value in (("tenant_ref", "tenant-b"), ("workspace_ref", "workspace-b")):
            changed = copy.deepcopy(self.message)
            changed[field] = value
            with self.subTest(field=field), self.assertRaisesRegex(PermissionError, "scope"):
                self.post(changed)

    def test_rejects_non_paper_financial_domain(self):
        changed = copy.deepcopy(self.message)
        changed["financial_domain"] = "customer-assets"
        with self.assertRaisesRegex(ValueError, "paper-simulation"):
            self.post(changed)

    def test_rejects_exponent_and_excess_precision(self):
        for value in ("5e2", "500.001", "NaN"):
            changed = copy.deepcopy(self.message)
            changed["payload"]["entries"][0]["amount"] = value
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.post(changed)

    def test_reversal_requires_existing_journal_and_exact_opposite_entries(self):
        changed = copy.deepcopy(self.message)
        changed["payload"]["journal_ref"] = "journal-reversal"
        changed["payload"]["source_event_ref"] = "reversal-event-1"
        changed["payload"]["reversal_of"] = "missing-journal"
        with self.assertRaisesRegex(ValueError, "existing paper journal"):
            self.post(changed)

    def test_posts_exact_reversal_as_new_journal(self):
        self.post()
        reversal = copy.deepcopy(self.message)
        reversal["message_id"] = "ledger-msg-2"
        reversal["idempotency_key"] = "idem-2"
        reversal["payload"]["journal_ref"] = "journal-2"
        reversal["payload"]["source_event_ref"] = "reversal-event-1"
        reversal["payload"]["reversal_of"] = "journal-1"
        reversal["payload"]["entries"] = [
            {"account_ref": "paper-position", "side": "credit", "amount": "500.00"},
            {"account_ref": "paper-cash", "side": "debit", "amount": "500.00"},
        ]
        self.assertEqual(self.post(reversal)["status"], "POSTED_PAPER")

    def test_original_journal_can_only_be_reversed_once(self):
        self.post()
        reversal = copy.deepcopy(self.message)
        reversal['message_id'] = 'ledger-msg-2'
        reversal['idempotency_key'] = 'idem-2'
        reversal['payload']['journal_ref'] = 'journal-2'
        reversal['payload']['source_event_ref'] = 'reversal-event-1'
        reversal['payload']['reversal_of'] = 'journal-1'
        reversal['payload']['entries'] = [
            {'account_ref': 'paper-position', 'side': 'credit', 'amount': '500.00'},
            {'account_ref': 'paper-cash', 'side': 'debit', 'amount': '500.00'},
        ]
        self.post(reversal)
        second = copy.deepcopy(reversal)
        second['message_id'] = 'ledger-msg-3'
        second['idempotency_key'] = 'idem-3'
        second['payload']['journal_ref'] = 'journal-3'
        second['payload']['source_event_ref'] = 'reversal-event-2'
        with self.assertRaisesRegex(ValueError, 'already been reversed'):
            self.post(second)

    def test_reversal_journal_cannot_itself_be_reversed(self):
        self.post()
        reversal = copy.deepcopy(self.message)
        reversal['message_id'] = 'ledger-msg-2'
        reversal['idempotency_key'] = 'idem-2'
        reversal['payload']['journal_ref'] = 'journal-2'
        reversal['payload']['source_event_ref'] = 'reversal-event-1'
        reversal['payload']['reversal_of'] = 'journal-1'
        reversal['payload']['entries'] = [
            {'account_ref': 'paper-position', 'side': 'credit', 'amount': '500.00'},
            {'account_ref': 'paper-cash', 'side': 'debit', 'amount': '500.00'},
        ]
        self.post(reversal)
        second = copy.deepcopy(self.message)
        second['message_id'] = 'ledger-msg-3'
        second['idempotency_key'] = 'idem-3'
        second['payload']['journal_ref'] = 'journal-3'
        second['payload']['source_event_ref'] = 'reversal-event-2'
        second['payload']['reversal_of'] = 'journal-2'
        with self.assertRaisesRegex(ValueError, 'cannot itself be reversed'):
            self.post(second)

    def test_reversal_cannot_change_original_values(self):
        self.post()
        reversal = copy.deepcopy(self.message)
        reversal["idempotency_key"] = "idem-2"
        reversal["payload"]["journal_ref"] = "journal-2"
        reversal["payload"]["source_event_ref"] = "reversal-event-1"
        reversal["payload"]["reversal_of"] = "journal-1"
        reversal["payload"]["entries"][0]["amount"] = "499.00"
        reversal["payload"]["entries"][1]["amount"] = "499.00"
        with self.assertRaisesRegex(ValueError, "exactly reverse"):
            self.post(reversal)


if __name__ == "__main__":
    unittest.main()
