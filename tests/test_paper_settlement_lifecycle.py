"""Tests for the OQ-20 paper settlement instruction lifecycle."""
import unittest

from src.odeiqurbanos.treasury.paper_settlement import (
    create_paper_settlement_instruction,
    transition_paper_settlement_instruction,
)


class PaperSettlementLifecycleTests(unittest.TestCase):
    def setUp(self):
        self.instruction = create_paper_settlement_instruction(
            instruction_ref="settlement-001",
            tenant_ref="tenant-001",
            workspace_ref="workspace-001",
            account_scope_ref="account-001",
            source_trade_ref="paper-trade-001",
            amount="1250.50",
            currency="USD",
            settlement_date="2026-12-29",
            created_at="2026-12-24T10:00:00Z",
        )

    def transition(self, record, action, version, **kwargs):
        return transition_paper_settlement_instruction(
            record,
            action=action,
            event_ref=f"event-{version}-{action.lower()}",
            actor_ref=kwargs.pop("actor_ref", "operator-001"),
            reason="controlled synthetic test",
            event_at=f"2026-12-24T10:{version:02d}:00Z",
            expected_version=version,
            **kwargs,
        )

    def approve(self, record):
        return self.transition(
            record, "APPROVE", record["version"],
            approver_ref="approver-002", approval_ref="approval-001",
        )

    def test_complete_synthetic_lifecycle(self):
        record = self.transition(self.instruction, "VALIDATE", 1)
        self.assertEqual(record["status"], "VALIDATED")
        record = self.approve(record)
        self.assertEqual(record["status"], "APPROVED")
        record = self.transition(record, "SUBMIT", 3, evidence_refs=["submission-ref-001"])
        self.assertEqual(record["status"], "SUBMITTED")
        record = self.transition(record, "CONFIRM", 4, evidence_refs=["confirmation-ref-001"])
        self.assertEqual(record["status"], "SETTLED")
        self.assertEqual(record["version"], 5)
        self.assertEqual(len(record["events"]), 4)

    def test_approval_requires_independent_approver_and_reference(self):
        record = self.transition(self.instruction, "VALIDATE", 1)
        with self.assertRaises(PermissionError):
            self.transition(
                record, "APPROVE", 2,
                approver_ref="operator-001", approval_ref="approval-001",
            )
        with self.assertRaisesRegex(ValueError, "approval_ref"):
            self.transition(record, "APPROVE", 2, approver_ref="approver-002")

    def test_submit_confirm_and_fail_require_evidence(self):
        record = self.approve(self.transition(self.instruction, "VALIDATE", 1))
        with self.assertRaisesRegex(ValueError, "SUBMIT requires"):
            self.transition(record, "SUBMIT", 3)
        record = self.transition(record, "SUBMIT", 3, evidence_refs=["submission-001"])
        with self.assertRaisesRegex(ValueError, "CONFIRM requires"):
            self.transition(record, "CONFIRM", 4)

    def test_failure_and_cancel_paths(self):
        record = self.approve(self.transition(self.instruction, "VALIDATE", 1))
        record = self.transition(record, "SUBMIT", 3, evidence_refs=["submission-001"])
        failed = self.transition(record, "FAIL", 4, evidence_refs=["failure-001"])
        self.assertEqual(failed["status"], "FAILED")
        cancelled = self.transition(self.instruction, "CANCEL", 1)
        self.assertEqual(cancelled["status"], "CANCELLED")

    def test_stale_version_duplicate_event_and_terminal_transition_rejected(self):
        record = self.transition(self.instruction, "VALIDATE", 1)
        with self.assertRaisesRegex(ValueError, "version conflict"):
            self.transition(record, "APPROVE", 1, approver_ref="approver-002", approval_ref="a")
        with self.assertRaisesRegex(ValueError, "already been used"):
            transition_paper_settlement_instruction(
                record, action="APPROVE", event_ref="event-1-validate",
                actor_ref="operator-001", reason="test",
                event_at="2026-12-24T10:02:00Z", expected_version=2,
                approver_ref="approver-002", approval_ref="approval-001",
            )
        record = self.approve(record)
        record = self.transition(record, "SUBMIT", 3, evidence_refs=["submission-001"])
        record = self.transition(record, "CONFIRM", 4, evidence_refs=["confirmation-001"])
        with self.assertRaisesRegex(ValueError, "not allowed"):
            self.transition(record, "CANCEL", 5)

    def test_scope_and_financial_domain_are_required(self):
        changed = dict(self.instruction, financial_domain="live")
        with self.assertRaisesRegex(ValueError, "paper-simulation"):
            self.transition(changed, "VALIDATE", 1)
        changed = dict(self.instruction, tenant_ref="")
        with self.assertRaisesRegex(ValueError, "tenant_ref"):
            self.transition(changed, "VALIDATE", 1)

    def test_invalid_amount_currency_and_settlement_date_rejected(self):
        base = dict(
            instruction_ref="s", tenant_ref="t", workspace_ref="w",
            account_scope_ref="a", source_trade_ref="trade",
            amount="1.0", currency="USD", settlement_date="2026-12-29",
            created_at="2026-12-24T10:00:00Z",
        )
        for field, value in (("amount", "NaN"), ("amount", "0"), ("amount", "01.0"),
                             ("currency", "usd"), ("settlement_date", "29-12-2026")):
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                create_paper_settlement_instruction(**(base | {field: value}))


if __name__ == "__main__":
    unittest.main()
