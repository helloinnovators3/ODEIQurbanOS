"""Deterministic, long-only synthetic paper position projection.

This reference foundation is not a production portfolio or accounting system.
It accepts only explicitly scoped synthetic paper fills and never connects to
brokers, customer assets, custody or live financial domains.
"""
from __future__ import annotations

from decimal import Decimal, InvalidOperation
import re

_DECIMAL = re.compile(r"^(0|[1-9][0-9]*)(\.[0-9]+)?$")
_DIGEST = re.compile(r"^sha256:[a-f0-9]{64}$")


def _positive(value: object, field: str) -> Decimal:
    if not isinstance(value, str) or not _DECIMAL.fullmatch(value):
        raise ValueError(f"{field} must be a canonical decimal string")
    try:
        result = Decimal(value)
    except InvalidOperation as exc:
        raise ValueError(f"{field} is invalid") from exc
    if not result.is_finite() or result <= 0:
        raise ValueError(f"{field} must be finite and positive")
    return result


def project_paper_positions(fills: list[dict], *, tenant_ref: str,
                            workspace_ref: str, account_scope_ref: str) -> dict:
    """Project long-only positions from unique, scoped synthetic paper fills.

    Fills are processed in caller-supplied sequence. Sells cannot create short
    positions. Average cost is weighted on buys and reduced proportionally on
    sells; realized P&L is reported in the fill currency.
    """
    if not all(isinstance(v, str) and v.strip() for v in
               (tenant_ref, workspace_ref, account_scope_ref)):
        raise ValueError("trusted tenant, workspace and account scope are required")
    if not isinstance(fills, list):
        raise ValueError("fills must be a list")

    seen: set[str] = set()
    seen_source_events: set[str] = set()
    positions: dict[tuple[str, str], dict] = {}
    for fill in fills:
        if not isinstance(fill, dict):
            raise ValueError("fill must be an object")
        if fill.get("environment") != "paper-simulation" or fill.get("financial_domain") != "paper-simulation":
            raise ValueError("portfolio projection is restricted to paper-simulation")
        if (fill.get("tenant_ref") != tenant_ref or
            fill.get("workspace_ref") != workspace_ref or
            fill.get("account_scope_ref") != account_scope_ref):
            raise PermissionError("trusted paper account scope mismatch")
        fill_ref = fill.get("fill_ref")
        if not isinstance(fill_ref, str) or not fill_ref.strip():
            raise ValueError("fill reference is required")
        if fill_ref in seen:
            raise ValueError("duplicate fill reference")
        seen.add(fill_ref)
        instrument = fill.get("instrument_ref")
        currency = fill.get("currency")
        if not isinstance(instrument, str) or not instrument.strip():
            raise ValueError("instrument reference is required")
        if not isinstance(currency, str) or not re.fullmatch(r"[A-Z]{3}", currency):
            raise ValueError("currency is invalid")
        source_event_ref = fill.get("source_event_ref")
        if not isinstance(source_event_ref, str) or not source_event_ref.strip():
            raise ValueError("source event reference is required")
        if source_event_ref in seen_source_events:
            raise ValueError("duplicate source event reference")
        seen_source_events.add(source_event_ref)
        digest = fill.get("source_event_digest")
        if not isinstance(digest, str) or not _DIGEST.fullmatch(digest):
            raise ValueError("source event digest is invalid")
        side = fill.get("side")
        if side not in ("BUY", "SELL"):
            raise ValueError("fill side must be BUY or SELL")
        quantity = _positive(fill.get("quantity"), "quantity")
        price = _positive(fill.get("price"), "price")
        key = (instrument, currency)
        state = positions.setdefault(key, {
            "instrument_ref": instrument, "currency": currency,
            "quantity": Decimal("0"), "average_cost": Decimal("0"),
            "realized_pnl": Decimal("0"), "fill_count": 0,
            "fill_refs": [], "source_event_refs": [],
        })
        old_qty = state["quantity"]
        old_cost = state["average_cost"]
        if side == "BUY":
            new_qty = old_qty + quantity
            state["average_cost"] = ((old_qty * old_cost) + (quantity * price)) / new_qty
            state["quantity"] = new_qty
        else:
            if quantity > old_qty:
                raise ValueError("sell fill exceeds available long paper position")
            state["realized_pnl"] += (price - old_cost) * quantity
            state["quantity"] = old_qty - quantity
            if state["quantity"] == 0:
                state["average_cost"] = Decimal("0")
        state["fill_count"] += 1
        # Preserve caller-supplied event order: average-cost projections are
        # sequence-sensitive, and consumers need traceable source provenance.
        state["fill_refs"].append(fill_ref)
        state["source_event_refs"].append(source_event_ref)

    projected = []
    for _, state in sorted(positions.items()):
        projected.append({
            "instrument_ref": state["instrument_ref"],
            "currency": state["currency"],
            "quantity": format(state["quantity"], "f"),
            "average_cost": format(state["average_cost"], "f"),
            "realized_pnl": format(state["realized_pnl"], "f"),
            "fill_count": state["fill_count"],
            "fill_refs": list(state["fill_refs"]),
            "source_event_refs": list(state["source_event_refs"]),
        })
    return {
        "status": "PROJECTED_PAPER",
        "tenant_ref": tenant_ref,
        "workspace_ref": workspace_ref,
        "account_scope_ref": account_scope_ref,
        "financial_domain": "paper-simulation",
        "positions": projected,
    }
