"""Fail-closed consumer for versioned market-data rights decisions.

This evaluator consumes an upstream entitlement decision; it does not validate
provider contracts, grant data licences, retrieve market data or authorize
redistribution independently of the trusted rights authority.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


USES = {
    "display", "non_display_trading", "research", "backtest",
    "ai_inference", "ai_training", "derived_data", "redistribution", "export",
}
STATUSES = {"active", "expired", "unknown", "revoked"}


@dataclass(frozen=True)
class DataEntitlementResult:
    allowed: bool
    reason_codes: tuple[str, ...]
    entitlement_ref: str


def _instant(value: object, field: str) -> datetime:
    if not isinstance(value, str):
        raise ValueError(f"{field} must be an ISO-8601 timestamp")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field} must be a valid ISO-8601 timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field} must include a timezone")
    return parsed


def _nonempty(value: object, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} is required")
    return value


def evaluate_market_data_entitlement(
    message: dict,
    *,
    trusted_tenant_ref: str,
    trusted_workspace_ref: str,
    requested_provider_ref: str,
    requested_agreement_ref: str,
    requested_dataset_ref: str,
    requested_venue_ref: str | None,
    requested_subject_type: str,
    requested_subject_ref: str,
    requested_use: str,
    geography: str,
    now: datetime,
) -> DataEntitlementResult:
    """Evaluate one rights decision against authenticated request context."""
    if not isinstance(message, dict) or set(message) != {
        "schema_version", "message_type", "message_id", "occurred_at",
        "correlation_id", "tenant_ref", "workspace_ref", "environment",
        "actor_ref", "payload",
    }:
        raise ValueError("data entitlement envelope is invalid")
    if message["schema_version"] != "1.0.0" or message["message_type"] != "DataEntitlementDecision":
        raise ValueError("unsupported data entitlement contract")
    for field in ("message_id", "correlation_id", "tenant_ref", "workspace_ref", "actor_ref"):
        _nonempty(message[field], field)
    if not isinstance(message["environment"], str) or message["environment"] not in {
        "development", "test", "paper-simulation", "production"
    }:
        raise ValueError("unsupported environment")
    if message["tenant_ref"] != _nonempty(trusted_tenant_ref, "trusted_tenant_ref"):
        raise PermissionError("tenant scope mismatch")
    if message["workspace_ref"] != _nonempty(trusted_workspace_ref, "trusted_workspace_ref"):
        raise PermissionError("workspace scope mismatch")
    _instant(message["occurred_at"], "occurred_at")
    if not isinstance(now, datetime) or now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("now must be timezone-aware")

    payload = message["payload"]
    fields = {
        "entitlement_ref", "provider_ref", "agreement_ref", "dataset_ref",
        "venue_ref", "subject", "requested_use", "entitlement_status",
        "permitted_uses", "decision", "effective_from", "effective_until",
        "geography", "evidence_refs", "policy_version", "reason_codes",
    }
    if not isinstance(payload, dict) or set(payload) != fields:
        raise ValueError("data entitlement payload is invalid")
    entitlement_ref = _nonempty(payload["entitlement_ref"], "entitlement_ref")
    for field in ("provider_ref", "agreement_ref", "dataset_ref", "policy_version"):
        _nonempty(payload[field], field)
    if payload["venue_ref"] is not None:
        _nonempty(payload["venue_ref"], "venue_ref")
    subject = payload["subject"]
    if not isinstance(subject, dict) or set(subject) != {"subject_type", "subject_ref"}:
        raise ValueError("entitlement subject is invalid")
    if not isinstance(subject["subject_type"], str) or subject["subject_type"] not in {"user", "device", "service"}:
        raise ValueError("unsupported subject type")
    _nonempty(subject["subject_ref"], "subject_ref")
    if (not isinstance(payload["requested_use"], str) or payload["requested_use"] not in USES
            or not isinstance(requested_use, str) or requested_use not in USES):
        raise ValueError("unknown requested data use")
    if not isinstance(payload["entitlement_status"], str) or payload["entitlement_status"] not in STATUSES:
        raise ValueError("unknown entitlement status")
    if not isinstance(payload["decision"], str) or payload["decision"] not in {"allow", "deny"}:
        raise ValueError("unknown entitlement decision")
    for field, value in (
        ("requested_provider_ref", requested_provider_ref),
        ("requested_agreement_ref", requested_agreement_ref),
        ("requested_dataset_ref", requested_dataset_ref),
        ("requested_subject_type", requested_subject_type),
        ("requested_subject_ref", requested_subject_ref),
        ("geography", geography),
    ):
        _nonempty(value, field)
    if requested_venue_ref is not None:
        _nonempty(requested_venue_ref, "requested_venue_ref")

    permitted = payload["permitted_uses"]
    geography_rules = payload["geography"]
    evidence = payload["evidence_refs"]
    reasons = payload["reason_codes"]
    if (not isinstance(permitted, list)
            or any(not isinstance(item, str) or item not in USES for item in permitted)
            or len(set(permitted)) != len(permitted)):
        raise ValueError("permitted uses must be unique supported values")
    if (not isinstance(geography_rules, list) or not geography_rules
            or any(not isinstance(item, str) or len(item) < 2 for item in geography_rules)
            or len(set(geography_rules)) != len(geography_rules)):
        raise ValueError("geography must contain unique non-empty region codes")
    for values, field in ((evidence, "evidence_refs"), (reasons, "reason_codes")):
        if not isinstance(values, list) or not values or any(not isinstance(x, str) or not x.strip() for x in values):
            raise ValueError(f"{field} must contain non-empty strings")

    starts = _instant(payload["effective_from"], "effective_from")
    ends = _instant(payload["effective_until"], "effective_until") if payload["effective_until"] is not None else None
    if ends is not None and ends <= starts:
        raise ValueError("entitlement validity window is inverted")
    if payload["decision"] == "deny":
        return DataEntitlementResult(False, tuple(reasons), entitlement_ref)

    # An upstream allow is not portable to a different data object, subject or use.
    comparisons = (
        (payload["provider_ref"], requested_provider_ref, "provider_mismatch"),
        (payload["agreement_ref"], requested_agreement_ref, "agreement_mismatch"),
        (payload["dataset_ref"], requested_dataset_ref, "dataset_mismatch"),
        (payload["venue_ref"], requested_venue_ref, "venue_mismatch"),
        (subject["subject_type"], requested_subject_type, "subject_type_mismatch"),
        (subject["subject_ref"], requested_subject_ref, "subject_mismatch"),
        (payload["requested_use"], requested_use, "requested_use_mismatch"),
    )
    failed = [reason for actual, expected, reason in comparisons if actual != expected]
    if payload["entitlement_status"] != "active":
        failed.append("entitlement_not_active")
    if requested_use not in permitted:
        failed.append("requested_use_not_permitted")
    if now < starts or (ends is not None and now >= ends):
        failed.append("entitlement_outside_effective_window")
    if geography not in geography_rules and "*" not in geography_rules:
        failed.append("geography_not_permitted")
    if failed:
        return DataEntitlementResult(False, tuple(failed), entitlement_ref)
    return DataEntitlementResult(True, ("data_use_permitted",), entitlement_ref)
