"""Paper-only settlement instruction lifecycle foundation for OQ-20.

This state machine records synthetic workflow evidence only. It never moves
funds, calls a payment rail, releases custody assets or settles a real trade.
"""
from __future__ import annotations

from copy import deepcopy
from datetime import date, datetime
import re
from decimal import Decimal, InvalidOperation


_AMOUNT = re.compile(r"^(0|[1-9][0-9]*)(\.[0-9]+)?$")
_CURRENCY = re.compile(r"^[A-Z]{3}$")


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


def _amount(value: object) -> str:
    if not isinstance(value, str) or not _AMOUNT.fullmatch(value):
        raise ValueError("amount must be a positive canonical decimal string")
    try:
        parsed = Decimal(value)
    except InvalidOperation as exc:
        raise ValueError("amount is invalid") from exc
    if not parsed.is_finite() or parsed <= 0:
        raise ValueError("amount must be finite and greater than zero")
    return format(parsed, "f")


def create_paper_settlement_instruction(
    *,
    instruction_ref: str,
    tenant_ref: str,
    workspace_ref: str,
    account_scope_ref: str,
    source_trade_ref: str,
    amount: str,
    currency: str,
    settlement_date: str,
    created_at: str,
) -> dict:
    """Create a scoped synthetic settlement instruction in DRAFT status."""
    fields = {
        "instruction_ref": instruction_ref,
        "tenant_ref": tenant_ref,
        "workspace_ref": workspace_ref,
        "account_scope_ref": account_scope_ref,
        "source_trade_ref": source_trade_ref,
    }
    normalized = {key: _required(value, key) for key, value in fields.items()}
    normalized_amount = _amount(amount)
    if not isinstance(currency, str) or not _CURRENCY.fullmatch(currency):
        raise ValueError("currency must be a three-letter uppercase ISO-style code")
    if not isinstance(settlement_date, str):
        raise ValueError("settlement_date must be an ISO calendar date")
    try:
        date.fromisoformat(settlement_date)
    except ValueError as exc:
        raise ValueError("settlement_date must be an ISO calendar date") from exc
    created_at = _timestamp(created_at, "created_at")
    return {
        **normalized,
        "financial_domain": "paper-simulation",
        "amount": normalized_amount,
        "currency": currency,
        "settlement_date": settlement_date,
        "status": "DRAFT",
        "version": 1,
        "created_at": created_at,
        "events": [],
    }


def transition_paper_settlement_instruction(
    instruction: dict,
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
    """Return a new instruction version after validating a permitted transition.

    APPROVE requires an independent approver and approval evidence. SUBMIT,
    CONFIRM and FAIL require explicit external evidence references. These
    references are recorded, not independently authenticated by this module.
    """
    if not isinstance(instruction, dict):
        raise ValueError("instruction must be an object")
    if instruction.get("financial_domain") != "paper-simulation":
        raise ValueError("settlement lifecycle is restricted to paper-simulation")
    for field in (
        "instruction_ref", "tenant_ref", "workspace_ref", "account_scope_ref",
        "source_trade_ref",
    ):
        _required(instruction.get(field), field)
    _amount(instruction.get("amount"))
    if not isinstance(instruction.get("currency"), str) or not _CURRENCY.fullmatch(instruction["currency"]):
        raise ValueError("currency is invalid")
    if type(expected_version) is not int or expected_version < 1:
        raise ValueError("expected_version must be a positive integer")
    if type(instruction.get("version")) is not int or instruction["version"] != expected_version:
        raise ValueError("settlement instruction version conflict")

    action = _required(action, "action")
    event_ref = _required(event_ref, "event_ref")
    actor_ref = _required(actor_ref, "actor_ref")
    reason = _required(reason, "reason")
    if len(reason) > 2000:
        raise ValueError("reason must not exceed 2000 characters")
    event_at = _timestamp(event_at, "event_at")
    if not isinstance(evidence_refs, (list, type(None))):
        raise ValueError("evidence_refs must be a list")
    evidence_refs = [] if evidence_refs is None else evidence_refs
    normalized_evidence = [_required(ref, "evidence_ref") for ref in evidence_refs]
    if len(normalized_evidence) != len(set(normalized_evidence)):
        raise ValueError("evidence_refs must be unique")

    events = instruction.get("events")
    if not isinstance(events, list) or any(not isinstance(item, dict) for item in events):
        raise ValueError("stored events must be a list of objects")
    if event_ref in {item.get("event_ref") for item in events}:
        raise ValueError("event_ref has already been used")

    current = instruction.get("status")
    event = {
        "event_ref": event_ref,
        "action": action,
        "actor_ref": actor_ref,
        "reason": reason,
        "event_at": event_at,
        "evidence_refs": normalized_evidence,
    }
    transitions = {
        ("VALIDATE", "DRAFT"): "VALIDATED",
        ("APPROVE", "VALIDATED"): "APPROVED",
        ("SUBMIT", "APPROVED"): "SUBMITTED",
        ("CONFIRM", "SUBMITTED"): "SETTLED",
        ("FAIL", "SUBMITTED"): "FAILED",
        ("CANCEL", "DRAFT"): "CANCELLED",
        ("CANCEL", "VALIDATED"): "CANCELLED",
        ("CANCEL", "APPROVED"): "CANCELLED",
    }
    next_status = transitions.get((action, current))
    if next_status is None:
        raise ValueError(f"action {action} is not allowed from status {current}")

    if action == "APPROVE":
        approver_ref = _required(approver_ref, "approver_ref")
        approval_ref = _required(approval_ref, "approval_ref")
        if approver_ref == actor_ref:
            raise PermissionError("settlement approval requires an independent approver")
        event.update({"approver_ref": approver_ref, "approval_ref": approval_ref})
    if action in {"SUBMIT", "CONFIRM", "FAIL"} and not normalized_evidence:
        raise ValueError(f"{action} requires at least one evidence reference")

    updated = deepcopy(instruction)
    updated["status"] = next_status
    updated["version"] = expected_version + 1
    updated["events"].append(event)
    return updated
