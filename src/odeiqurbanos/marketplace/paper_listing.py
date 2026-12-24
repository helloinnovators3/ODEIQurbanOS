"""Governance validation for non-executable paper strategy listings.

This foundation validates immutable listing metadata and review transitions.
It does not publish, sell, license, execute or distribute a strategy artifact.
"""
from __future__ import annotations

from copy import deepcopy
from datetime import datetime
import re


_DIGEST = re.compile(r"^sha256:[0-9a-f]{64}$")
_STATUSES = {"DRAFT", "REVIEW_PENDING", "APPROVED", "SUSPENDED", "RETIRED"}


def _required(value: object, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} is required")
    return value


def _timestamp(value: object, field: str) -> str:
    raw = _required(value, field)
    try:
        parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field} must be an ISO-8601 timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field} must include a timezone")
    return raw


def validate_paper_strategy_listing_manifest(
    manifest: dict, *, tenant_ref: str, workspace_ref: str
) -> dict:
    """Validate and return a detached copy of a workspace-only paper listing."""
    if not isinstance(manifest, dict):
        raise ValueError("manifest must be an object")
    for field, expected in (("tenant_ref", tenant_ref), ("workspace_ref", workspace_ref)):
        _required(expected, field)
        if manifest.get(field) != expected:
            raise PermissionError(f"listing {field} scope mismatch")
    for field in (
        "listing_ref", "strategy_ref", "strategy_version_ref", "owner_ref",
        "license_ref", "license_version", "risk_disclosure_ref",
        "backtest_evidence_ref",
    ):
        _required(manifest.get(field), field)
    digest = manifest.get("artifact_digest")
    if not isinstance(digest, str) or not _DIGEST.fullmatch(digest):
        raise ValueError("artifact_digest must be a canonical sha256 digest")
    if manifest.get("environment") != "paper-simulation":
        raise ValueError("marketplace listing is restricted to paper-simulation")
    if manifest.get("distribution_mode") != "PAPER_ONLY":
        raise ValueError("distribution_mode must be PAPER_ONLY")
    if manifest.get("audience") != "WORKSPACE_ONLY":
        raise ValueError("audience must be WORKSPACE_ONLY")
    if manifest.get("execution_authority") is not False:
        raise ValueError("marketplace listing cannot grant execution authority")
    geographies = manifest.get("allowed_geographies")
    if (not isinstance(geographies, list) or not geographies
            or any(not isinstance(code, str) or not re.fullmatch(r"[A-Z]{2}", code)
                   for code in geographies)
            or len(geographies) != len(set(geographies))):
        raise ValueError("allowed_geographies must be unique ISO alpha-2 codes")
    if manifest.get("status") not in _STATUSES:
        raise ValueError("listing status is invalid")
    if type(manifest.get("version")) is not int or manifest["version"] < 1:
        raise ValueError("listing version must be a positive integer")
    _timestamp(manifest.get("created_at"), "created_at")
    events = manifest.get("events")
    if not isinstance(events, list) or any(not isinstance(event, dict) for event in events):
        raise ValueError("listing events must be a list of objects")
    if manifest["status"] == "APPROVED":
        _required(manifest.get("approval_ref"), "approval_ref")
        approver = _required(manifest.get("approved_by_ref"), "approved_by_ref")
        if approver == manifest["owner_ref"]:
            raise PermissionError("listing approval must be independent of its owner")
        _timestamp(manifest.get("approved_at"), "approved_at")
    return deepcopy(manifest)


def apply_paper_strategy_listing_transition(
    manifest: dict,
    *,
    action: str,
    event_ref: str,
    actor_ref: str,
    reason: str,
    event_at: str,
    expected_version: int,
    evidence_refs: list[str] | None = None,
    approver_ref: str | None = None,
    approval_ref: str | None = None,
) -> dict:
    """Apply one versioned review transition without mutating the input."""
    if not isinstance(manifest, dict):
        raise ValueError("manifest must be an object")
    manifest = validate_paper_strategy_listing_manifest(
        manifest, tenant_ref=manifest.get("tenant_ref"),
        workspace_ref=manifest.get("workspace_ref"),
    )
    if manifest.get("environment") != "paper-simulation":
        raise ValueError("marketplace listing is restricted to paper-simulation")
    if manifest.get("distribution_mode") != "PAPER_ONLY" or manifest.get("execution_authority") is not False:
        raise ValueError("listing must remain non-executable and paper-only")
    if type(expected_version) is not int or expected_version < 1:
        raise ValueError("expected_version must be a positive integer")
    if type(manifest.get("version")) is not int or manifest["version"] != expected_version:
        raise ValueError("listing version conflict")
    action = _required(action, "action")
    actor_ref = _required(actor_ref, "actor_ref")
    event_ref = _required(event_ref, "event_ref")
    reason = _required(reason, "reason")
    if len(reason) > 2000:
        raise ValueError("reason must not exceed 2000 characters")
    event_at = _timestamp(event_at, "event_at")
    evidence_refs = [] if evidence_refs is None else evidence_refs
    if not isinstance(evidence_refs, list):
        raise ValueError("evidence_refs must be a list")
    evidence = [_required(ref, "evidence_ref") for ref in evidence_refs]
    if len(evidence) != len(set(evidence)):
        raise ValueError("evidence_refs must be unique")
    events = manifest.get("events")
    if not isinstance(events, list) or any(not isinstance(event, dict) for event in events):
        raise ValueError("listing events must be a list of objects")
    if event_ref in {event.get("event_ref") for event in events}:
        raise ValueError("event_ref has already been used")

    status = manifest.get("status")
    next_status = None
    event = {
        "event_ref": event_ref,
        "action": action,
        "actor_ref": actor_ref,
        "reason": reason,
        "event_at": event_at,
        "evidence_refs": evidence,
    }
    approval = None
    if action == "SUBMIT_FOR_REVIEW" and status == "DRAFT":
        next_status = "REVIEW_PENDING"
    elif action == "APPROVE" and status == "REVIEW_PENDING":
        if not evidence:
            raise ValueError("approval requires evidence references")
        approver_ref = _required(approver_ref, "approver_ref")
        approval_ref = _required(approval_ref, "approval_ref")
        if approver_ref == manifest.get("owner_ref") or approver_ref == actor_ref:
            raise PermissionError("listing approval requires an independent approver")
        approval = {
            "approval_ref": approval_ref,
            "approved_by_ref": approver_ref,
            "approved_at": event_at,
        }
        next_status = "APPROVED"
    elif action == "SUSPEND" and status == "APPROVED":
        next_status = "SUSPENDED"
    elif action == "REINSTATE" and status == "SUSPENDED":
        if not evidence:
            raise ValueError("reinstatement requires evidence references")
        approver_ref = _required(approver_ref, "approver_ref")
        approval_ref = _required(approval_ref, "approval_ref")
        if approver_ref == manifest.get("owner_ref") or approver_ref == actor_ref:
            raise PermissionError("reinstatement requires an independent approver")
        approval = {
            "approval_ref": approval_ref,
            "approved_by_ref": approver_ref,
            "approved_at": event_at,
        }
        next_status = "APPROVED"
    elif action == "RETIRE" and status in {"DRAFT", "REVIEW_PENDING", "APPROVED", "SUSPENDED"}:
        next_status = "RETIRED"
    else:
        raise ValueError(f"action {action} is not allowed from status {status}")

    updated = deepcopy(manifest)
    updated["status"] = next_status
    updated["version"] = expected_version + 1
    updated["events"].append(event)
    if approval:
        updated.update(approval)
    return updated
