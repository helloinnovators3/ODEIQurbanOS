"""Fail-closed paper OMS lifecycle transition rules.

Pure state transition logic for synthetic paper orders. No live execution,
persistence, matching engine or broker connectivity is provided.
"""
from __future__ import annotations

from decimal import Decimal, InvalidOperation
import re

_DECIMAL = re.compile(r"^(0|[1-9][0-9]*)(\.[0-9]+)?$")

_TRANSITIONS = {
    "RECEIVED": {"VALIDATED", "REJECTED"},
    "VALIDATED": {"RISK_APPROVED", "REJECTED", "REVIEW_REQUIRED"},
    "RISK_APPROVED": {"ACCEPTED", "REJECTED"},
    "ACCEPTED": {"PARTIALLY_FILLED", "FILLED", "CANCEL_PENDING", "EXPIRED", "ERROR_RECONCILIATION_REQUIRED"},
    "PARTIALLY_FILLED": {"PARTIALLY_FILLED", "FILLED", "CANCEL_PENDING", "EXPIRED", "ERROR_RECONCILIATION_REQUIRED"},
    "CANCEL_PENDING": {"PARTIALLY_FILLED", "FILLED", "CANCELLED", "ERROR_RECONCILIATION_REQUIRED"},
    "REVIEW_REQUIRED": {"VALIDATED", "REJECTED"},
}
_TERMINAL = {"FILLED", "CANCELLED", "REJECTED", "EXPIRED"}


def _amount(value: object, field: str, *, allow_zero: bool = False) -> Decimal:
    if not isinstance(value, str) or not _DECIMAL.fullmatch(value):
        raise ValueError(f"{field} must be a canonical decimal string")
    try:
        amount = Decimal(value)
    except InvalidOperation as exc:
        raise ValueError(f"{field} is invalid") from exc
    if not amount.is_finite() or amount < 0 or (amount == 0 and not allow_zero):
        raise ValueError(f"{field} is outside the permitted range")
    return amount


def transition_paper_order(
    current_state: str,
    next_state: str,
    *,
    order_quantity: str,
    filled_quantity: str,
    next_filled_quantity: str | None = None,
) -> dict:
    """Validate one lifecycle transition and return its canonical new state.

    Fill quantity is cumulative. Only fill transitions may increase it;
    FILLED requires the full order quantity, while PARTIALLY_FILLED requires
    a positive amount strictly below the order quantity.
    """
    if current_state not in _TRANSITIONS and current_state not in _TERMINAL:
        raise ValueError("unknown current order state")
    if current_state in _TERMINAL:
        raise ValueError("terminal order state cannot transition")
    if next_state not in _TRANSITIONS.get(current_state, set()):
        raise ValueError("order lifecycle transition is not permitted")

    total = _amount(order_quantity, "order_quantity")
    prior = _amount(filled_quantity, "filled_quantity", allow_zero=True)
    if prior > total:
        raise ValueError("filled quantity cannot exceed order quantity")

    fill_states = {"PARTIALLY_FILLED", "FILLED"}
    if next_state in fill_states:
        if next_filled_quantity is None:
            raise ValueError("fill transition requires next_filled_quantity")
        updated = _amount(next_filled_quantity, "next_filled_quantity", allow_zero=True)
        if updated <= prior:
            raise ValueError("cumulative filled quantity must increase")
        if updated > total:
            raise ValueError("filled quantity cannot exceed order quantity")
        if next_state == "PARTIALLY_FILLED" and updated >= total:
            raise ValueError("partial fill must remain below order quantity")
        if next_state == "FILLED" and updated != total:
            raise ValueError("filled order must equal order quantity")
    else:
        if next_filled_quantity is not None:
            raise ValueError("non-fill transition cannot change filled quantity")
        updated = prior

    if next_state == "CANCELLED" and current_state != "CANCEL_PENDING":
        raise ValueError("cancellation must follow cancel-pending state")

    return {
        "state": next_state,
        "order_quantity": format(total, "f"),
        "filled_quantity": format(updated, "f"),
        "remaining_quantity": format(total - updated, "f"),
        "terminal": next_state in _TERMINAL,
    }
