"""Append-only disposition state machine for synthetic paper reconciliation breaks.

This module records operator decisions only. It never changes source balances,
posts journals, alters reconciliation results, or clears a break automatically.
"""
from __future__ import annotations

from copy import deepcopy
from datetime import datetime


_RESOLUTION_CODES = {
    "SOURCE_CORRECTED",
    "TIMING_DIFFERENCE_EXPLAINED",
    "MAPPING_CORRECTED",
    "APPROVED_TOLERANCE",
    "OTHER_APPROVED",
}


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


def create_paper_reconciliation_breaks(
    reconciliation_result: dict,
    *,
    break_references: list[dict],
    tenant_ref: str,
    workspace_ref: str,
    account_scope_ref: str,
    created_at: str,
) -> list[dict]:
    """Create one review record for each BREAK comparison.

    Every break reference is supplied by the caller and bound one-to-one to
    the immutable comparison identity. Matched comparisons are not converted
    into break records.
    """
    for field, value in (
        ("tenant_ref", tenant_ref),
        ("workspace_ref", workspace_ref),
        ("account_scope_ref", account_scope_ref),
    ):
        _required(value, field)
    created_at = _timestamp(created_at, "created_at")
    if not isinstance(reconciliation_result, dict):
        raise ValueError("reconciliation_result must be an object")
    if reconciliation_result.get("financial_domain") != "paper-simulation":
        raise ValueError("break management is restricted to paper-simulation")
    if reconciliation_result.get("status") != "BREAKS":
        raise ValueError("reconciliation result must contain breaks")
    for field, expected in (
        ("tenant_ref", tenant_ref),
        ("workspace_ref", workspace_ref),
        ("account_scope_ref", account_scope_ref),
    ):
        if reconciliation_result.get(field) != expected:
            raise PermissionError(f"reconciliation {field} mismatch")
    run_ref = _required(reconciliation_result.get("run_ref"), "run_ref")
    snapshot_ref = _required(reconciliation_result.get("portfolio_snapshot_ref"), "portfolio_snapshot_ref")
    ledger_ref = _required(reconciliation_result.get("ledger_snapshot_ref"), "ledger_snapshot_ref")
    as_of = _timestamp(reconciliation_result.get("as_of"), "reconciliation as_of")
    comparisons = reconciliation_result.get("comparisons")
    if not isinstance(comparisons, list) or not comparisons:
        raise ValueError("reconciliation comparisons must be a non-empty list")
    comparison_count = reconciliation_result.get("comparison_count")
    break_count = reconciliation_result.get("break_count")
    if type(comparison_count) is not int or comparison_count != len(comparisons):
        raise ValueError("comparison_count does not match comparisons")
    if type(break_count) is not int or break_count < 1:
        raise ValueError("break_count must be a positive integer")
    if any(not isinstance(item, dict) for item in comparisons):
        raise ValueError("every reconciliation comparison must be an object")
    mapping_refs = []
    for item in comparisons:
        mapping_refs.append(_required(item.get("mapping_ref"), "comparison mapping_ref"))
        if item.get("status") not in {"MATCHED", "BREAK"}:
            raise ValueError("comparison status must be MATCHED or BREAK")
    if len(mapping_refs) != len(set(mapping_refs)):
        raise ValueError("comparison mapping references must be unique")
    break_comparisons = [item for item in comparisons if item["status"] == "BREAK"]
    actual_break_count = len(break_comparisons)
    if actual_break_count != break_count:
        raise ValueError("break_count does not match BREAK comparisons")
    if not break_comparisons:
        raise ValueError("at least one BREAK comparison is required")
    if not isinstance(break_references, list):
        raise ValueError("break_references must be a list")

    reference_by_mapping: dict[str, str] = {}
    used_refs: set[str] = set()
    for item in break_references:
        if not isinstance(item, dict):
            raise ValueError("break reference mapping must be an object")
        mapping_ref = _required(item.get("mapping_ref"), "mapping_ref")
        break_ref = _required(item.get("break_ref"), "break_ref")
        if mapping_ref in reference_by_mapping or break_ref in used_refs:
            raise ValueError("mapping and break references must be unique")
        reference_by_mapping[mapping_ref] = break_ref
        used_refs.add(break_ref)

    expected_mappings = set()
    records = []
    for comparison in break_comparisons:
        mapping_ref = _required(comparison.get("mapping_ref"), "comparison mapping_ref")
        if mapping_ref in expected_mappings:
            raise ValueError("BREAK comparison mapping references must be unique")
        expected_mappings.add(mapping_ref)
        if mapping_ref not in reference_by_mapping:
            raise ValueError("every BREAK comparison requires an explicit break_ref")
        records.append({
            "break_ref": reference_by_mapping[mapping_ref],
            "run_ref": run_ref,
            "mapping_ref": mapping_ref,
            "tenant_ref": tenant_ref,
            "workspace_ref": workspace_ref,
            "account_scope_ref": account_scope_ref,
            "financial_domain": "paper-simulation",
            "portfolio_snapshot_ref": snapshot_ref,
            "ledger_snapshot_ref": ledger_ref,
            "as_of": as_of,
            "comparison": deepcopy(comparison),
            "status": "OPEN",
            "version": 1,
            "created_at": created_at,
            "events": [],
        })
    if expected_mappings != set(reference_by_mapping):
        raise ValueError("break references must match BREAK comparisons exactly")
    return records


def apply_paper_reconciliation_break_disposition(
    break_record: dict,
    *,
    action: str,
    event_ref: str,
    actor_ref: str,
    reason: str,
    event_at: str,
    expected_version: int,
    evidence_refs: list[str] | None = None,
    resolution_code: str | None = None,
    approver_ref: str | None = None,
    approval_ref: str | None = None,
) -> dict:
    """Return a new version of a break record with one validated event.

    RESOLVE requires evidence and a distinct approver with an explicit approval
    reference. REOPEN returns a resolved break to UNDER_REVIEW. No action
    modifies the source reconciliation comparison or underlying financial data.
    """
    if not isinstance(break_record, dict):
        raise ValueError("break_record must be an object")
    if break_record.get("financial_domain") != "paper-simulation":
        raise ValueError("break management is restricted to paper-simulation")
    _required(break_record.get("break_ref"), "break_ref")
    _required(break_record.get("tenant_ref"), "tenant_ref")
    _required(break_record.get("workspace_ref"), "workspace_ref")
    _required(break_record.get("account_scope_ref"), "account_scope_ref")
    if break_record.get("comparison", {}).get("status") != "BREAK":
        raise ValueError("only a BREAK comparison can be dispositioned")
    if type(expected_version) is not int or expected_version < 1:
        raise ValueError("expected_version must be a positive integer")
    if type(break_record.get("version")) is not int or break_record["version"] != expected_version:
        raise ValueError("break record version conflict")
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
    normalized_evidence = []
    for ref in evidence_refs:
        normalized_evidence.append(_required(ref, "evidence_ref"))
    if len(normalized_evidence) != len(set(normalized_evidence)):
        raise ValueError("evidence_refs must be unique")

    events = break_record.get("events")
    if not isinstance(events, list):
        raise ValueError("break record events must be a list")
    if any(not isinstance(event, dict) for event in events):
        raise ValueError("stored break events must be objects")
    if event_ref in {event.get("event_ref") for event in events}:
        raise ValueError("event_ref has already been used")

    created_at = _timestamp(break_record.get("created_at"), "created_at")
    previous_instant = datetime.fromisoformat(created_at.replace("Z", "+00:00"))
    for stored_event in events:
        stored_at = _timestamp(stored_event.get("event_at"), "stored event_at")
        stored_instant = datetime.fromisoformat(stored_at.replace("Z", "+00:00"))
        if stored_instant < previous_instant:
            raise ValueError("stored break event timestamps are not chronological")
        previous_instant = stored_instant
    current_instant = datetime.fromisoformat(event_at.replace("Z", "+00:00"))
    if current_instant < previous_instant:
        raise ValueError("event timestamp cannot move backwards")

    current = break_record.get("status")
    next_status = None
    event = {
        "event_ref": event_ref,
        "action": action,
        "actor_ref": actor_ref,
        "reason": reason,
        "event_at": event_at,
        "evidence_refs": normalized_evidence,
    }
    if action == "ACKNOWLEDGE" and current == "OPEN":
        next_status = "UNDER_REVIEW"
    elif action == "RESOLVE" and current == "UNDER_REVIEW":
        if not normalized_evidence:
            raise ValueError("resolution requires at least one evidence reference")
        if resolution_code not in _RESOLUTION_CODES:
            raise ValueError("resolution_code is invalid")
        approver_ref = _required(approver_ref, "approver_ref")
        approval_ref = _required(approval_ref, "approval_ref")
        if approver_ref == actor_ref:
            raise PermissionError("break resolution requires an independent approver")
        event.update({
            "resolution_code": resolution_code,
            "approver_ref": approver_ref,
            "approval_ref": approval_ref,
        })
        next_status = "RESOLVED"
    elif action == "REOPEN" and current == "RESOLVED":
        if not normalized_evidence:
            raise ValueError("reopening requires at least one evidence reference")
        next_status = "UNDER_REVIEW"
    else:
        raise ValueError(f"action {action} is not allowed from status {current}")

    updated = deepcopy(break_record)
    updated["status"] = next_status
    updated["version"] = expected_version + 1
    updated["events"].append(event)
    return updated
