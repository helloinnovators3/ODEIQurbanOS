"""Fail-closed evaluator for versioned subscription entitlement decisions.

This is a pure decision evaluator. It does not process payments, meter usage,
persist subscriptions, reserve quota atomically or create billing obligations.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class EntitlementResult:
    allowed: bool
    reason_codes: tuple[str, ...]
    quotas: tuple[dict, ...]


def _timestamp(value: object, field: str) -> datetime:
    if not isinstance(value, str):
        raise ValueError(f"{field} must be a timestamp string")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field} must be a valid timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field} must include a timezone")
    return parsed


def evaluate_entitlement(message: dict, *, trusted_tenant_ref: str,
                         trusted_workspace_ref: str, requested_feature: str,
                         geography: str, now: datetime,
                         usage: dict[str, int] | None = None) -> EntitlementResult:
    """Evaluate an entitlement decision against authenticated scope and usage."""
    if not isinstance(message, dict) or set(message) != {
        "schema_version", "message_type", "message_id", "occurred_at",
        "correlation_id", "tenant_ref", "workspace_ref", "environment",
        "actor_ref", "payload",
    }:
        raise ValueError("subscription entitlement envelope is invalid")
    if message["schema_version"] != "1.0.0" or message["message_type"] != "SubscriptionEntitlementDecision":
        raise ValueError("unsupported subscription entitlement contract")
    for field in ("message_id", "correlation_id", "tenant_ref", "workspace_ref", "actor_ref"):
        if not isinstance(message[field], str) or not message[field].strip():
            raise ValueError(f"{field} is required")
    if (not isinstance(message["environment"], str) or message["environment"] not in {"development", "test", "paper-simulation", "production"}):
        raise ValueError("unsupported environment")
    if message["tenant_ref"] != trusted_tenant_ref or message["workspace_ref"] != trusted_workspace_ref:
        raise PermissionError("entitlement decision does not match trusted tenant/workspace")
    if not isinstance(requested_feature, str) or not requested_feature.strip():
        raise ValueError("requested feature is required")
    if not isinstance(geography, str) or len(geography) < 2:
        raise ValueError("requested geography is required")
    if not isinstance(now, datetime) or now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("evaluation time must be timezone-aware")
    _timestamp(message["occurred_at"], "occurred_at")

    payload = message["payload"]
    fields = {
        "subscription_ref", "plan_ref", "billing_account_ref", "subscription_status",
        "decision", "requested_feature", "permitted_features", "quotas",
        "effective_from", "effective_until", "grace_until", "geography",
        "evidence_refs", "policy_version", "reason_codes",
    }
    if not isinstance(payload, dict) or set(payload) != fields:
        raise ValueError("subscription entitlement payload is invalid")
    for field in ("subscription_ref", "plan_ref", "policy_version", "requested_feature"):
        if not isinstance(payload[field], str) or not payload[field].strip():
            raise ValueError(f"{field} is required")
    if payload["billing_account_ref"] is not None and (
        not isinstance(payload["billing_account_ref"], str)
        or not payload["billing_account_ref"].strip()
    ):
        raise ValueError("billing_account_ref must be a non-empty string or null")
    if not isinstance(payload["decision"], str) or payload["decision"] not in {"allow", "deny"}:
        raise ValueError("unsupported entitlement decision")
    if (not isinstance(payload["subscription_status"], str) or payload["subscription_status"] not in {
        "trial", "active", "past_due", "suspended", "cancelled", "expired", "unknown"
    }):
        raise ValueError("unsupported subscription status")
    if (not isinstance(payload["permitted_features"], list)
            or any(not isinstance(x, str) or not x.strip() for x in payload["permitted_features"])
            or len(set(payload["permitted_features"])) != len(payload["permitted_features"])):
        raise ValueError("permitted features must be unique non-empty strings")
    if (not isinstance(payload["geography"], list) or not payload["geography"]
            or any(not isinstance(x, str) or len(x) < 2 for x in payload["geography"])
            or len(set(payload["geography"])) != len(payload["geography"])):
        raise ValueError("geography must contain unique valid region codes")
    if (not isinstance(payload["evidence_refs"], list) or not payload["evidence_refs"]
            or any(not isinstance(x, str) or not x.strip() for x in payload["evidence_refs"])
            or not isinstance(payload["reason_codes"], list) or not payload["reason_codes"]
            or any(not isinstance(x, str) or not x.strip() for x in payload["reason_codes"])):
        raise ValueError("evidence and reason codes are required")

    effective_from = _timestamp(payload["effective_from"], "effective_from")
    effective_until = (
        _timestamp(payload["effective_until"], "effective_until")
        if payload["effective_until"] is not None else None
    )
    if effective_until is not None and effective_until <= effective_from:
        raise ValueError("effective_until must follow effective_from")
    grace_until = (
        _timestamp(payload["grace_until"], "grace_until")
        if payload["grace_until"] is not None else None
    )
    if grace_until is not None and effective_until is not None and grace_until < effective_until:
        raise ValueError("grace_until cannot precede effective_until")

    quotas = payload["quotas"]
    if not isinstance(quotas, list):
        raise ValueError("quotas must be a list")
    seen = set()
    normalized_quotas = []
    for quota in quotas:
        if not isinstance(quota, dict) or set(quota) != {"quota_code", "limit", "period"}:
            raise ValueError("quota definition is invalid")
        code, limit, period = quota["quota_code"], quota["limit"], quota["period"]
        if not isinstance(code, str) or not code.strip() or code in seen:
            raise ValueError("quota codes must be unique non-empty strings")
        if isinstance(limit, bool) or not isinstance(limit, int) or limit < 0:
            raise ValueError("quota limit must be a non-negative integer")
        if not isinstance(period, str) or period not in {"hour", "day", "month", "billing_period", "concurrent", "unlimited"}:
            raise ValueError("unsupported quota period")
        seen.add(code)
        normalized_quotas.append({"quota_code": code, "limit": limit, "period": period})

    if usage is None:
        usage = {}
    if not isinstance(usage, dict):
        raise ValueError("usage must be a quota-code mapping")
    for key, value in usage.items():
        if not isinstance(key, str) or isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError("usage values must be non-negative integers")

    # An explicit upstream deny is never weakened by grace-period inference.
    if payload["decision"] != "allow":
        return EntitlementResult(False, tuple(payload["reason_codes"]), tuple(normalized_quotas))
    reasons = []
    if payload["subscription_status"] not in {"trial", "active"}:
        reasons.append("subscription_status_not_eligible")
    if payload["requested_feature"] != requested_feature:
        reasons.append("requested_feature_mismatch")
    if requested_feature not in payload["permitted_features"]:
        reasons.append("feature_not_permitted")
    if geography not in payload["geography"]:
        reasons.append("geography_not_permitted")
    if now < effective_from or (effective_until is not None and now >= effective_until):
        reasons.append("entitlement_outside_effective_window")
    if reasons:
        return EntitlementResult(False, tuple(dict.fromkeys(reasons)), tuple(normalized_quotas))

    for quota in normalized_quotas:
        if quota["period"] == "unlimited":
            continue
        if usage.get(quota["quota_code"], 0) >= quota["limit"]:
            reasons.append("quota_exhausted:" + quota["quota_code"])
    if reasons:
        return EntitlementResult(False, tuple(reasons), tuple(normalized_quotas))
    return EntitlementResult(True, ("entitlement_permitted",), tuple(normalized_quotas))
