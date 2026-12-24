"""Deterministic synthetic paper-order simulator foundation.

No broker connectivity, real funds, external network or live execution exists here.
Risk approval must be supplied by an independent trusted service.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from typing import Callable


@dataclass(frozen=True)
class PaperOrder:
    order_ref: str
    tenant_ref: str
    workspace_ref: str
    instrument_ref: str
    side: str
    quantity: Decimal
    limit_price: Decimal
    filled_quantity: Decimal
    status: str
    version: int


class InMemoryPaperOrderStore:
    """Test-only store; replace with transactional persistence before production."""
    def __init__(self):
        self.orders: dict[tuple[str, str, str], PaperOrder] = {}
        self.idempotency: dict[tuple[str, str, str], PaperOrder] = {}
        self.idempotency_payloads: dict[tuple[str, str, str], str] = {}


def _positive_decimal(value: str, field: str) -> Decimal:
    if not isinstance(value, str):
        raise ValueError(f"{field} must be a decimal string")
    try:
        number = Decimal(value)
    except InvalidOperation as exc:
        raise ValueError(f"{field} is invalid") from exc
    if not number.is_finite() or number <= 0:
        raise ValueError(f"{field} must be finite and positive")
    return number


def submit_paper_order(intent: dict, risk_decision: dict, *,
                       trusted_tenant_ref: str, trusted_workspace_ref: str,
                       authorize: Callable[[dict, dict], bool],
                       store: InMemoryPaperOrderStore) -> PaperOrder:
    """Accept an order only in paper simulation with exact independent risk binding."""
    if intent.get("environment") != "paper-simulation" or risk_decision.get("environment") != "paper-simulation":
        raise ValueError("paper orders are restricted to paper-simulation")
    for message in (intent, risk_decision):
        if message.get("tenant_ref") != trusted_tenant_ref or message.get("workspace_ref") != trusted_workspace_ref:
            raise ValueError("tenant/workspace scope mismatch")
        if message.get("provenance", {}).get("synthetic") is not True:
            raise ValueError("paper simulator accepts synthetic provenance only")
    order = intent.get("payload", {})
    risk = risk_decision.get("payload", {})
    if intent.get("message_type") != "PaperOrderIntent" or risk_decision.get("message_type") != "IndependentRiskDecision":
        raise ValueError("expected paper order intent and independent risk decision")
    if risk.get("outcome") != "APPROVE_PAPER":
        raise PermissionError("independent risk service did not approve paper execution")
    if risk.get("intent_digest") != order.get("intent_digest"):
        raise PermissionError("risk decision does not bind the exact order intent")
    if risk.get("account_scope_ref") != order.get("account_scope_ref"):
        raise PermissionError("risk decision account scope mismatch")
    try:
        issued_raw = risk["issued_at"]
        expires_raw = risk["expires_at"]
        if not isinstance(issued_raw, str) or not isinstance(expires_raw, str):
            raise ValueError("timestamps must be strings")
        issued_at = datetime.fromisoformat(issued_raw.replace("Z", "+00:00"))
        expires_at = datetime.fromisoformat(expires_raw.replace("Z", "+00:00"))
    except (KeyError, TypeError, ValueError, AttributeError) as exc:
        raise PermissionError("risk decision timestamps are invalid") from exc
    now = datetime.now(timezone.utc)
    if issued_at.tzinfo is None or expires_at.tzinfo is None or issued_at > now or expires_at <= now:
        raise PermissionError("risk decision is not currently valid")
    if not authorize(intent, risk_decision):
        raise PermissionError("current authorization policy does not permit paper order")
    if order.get("side") not in {"buy", "sell"}:
        raise ValueError("unsupported order side")
    quantity = _positive_decimal(order.get("quantity"), "quantity")
    limit_price = _positive_decimal(order.get("limit_price"), "limit_price")
    for field in ("order_ref", "instrument_ref", "idempotency_key"):
        if not isinstance(order.get(field), str) or not order[field].strip():
            raise ValueError(f"missing order field: {field}")
    key = (trusted_tenant_ref, trusted_workspace_ref, order["order_ref"])
    idem = (trusted_tenant_ref, trusted_workspace_ref, order["idempotency_key"])
    canonical_intent = __import__("json").dumps(
        intent, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
        allow_nan=False,
    )
    if idem in store.idempotency:
        if store.idempotency_payloads.get(idem) != canonical_intent:
            raise ValueError("idempotency key was reused with a different order intent")
        return store.idempotency[idem]
    if key in store.orders:
        raise ValueError("order reference already exists with another idempotency key")
    accepted = PaperOrder(
        order_ref=order["order_ref"], tenant_ref=trusted_tenant_ref,
        workspace_ref=trusted_workspace_ref, instrument_ref=order["instrument_ref"],
        side=order["side"], quantity=quantity, limit_price=limit_price,
        filled_quantity=Decimal("0"), status="ACCEPTED", version=1,
    )
    store.orders[key] = accepted
    store.idempotency[idem] = accepted
    store.idempotency_payloads[idem] = canonical_intent
    return accepted
