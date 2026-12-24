"""Fail-closed, deterministic paper-order risk policy evaluator.

This is a policy foundation, not a production risk engine. It never routes orders.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
import re

_DIGEST = re.compile(r"^sha256:[a-f0-9]{64}$")
_DECIMAL = re.compile(r"^(0|[1-9][0-9]*)(\\.[0-9]+)?$")


def _decimal(value: object, field: str) -> Decimal:
    if not isinstance(value, str):
        raise ValueError(f"{field} must be a decimal string")
    if not _DECIMAL.fullmatch(value):
        raise ValueError(f"{field} must use the contract decimal format")
    try:
        number = Decimal(value)
    except InvalidOperation as exc:
        raise ValueError(f"{field} is invalid") from exc
    if not number.is_finite() or number <= 0:
        raise ValueError(f"{field} must be finite and positive")
    return number


def evaluate_paper_risk(
    intent: dict,
    policy: dict,
    *,
    trusted_tenant_ref: str,
    trusted_workspace_ref: str,
    decision_ref: str,
    nonce: str,
    audit_ref: str,
    risk_service_ref: str = "odeiqurbanos-paper-risk-foundation",
    now: datetime | None = None,
    ttl_seconds: int = 30,
) -> dict:
    """Return an IndependentRiskDecision envelope bound to one exact paper intent.

    Invalid scope, provenance, policy or order values always produce REJECT.
    Required decision/audit identifiers are caller supplied; this function does
    not pretend to persist an audit record or provide cryptographic randomness.
    """
    if not isinstance(intent, dict) or not isinstance(policy, dict):
        raise ValueError("intent and policy must be objects")
    for name, value in (("trusted_tenant_ref", trusted_tenant_ref),
                        ("trusted_workspace_ref", trusted_workspace_ref),
                        ("decision_ref", decision_ref), ("nonce", nonce),
                        ("audit_ref", audit_ref), ("risk_service_ref", risk_service_ref)):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{name} is required")
    if isinstance(ttl_seconds, bool) or not isinstance(ttl_seconds, int) or ttl_seconds <= 0:
        raise ValueError("ttl_seconds must be a positive integer")
    current = now or datetime.now(timezone.utc)
    if current.tzinfo is None or current.utcoffset() is None:
        raise ValueError("now must be timezone-aware")
    current = current.astimezone(timezone.utc)

    reasons: list[str] = []
    payload = intent.get("payload") if isinstance(intent.get("payload"), dict) else {}
    if intent.get("message_type") != "PaperOrderIntent":
        reasons.append("UNSUPPORTED_MESSAGE_TYPE")
    if intent.get("environment") != "paper-simulation":
        reasons.append("PAPER_ENVIRONMENT_REQUIRED")
    if intent.get("tenant_ref") != trusted_tenant_ref or intent.get("workspace_ref") != trusted_workspace_ref:
        reasons.append("TRUSTED_SCOPE_MISMATCH")
    provenance = intent.get("provenance")
    if (not isinstance(provenance, dict) or provenance.get("synthetic") is not True
            or not isinstance(provenance.get("source"), str) or not provenance.get("source").strip()):
        reasons.append("SYNTHETIC_PROVENANCE_REQUIRED")

    digest = payload.get("intent_digest")
    account_scope = payload.get("account_scope_ref")
    instrument = payload.get("instrument_ref")
    if not isinstance(digest, str) or not _DIGEST.fullmatch(digest):
        reasons.append("INVALID_INTENT_DIGEST")
    if not isinstance(account_scope, str) or not account_scope.strip():
        reasons.append("ACCOUNT_SCOPE_REQUIRED")
    if not isinstance(instrument, str) or not instrument.strip():
        reasons.append("INSTRUMENT_REQUIRED")

    try:
        quantity = _decimal(payload.get("quantity"), "quantity")
        price_value = payload.get("limit_price")
        price = _decimal(price_value, "limit_price")
    except ValueError:
        quantity = price = None
        reasons.append("INVALID_ORDER_SIZE_OR_PRICE")

    if payload.get("side") not in {"buy", "sell"}:
        reasons.append("INVALID_ORDER_SIDE")
    if payload.get("order_type") != "limit":
        reasons.append("REFERENCE_PRICE_REQUIRED")

    try:
        max_quantity = _decimal(policy.get("max_order_quantity"), "max_order_quantity")
        max_notional = _decimal(policy.get("max_order_notional"), "max_order_notional")
    except ValueError:
        max_quantity = max_notional = None
        reasons.append("INVALID_RISK_POLICY_LIMITS")
    allowed = policy.get("allowed_instruments")
    if not isinstance(allowed, list) or not allowed or any(not isinstance(item, str) or not item for item in allowed):
        reasons.append("INVALID_INSTRUMENT_ALLOWLIST")
    elif instrument not in allowed:
        reasons.append("INSTRUMENT_NOT_ALLOWED")

    if quantity is not None and max_quantity is not None and quantity > max_quantity:
        reasons.append("MAX_ORDER_QUANTITY_EXCEEDED")
    if quantity is not None and price is not None and max_notional is not None and quantity * price > max_notional:
        reasons.append("MAX_ORDER_NOTIONAL_EXCEEDED")

    if not isinstance(policy.get("policy_version"), str) or not policy["policy_version"].strip():
        reasons.append("POLICY_VERSION_REQUIRED")

    outcome = "APPROVE_PAPER" if not reasons else "REJECT"
    issued_at = current.isoformat().replace("+00:00", "Z")
    expires_at = (current + timedelta(seconds=ttl_seconds)).isoformat().replace("+00:00", "Z")
    return {
        "schema_version": "1.0.0",
        "message_id": decision_ref,
        "message_type": "IndependentRiskDecision",
        "occurred_at": issued_at,
        "recorded_at": issued_at,
        "correlation_id": str(intent.get("correlation_id") or decision_ref),
        "causation_id": intent.get("message_id"),
        "tenant_ref": trusted_tenant_ref,
        "workspace_ref": trusted_workspace_ref,
        "environment": "paper-simulation",
        "actor_ref": risk_service_ref,
        "idempotency_key": f"risk:{decision_ref}",
        "data_classification": "internal",
        "provenance": {"source": risk_service_ref, "synthetic": True},
        "payload": {
            "decision_ref": decision_ref,
            "policy_version": str(policy.get("policy_version") or "UNVERSIONED"),
            "intent_digest": digest if isinstance(digest, str) else "sha256:" + "0" * 64,
            "account_scope_ref": account_scope if isinstance(account_scope, str) else "invalid-scope",
            "outcome": outcome,
            "reason_codes": reasons,
            "issued_at": issued_at,
            "expires_at": expires_at,
            "nonce": nonce,
            "risk_service_ref": risk_service_ref,
            "audit_ref": audit_ref,
        },
    }
