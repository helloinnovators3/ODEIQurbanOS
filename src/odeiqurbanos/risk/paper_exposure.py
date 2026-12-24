"""Fail-closed aggregate exposure checks for synthetic paper portfolios.

This deterministic evaluator is a risk-policy foundation, not a live risk
engine. It consumes explicitly scoped positions and trusted marks supplied by
the caller; it never routes orders or changes portfolio/ledger state.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
import re

_DECIMAL = re.compile(r"^(0|[1-9][0-9]*)(\\.[0-9]+)?$")


def _positive(value: object, field: str) -> Decimal:
    if not isinstance(value, str) or not _DECIMAL.fullmatch(value):
        raise ValueError(f"{field} must be a canonical positive decimal string")
    try:
        result = Decimal(value)
    except InvalidOperation as exc:
        raise ValueError(f"{field} is invalid") from exc
    if not result.is_finite() or result <= 0:
        raise ValueError(f"{field} must be finite and positive")
    return result


def _aware(value: object, field: str) -> datetime:
    if not isinstance(value, str):
        raise ValueError(f"{field} must be an ISO-8601 timestamp")
    try:
        result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field} must be a valid ISO-8601 timestamp") from exc
    if result.tzinfo is None or result.utcoffset() is None:
        raise ValueError(f"{field} must include a timezone")
    return result.astimezone(timezone.utc)


def evaluate_paper_exposure(
    snapshot: dict,
    policy: dict,
    *,
    trusted_tenant_ref: str,
    trusted_workspace_ref: str,
    trusted_account_scope_ref: str,
    now: datetime | None = None,
) -> dict:
    """Evaluate gross and per-instrument marked exposure in one currency.

    The snapshot must be a synthetic paper-only, identity-bound position
    snapshot with an explicit as-of time. No FX conversion is inferred.
    """
    if not isinstance(snapshot, dict) or not isinstance(policy, dict):
        raise ValueError("snapshot and policy must be objects")
    for field, value in (
        ("trusted_tenant_ref", trusted_tenant_ref),
        ("trusted_workspace_ref", trusted_workspace_ref),
        ("trusted_account_scope_ref", trusted_account_scope_ref),
    ):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field} is required")
    current = now or datetime.now(timezone.utc)
    if not isinstance(current, datetime) or current.tzinfo is None or current.utcoffset() is None:
        raise ValueError("now must be timezone-aware")
    current = current.astimezone(timezone.utc)

    reasons: list[str] = []
    if snapshot.get("environment") != "paper-simulation" or snapshot.get("financial_domain") != "paper-simulation":
        reasons.append("PAPER_ENVIRONMENT_REQUIRED")
    if (
        snapshot.get("tenant_ref") != trusted_tenant_ref
        or snapshot.get("workspace_ref") != trusted_workspace_ref
        or snapshot.get("account_scope_ref") != trusted_account_scope_ref
    ):
        reasons.append("TRUSTED_SCOPE_MISMATCH")
    if snapshot.get("synthetic") is not True:
        reasons.append("SYNTHETIC_PROVENANCE_REQUIRED")

    currency = snapshot.get("currency")
    if not isinstance(currency, str) or not re.fullmatch(r"[A-Z]{3}", currency):
        reasons.append("INVALID_CURRENCY")
    allowed_currencies = policy.get("allowed_currencies")
    if (
        not isinstance(allowed_currencies, list)
        or not allowed_currencies
        or any(not isinstance(item, str) or not re.fullmatch(r"[A-Z]{3}", item) for item in allowed_currencies)
    ):
        reasons.append("INVALID_CURRENCY_POLICY")
    elif currency not in allowed_currencies:
        reasons.append("CURRENCY_NOT_ALLOWED")

    try:
        as_of = _aware(snapshot.get("as_of"), "as_of")
        max_age = policy.get("max_snapshot_age_seconds")
        if isinstance(max_age, bool) or not isinstance(max_age, int) or max_age < 0:
            raise ValueError("max_snapshot_age_seconds must be a non-negative integer")
        if as_of > current:
            reasons.append("FUTURE_SNAPSHOT")
        elif current - as_of > timedelta(seconds=max_age):
            reasons.append("STALE_SNAPSHOT")
    except ValueError:
        as_of = None
        reasons.append("INVALID_SNAPSHOT_TIME")

    try:
        max_gross = _positive(policy.get("max_gross_exposure"), "max_gross_exposure")
        max_instrument = _positive(policy.get("max_instrument_exposure"), "max_instrument_exposure")
    except ValueError:
        max_gross = max_instrument = None
        reasons.append("INVALID_EXPOSURE_LIMITS")

    positions = snapshot.get("positions")
    if not isinstance(positions, list):
        positions = []
        reasons.append("INVALID_POSITIONS")
    seen: set[str] = set()
    totals: dict[str, Decimal] = {}
    gross = Decimal("0")
    if len(positions) == 0:
        reasons.append("EMPTY_POSITION_SNAPSHOT")
    for position in positions:
        if not isinstance(position, dict):
            reasons.append("INVALID_POSITION")
            continue
        instrument = position.get("instrument_ref")
        if not isinstance(instrument, str) or not instrument.strip() or instrument in seen:
            reasons.append("INVALID_OR_DUPLICATE_INSTRUMENT")
            continue
        seen.add(instrument)
        if position.get("currency") != currency:
            reasons.append("MIXED_CURRENCY_SNAPSHOT")
            continue
        try:
            quantity = _positive(position.get("quantity"), "quantity")
            mark = _positive(position.get("mark_price"), "mark_price")
        except ValueError:
            reasons.append("INVALID_POSITION_MARK_OR_QUANTITY")
            continue
        notional = quantity * mark
        gross += notional
        totals[instrument] = notional

    if max_gross is not None and gross > max_gross:
        reasons.append("MAX_GROSS_EXPOSURE_EXCEEDED")
    if max_instrument is not None and any(value > max_instrument for value in totals.values()):
        reasons.append("MAX_INSTRUMENT_EXPOSURE_EXCEEDED")
    if not isinstance(policy.get("policy_version"), str) or not policy["policy_version"].strip():
        reasons.append("POLICY_VERSION_REQUIRED")

    return {
        "schema_version": "1.0.0",
        "message_type": "PaperExposureDecision",
        "tenant_ref": trusted_tenant_ref,
        "workspace_ref": trusted_workspace_ref,
        "account_scope_ref": trusted_account_scope_ref,
        "environment": "paper-simulation",
        "currency": currency if isinstance(currency, str) else None,
        "policy_version": policy.get("policy_version"),
        "as_of": snapshot.get("as_of"),
        "gross_exposure": format(gross, "f"),
        "instrument_exposures": [
            {"instrument_ref": key, "notional": format(value, "f")}
            for key, value in sorted(totals.items())
        ],
        "outcome": "APPROVE_PAPER" if not reasons else "REJECT",
        "reason_codes": reasons,
    }
