"""Explicit-mark paper valuation for isolated synthetic paper positions.

Marks are caller-supplied trusted inputs. This module performs no market-data
fetch, FX conversion, brokerage operation, or production financial posting.
"""
from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
import re

_DECIMAL = re.compile(r"^(0|[1-9][0-9]*)(\.[0-9]+)?$")
_SIGNED_DECIMAL = re.compile(r"^-?(0|[1-9][0-9]*)(\.[0-9]+)?$")


def _positive_decimal(value: object, field: str) -> Decimal:
    if not isinstance(value, str) or not _DECIMAL.fullmatch(value):
        raise ValueError(f"{field} must be a canonical decimal string")
    try:
        parsed = Decimal(value)
    except InvalidOperation as exc:
        raise ValueError(f"{field} is invalid") from exc
    if not parsed.is_finite() or parsed <= 0:
        raise ValueError(f"{field} must be finite and positive")
    return parsed


def _nonnegative_decimal(value: object, field: str) -> Decimal:
    if not isinstance(value, str) or not _DECIMAL.fullmatch(value):
        raise ValueError(f"{field} must be a canonical decimal string")
    try:
        parsed = Decimal(value)
    except InvalidOperation as exc:
        raise ValueError(f"{field} is invalid") from exc
    if not parsed.is_finite() or parsed < 0:
        raise ValueError(f"{field} must be finite and non-negative")
    return parsed


def _timestamp(value: object, field: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be an ISO-8601 timestamp")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field} must be an ISO-8601 timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field} must include a timezone")
    return parsed.astimezone(timezone.utc)


def value_paper_positions(projection: dict, marks: list[dict], *,
                          tenant_ref: str, workspace_ref: str,
                          account_scope_ref: str, as_of: str,
                          max_mark_age_seconds: int) -> dict:
    """Value a paper projection using exact-scope, fresh, explicit price marks.

    Each position must have exactly one mark for its instrument/currency pair.
    No FX, missing-mark fallback, or inferred price is permitted.
    """
    if not isinstance(projection, dict) or projection.get("status") != "PROJECTED_PAPER":
        raise ValueError("a projected paper portfolio is required")
    if projection.get("financial_domain") != "paper-simulation":
        raise ValueError("valuation is restricted to paper-simulation")
    if any(projection.get(key) != expected for key, expected in (
        ("tenant_ref", tenant_ref), ("workspace_ref", workspace_ref),
        ("account_scope_ref", account_scope_ref),
    )):
        raise PermissionError("trusted paper account scope mismatch")
    if not all(isinstance(v, str) and v.strip() for v in
               (tenant_ref, workspace_ref, account_scope_ref)):
        raise ValueError("trusted tenant, workspace and account scope are required")
    if not isinstance(marks, list):
        raise ValueError("marks must be a list")
    if isinstance(max_mark_age_seconds, bool) or not isinstance(max_mark_age_seconds, int) or max_mark_age_seconds < 0:
        raise ValueError("maximum mark age must be a non-negative integer")
    valuation_time = _timestamp(as_of, "as_of")

    by_key: dict[tuple[str, str], dict] = {}
    for mark in marks:
        if not isinstance(mark, dict):
            raise ValueError("each mark must be an object")
        if mark.get("environment") != "paper-simulation" or mark.get("financial_domain") != "paper-simulation":
            raise ValueError("marks must be explicitly paper-simulation scoped")
        if (mark.get("tenant_ref") != tenant_ref or
            mark.get("workspace_ref") != workspace_ref or
            mark.get("account_scope_ref") != account_scope_ref):
            raise PermissionError("mark trusted paper account scope mismatch")
        instrument = mark.get("instrument_ref")
        currency = mark.get("currency")
        if not isinstance(instrument, str) or not instrument.strip():
            raise ValueError("mark instrument reference is required")
        if not isinstance(currency, str) or not re.fullmatch(r"[A-Z]{3}", currency):
            raise ValueError("mark currency is invalid")
        key = (instrument, currency)
        if key in by_key:
            raise ValueError("duplicate valuation mark")
        mark_time = _timestamp(mark.get("observed_at"), "mark observed_at")
        age = (valuation_time - mark_time).total_seconds()
        if age < 0:
            raise ValueError("future valuation marks are not permitted")
        if age > max_mark_age_seconds:
            raise ValueError("valuation mark is stale")
        by_key[key] = {
            "price": _positive_decimal(mark.get("price"), "mark price"),
            "observed_at": mark["observed_at"],
        }

    positions = projection.get("positions")
    if not isinstance(positions, list):
        raise ValueError("projected positions must be a list")
    expected_keys = set()
    valued = []
    total_by_currency: dict[str, Decimal] = {}
    for position in positions:
        if not isinstance(position, dict):
            raise ValueError("each position must be an object")
        instrument, currency = position.get("instrument_ref"), position.get("currency")
        if not isinstance(instrument, str) or not instrument.strip():
            raise ValueError("projected position instrument reference is required")
        if not isinstance(currency, str) or not re.fullmatch(r"[A-Z]{3}", currency):
            raise ValueError("projected position currency is invalid")
        key = (instrument, currency)
        if key in expected_keys:
            raise ValueError("duplicate projected position")
        expected_keys.add(key)
        mark = by_key.get(key)
        if mark is None:
            raise ValueError(f"missing valuation mark for {instrument}/{currency}")
        quantity = _nonnegative_decimal(position.get("quantity"), "position quantity")
        average_cost = _nonnegative_decimal(position.get("average_cost"), "average cost")
        if (quantity == 0) != (average_cost == 0):
            raise ValueError("zero-quantity positions must have zero average cost")
        realized_raw = position.get("realized_pnl", "0")
        if not isinstance(realized_raw, str) or not _SIGNED_DECIMAL.fullmatch(realized_raw):
            raise ValueError("realized P&L must be a canonical signed decimal string")
        try:
            realized = Decimal(realized_raw)
        except InvalidOperation as exc:
            raise ValueError("realized P&L is invalid") from exc
        if not realized.is_finite():
            raise ValueError("realized P&L must be finite")
        market_value = quantity * mark["price"]
        unrealized = (mark["price"] - average_cost) * quantity
        total_by_currency[currency] = total_by_currency.get(currency, Decimal("0")) + market_value
        valued.append({
            "instrument_ref": instrument,
            "currency": currency,
            "quantity": format(quantity, "f"),
            "mark_price": format(mark["price"], "f"),
            "market_value": format(market_value, "f"),
            "average_cost": format(average_cost, "f"),
            "realized_pnl": format(realized, "f"),
            "unrealized_pnl": format(unrealized, "f"),
            "mark_observed_at": mark["observed_at"],
        })
    if set(by_key) != expected_keys:
        raise ValueError("valuation marks must match projected positions exactly")
    return {
        "status": "VALUED_PAPER",
        "tenant_ref": tenant_ref,
        "workspace_ref": workspace_ref,
        "account_scope_ref": account_scope_ref,
        "financial_domain": "paper-simulation",
        "as_of": as_of,
        "positions": sorted(valued, key=lambda row: (row["instrument_ref"], row["currency"])),
        "market_value_by_currency": {
            currency: format(total, "f")
            for currency, total in sorted(total_by_currency.items())
        },
        "fx_conversion": "NOT_PERFORMED",
    }
