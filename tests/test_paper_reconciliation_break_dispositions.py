"""Tests for append-only synthetic paper reconciliation break dispositions."""
import copy
import unittest

from src.odeiqurbanos.ledger.paper_reconciliation_breaks import (
    apply_paper_reconciliation_break_disposition,
    create_paper_reconciliation_breaks,
)


class PaperReconciliationBreakDispositionTests(unittest.TestCase):
    def setUp(self):
        self.result = {
            "status": "BREAKS",
            "run_ref": "recon-run-1",
            "tenant_ref": "tenant-a",
            "workspace_ref": "workspace-a",
            "account_scope_ref": "account-a",
            "financial_domain": "paper-simulation",
            "portfolio_snapshot_ref": "portfolio-1",
            "ledger_snapshot_ref": "ledger-1",
            "as_of": "2026-12-24T10:00:00Z",
            "comparison_count": 2,
            "break_count": 1,
            "comparisons": [
                {"mapping_ref": "cash-map", "status": "BREAK",
                 "difference": "10.00", "currency": "USD"},
                {"mapping_ref": "position-map", "status": "MATCHED",
                 "difference": "0.00", "currency": "USD"},
            ],
        }
        self.records = create_paper_reconciliation_breaks(
            self.result,
            break_references=[{"mapping_ref": "cash-map", "break_ref": "break-1"}],
            tenant_ref="tenant-a", workspace_ref="workspace-a",
            account_scope_ref="account-a", created_at="2026-12-24T10:01:00Z")
        self.record = self.records[0]

    def apply_action(self, record, action, **kwargs):
        defaults = {
            "action": action,
            "event_ref": f"event-{record['version'] + 1}",
            "actor_ref": "operator-a",
            "reason": "Reviewed supporting evidence",
            "event_at": "2026-12-24T10:02:00Z",
            "expected_version": record["version"],
        }
        defaults.update(kwargs)
        return apply_paper_reconciliation_break_disposition(record, **defaults)

    def test_creates_only_explicitly_referenced_break_records(self):
        self.assertEqual(len(self.records), 1)
        self.assertEqual(self.record["break_ref"], "break-1")
        self.assertEqual(self.record["status"], "OPEN")
        self.assertEqual(self.record["version"], 1)
        self.assertEqual(self.record["comparison"]["status"], "BREAK")

    def test_break_creation_rejects_incomplete_or_duplicate_reference_maps(self):
        with self.assertRaisesRegex(ValueError, "requires an explicit"):
            create_paper_reconciliation_breaks(
                self.result, break_references=[], tenant_ref="tenant-a",
                workspace_ref="workspace-a", account_scope_ref="account-a",
                created_at="2026-12-24T10:01:00Z")
        with self.assertRaisesRegex(ValueError, "unique"):
            create_paper_reconciliation_breaks(
                self.result, break_references=[
                    {"mapping_ref": "cash-map", "break_ref": "same"},
                    {"mapping_ref": "other-map", "break_ref": "same"},
                ], tenant_ref="tenant-a", workspace_ref="workspace-a",
                account_scope_ref="account-a", created_at="2026-12-24T10:01:00Z")

    def test_break_creation_rejects_scope_and_count_tampering(self):
        changed = {**self.result, "tenant_ref": "tenant-b"}
        with self.assertRaises(PermissionError):
            create_paper_reconciliation_breaks(
                changed, break_references=[
                    {"mapping_ref": "cash-map", "break_ref": "break-1"}],
                tenant_ref="tenant-a", workspace_ref="workspace-a",
                account_scope_ref="account-a", created_at="2026-12-24T10:01:00Z")
        changed = {**self.result, "break_count": 2}
        with self.assertRaisesRegex(ValueError, "break_count"):
            create_paper_reconciliation_breaks(
                changed, break_references=[
                    {"mapping_ref": "cash-map", "break_ref": "break-1"}],
                tenant_ref="tenant-a", workspace_ref="workspace-a",
                account_scope_ref="account-a", created_at="2026-12-24T10:01:00Z")

    def test_break_creation_rejects_malformed_and_inconsistent_comparison_sets(self):
        references = [{"mapping_ref": "cash-map", "break_ref": "break-1"}]
        kwargs = dict(tenant_ref="tenant-a", workspace_ref="workspace-a",
                      account_scope_ref="account-a", created_at="2026-12-24T10:01:00Z")
        for changed in (
            {**self.result, "comparisons": [*self.result["comparisons"], "invalid"]},
            {**self.result, "comparison_count": 3},
            {**self.result, "comparison_count": True},
            {**self.result, "comparisons": [
                self.result["comparisons"][0],
                {**self.result["comparisons"][1], "status": "UNKNOWN"}]},
            {**self.result, "comparisons": [
                self.result["comparisons"][0],
                {**self.result["comparisons"][1], "mapping_ref": "cash-map"}]},
        ):
            with self.subTest(changed=changed):
                with self.assertRaises(ValueError):
                    create_paper_reconciliation_breaks(
                        changed, break_references=references, **kwargs)

    def test_acknowledge_moves_open_break_to_review_without_mutating_input(self):
        original = copy.deepcopy(self.record)
        updated = self.apply_action(self.record, "ACKNOWLEDGE")
        self.assertEqual(updated["status"], "UNDER_REVIEW")
        self.assertEqual(updated["version"], 2)
        self.assertEqual(len(updated["events"]), 1)
        self.assertEqual(self.record, original)

    def test_resolution_requires_evidence_and_independent_approval(self):
        reviewed = self.apply_action(self.record, "ACKNOWLEDGE")
        with self.assertRaisesRegex(ValueError, "evidence"):
            self.apply_action(reviewed, "RESOLVE", resolution_code="SOURCE_CORRECTED",
                              approver_ref="supervisor-b", approval_ref="approval-1")
        with self.assertRaises(PermissionError):
            self.apply_action(reviewed, "RESOLVE", evidence_refs=["evidence-1"],
                              resolution_code="SOURCE_CORRECTED",
                              approver_ref="operator-a", approval_ref="approval-1")
        with self.assertRaisesRegex(ValueError, "approval_ref"):
            self.apply_action(reviewed, "RESOLVE", evidence_refs=["evidence-1"],
                              resolution_code="SOURCE_CORRECTED",
                              approver_ref="supervisor-b")

    def test_resolution_and_reopen_are_versioned_and_auditable(self):
        reviewed = self.apply_action(self.record, "ACKNOWLEDGE")
        resolved = self.apply_action(
            reviewed, "RESOLVE", evidence_refs=["evidence-1", "evidence-2"],
            resolution_code="SOURCE_CORRECTED",
            approver_ref="supervisor-b", approval_ref="approval-1")
        self.assertEqual(resolved["status"], "RESOLVED")
        self.assertEqual(resolved["version"], 3)
        self.assertEqual(resolved["events"][-1]["approver_ref"], "supervisor-b")
        reopened = self.apply_action(
            resolved, "REOPEN", evidence_refs=["new-evidence-1"],
            event_ref="event-4", reason="New contradictory evidence")
        self.assertEqual(reopened["status"], "UNDER_REVIEW")
        self.assertEqual(reopened["version"], 4)
        self.assertEqual(len(reopened["events"]), 3)

    def test_rejects_stale_version_duplicate_event_and_invalid_transition(self):
        with self.assertRaisesRegex(ValueError, "version conflict"):
            self.apply_action(self.record, "ACKNOWLEDGE", expected_version=2)
        reviewed = self.apply_action(self.record, "ACKNOWLEDGE")
        with self.assertRaisesRegex(ValueError, "already been used"):
            self.apply_action(reviewed, "ACKNOWLEDGE", event_ref="event-2")
        with self.assertRaisesRegex(ValueError, "not allowed"):
            self.apply_action(self.record, "RESOLVE", evidence_refs=["evidence-1"],
                              resolution_code="SOURCE_CORRECTED",
                              approver_ref="supervisor-b", approval_ref="approval-1")

    def test_rejects_naive_event_timestamp_and_duplicate_evidence(self):
        with self.assertRaisesRegex(ValueError, "include a timezone"):
            self.apply_action(self.record, "ACKNOWLEDGE", event_at="2026-12-24T10:02:00")
        with self.assertRaisesRegex(ValueError, "must be unique"):
            self.apply_action(self.record, "ACKNOWLEDGE",
                              evidence_refs=["evidence-1", "evidence-1"])

    def test_rejects_event_timestamp_before_creation_or_previous_event(self):
        with self.assertRaisesRegex(ValueError, "cannot move backwards"):
            self.apply_action(self.record, "ACKNOWLEDGE",
                              event_at="2026-12-24T10:00:59Z")
        acknowledged = self.apply_action(self.record, "ACKNOWLEDGE")
        with self.assertRaisesRegex(ValueError, "cannot move backwards"):
            self.apply_action(acknowledged, "RESOLVE",
                              event_at="2026-12-24T10:01:59Z",
                              evidence_refs=["evidence-1"],
                              resolution_code="SOURCE_CORRECTED",
                              approver_ref="supervisor-b",
                              approval_ref="approval-1")

    def test_rejects_nonchronological_stored_event_history(self):
        corrupted = copy.deepcopy(self.record)
        corrupted["events"] = [{
            "event_ref": "event-old",
            "event_at": "2026-12-24T09:59:00Z",
        }]
        with self.assertRaisesRegex(ValueError, "not chronological"):
            self.apply_action(corrupted, "ACKNOWLEDGE")

    def test_source_comparison_remains_unchanged_after_disposition(self):
        updated = self.apply_action(self.record, "ACKNOWLEDGE")
        self.assertEqual(updated["comparison"], self.record["comparison"])
        self.assertEqual(updated["comparison"]["status"], "BREAK")


if __name__ == "__main__":
    unittest.main()
