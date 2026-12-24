"""Tests for workspace-only, non-executable paper strategy listing governance."""
import copy
import unittest

from src.odeiqurbanos.marketplace.paper_listing import (
    apply_paper_strategy_listing_transition,
    validate_paper_strategy_listing_manifest,
)


class PaperStrategyMarketplaceListingTests(unittest.TestCase):
    def setUp(self):
        self.manifest = {
            "listing_ref": "listing-1",
            "strategy_ref": "strategy-1",
            "strategy_version_ref": "strategy-version-1",
            "artifact_digest": "sha256:" + "a" * 64,
            "tenant_ref": "tenant-a",
            "workspace_ref": "workspace-a",
            "owner_ref": "owner-a",
            "environment": "paper-simulation",
            "distribution_mode": "PAPER_ONLY",
            "audience": "WORKSPACE_ONLY",
            "execution_authority": False,
            "license_ref": "license-1",
            "license_version": "license-v1",
            "allowed_geographies": ["UG", "GB"],
            "risk_disclosure_ref": "risk-disclosure-1",
            "backtest_evidence_ref": "backtest-1",
            "status": "DRAFT",
            "version": 1,
            "created_at": "2026-12-24T10:00:00Z",
            "events": [],
        }

    def transition(self, manifest, action, **kwargs):
        args = {
            "action": action,
            "event_ref": f"event-{manifest['version'] + 1}",
            "actor_ref": "owner-a",
            "reason": "Governance review action",
            "event_at": "2026-12-24T10:01:00Z",
            "expected_version": manifest["version"],
        }
        args.update(kwargs)
        return apply_paper_strategy_listing_transition(manifest, **args)

    def test_validates_detached_workspace_only_paper_manifest(self):
        result = validate_paper_strategy_listing_manifest(
            self.manifest, tenant_ref="tenant-a", workspace_ref="workspace-a")
        self.assertEqual(result, self.manifest)
        self.assertIsNot(result, self.manifest)

    def test_rejects_scope_digest_geography_and_live_distribution(self):
        for field, value in (("tenant_ref", "tenant-b"), ("workspace_ref", "workspace-b")):
            with self.subTest(field=field), self.assertRaises(PermissionError):
                validate_paper_strategy_listing_manifest(
                    {**self.manifest, field: value},
                    tenant_ref="tenant-a", workspace_ref="workspace-a")
        for field, value in (
            ("artifact_digest", "sha256:bad"),
            ("allowed_geographies", ["UG", "UG"]),
            ("distribution_mode", "LIVE"),
            ("audience", "PUBLIC"),
            ("execution_authority", True),
            ("environment", "production"),
        ):
            with self.subTest(field=field), self.assertRaises(ValueError):
                validate_paper_strategy_listing_manifest(
                    {**self.manifest, field: value},
                    tenant_ref="tenant-a", workspace_ref="workspace-a")

    def test_submit_and_independently_approve_listing(self):
        submitted = self.transition(self.manifest, "SUBMIT_FOR_REVIEW")
        self.assertEqual(submitted["status"], "REVIEW_PENDING")
        approved = self.transition(
            submitted, "APPROVE", actor_ref="reviewer-1",
            approver_ref="compliance-approver",
            approval_ref="approval-1",
            evidence_refs=["backtest-review-1", "risk-review-1"])
        self.assertEqual(approved["status"], "APPROVED")
        self.assertEqual(approved["version"], 3)
        self.assertEqual(approved["approved_by_ref"], "compliance-approver")
        self.assertEqual(self.manifest["status"], "DRAFT")

    def test_approval_requires_evidence_and_independent_approver(self):
        submitted = self.transition(self.manifest, "SUBMIT_FOR_REVIEW")
        with self.assertRaisesRegex(ValueError, "evidence"):
            self.transition(submitted, "APPROVE", actor_ref="reviewer-1",
                            approver_ref="compliance-approver",
                            approval_ref="approval-1")
        with self.assertRaises(PermissionError):
            self.transition(submitted, "APPROVE", actor_ref="reviewer-1",
                            approver_ref="owner-a", approval_ref="approval-1",
                            evidence_refs=["evidence-1"])
        with self.assertRaises(PermissionError):
            self.transition(submitted, "APPROVE", actor_ref="reviewer-1",
                            approver_ref="reviewer-1", approval_ref="approval-1",
                            evidence_refs=["evidence-1"])

    def test_suspend_reinstate_and_retire_transitions(self):
        submitted = self.transition(self.manifest, "SUBMIT_FOR_REVIEW")
        approved = self.transition(
            submitted, "APPROVE", actor_ref="reviewer-1",
            approver_ref="compliance-approver", approval_ref="approval-1",
            evidence_refs=["review-evidence-1"])
        suspended = self.transition(approved, "SUSPEND", actor_ref="risk-operator")
        self.assertEqual(suspended["status"], "SUSPENDED")
        reinstated = self.transition(
            suspended, "REINSTATE", actor_ref="reviewer-2",
            approver_ref="independent-approver", approval_ref="approval-2",
            evidence_refs=["retest-evidence-1"])
        self.assertEqual(reinstated["status"], "APPROVED")
        retired = self.transition(reinstated, "RETIRE", actor_ref="owner-a")
        self.assertEqual(retired["status"], "RETIRED")
        with self.assertRaisesRegex(ValueError, "not allowed"):
            self.transition(retired, "SUBMIT_FOR_REVIEW")

    def test_rejects_stale_versions_duplicate_events_and_naive_timestamps(self):
        with self.assertRaisesRegex(ValueError, "version conflict"):
            self.transition(self.manifest, "SUBMIT_FOR_REVIEW", expected_version=2)
        with self.assertRaisesRegex(ValueError, "include a timezone"):
            self.transition(self.manifest, "SUBMIT_FOR_REVIEW",
                            event_at="2026-12-24T10:01:00")
        submitted = self.transition(self.manifest, "SUBMIT_FOR_REVIEW")
        with self.assertRaisesRegex(ValueError, "already been used"):
            self.transition(submitted, "SUSPEND", event_ref="event-2")

    def test_listing_must_remain_non_executable_after_creation(self):
        changed = copy.deepcopy(self.manifest)
        changed["execution_authority"] = True
        with self.assertRaisesRegex(ValueError, "cannot grant execution authority"):
            self.transition(changed, "SUBMIT_FOR_REVIEW")


if __name__ == "__main__":
    unittest.main()
