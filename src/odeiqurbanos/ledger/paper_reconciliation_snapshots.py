"""Explicit snapshot adapters for synthetic paper portfolio/ledger projections.

These adapters preserve source references and require caller-supplied balance
references. They do not infer accounting mappings, signs, cash balances or FX.
"""
from __future__ import annotations

from datetime import datetime
from decimal import Decimal, InvalidOperation
import re


_UNSIGNED = re.compile(r"^(0|[1-9][0-9]*)(\\.[0-9]+)?$")
_SIGNED = re.compile(r"^-?(0|[1-9][0-9]*)(\\.[0-9]+)?$")


def _required(value: object, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} is required")
    return value


def _as_of(value: object) -> str:
    raw = _required(value, "as_of")
    try:
        parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("as_of must be a valid ISO-8601 timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("as_of must include a timezone")
    return raw


def _amount(value: object, field: str, *, signed: bool) -> str:
    pattern = _SIGNED if signed else _UNSIGNED
    if not isinstance(value, str) or not pattern.fullmatch(value):
        raise ValueError(f"{field} must be a canonical decimal string")
    try:
        parsed = Decimal(value)
    except InvalidOperation as exc:
        raise ValueError(f"{field} is invalid") from exc
    if not parsed.is_finite():
        raise ValueError(f"{field} must be finite")
    return format(parsed, "f")


def build_paper_portfolio_valuation_snapshot(
    valuation: dict, *, snapshot_ref: str, position_balance_refs: list[dict],
    tenant_ref: str, workspace_ref: str, account_scope_ref: str,
) -> dict:
    """Adapt valued paper positions to explicit balance rows.

    The result covers position market values only; it does not invent cash,
    liabilities, normal balances, account mappings or valuation marks.
    """
    snapshot_ref = _required(snapshot_ref, "snapshot_ref")
    scope = (tenant_ref, workspace_ref, account_scope_ref)
    for field, value in zip(("tenant_ref", "workspace_ref", "account_scope_ref"), scope):
        _required(value, field)
    if not isinstance(valuation, dict) or valuation.get("status") != "VALUED_PAPER":
        raise ValueError("a valued paper portfolio is required")
    if valuation.get("financial_domain") != "paper-simulation":
        raise ValueError("snapshot adapter is restricted to paper-simulation")
    if any(valuation.get(field) != value for field, value in zip(
        ("tenant_ref", "workspace_ref", "account_scope_ref"), scope
    )):
        raise PermissionError("portfolio valuation trusted scope mismatch")
    as_of = _as_of(valuation.get("as_of"))
    positions = valuation.get("positions")
    if not isinstance(positions, list) or not isinstance(position_balance_refs, list):
        raise ValueError("portfolio positions and explicit balance references must be lists")

    mapping_by_key: dict[tuple[str, str], str] = {}
    used_refs: set[str] = set()
    for mapping in position_balance_refs:
        if not isinstance(mapping, dict):
            raise ValueError("position balance mapping must be an object")
        instrument = _required(mapping.get("instrument_ref"), "mapping instrument_ref")
        currency = mapping.get("currency")
        if not isinstance(currency, str) or not re.fullmatch(r"[A-Z]{3}", currency):
            raise ValueError("mapping currency is invalid")
        balance_ref = _required(mapping.get("balance_ref"), "mapping balance_ref")
        key = (instrument, currency)
        if key in mapping_by_key or balance_ref in used_refs:
            raise ValueError("position mappings and balance references must be unique")
        mapping_by_key[key] = balance_ref
        used_refs.add(balance_ref)

    balances = []
    seen_positions: set[tuple[str, str]] = set()
    for position in positions:
        if not isinstance(position, dict):
            raise ValueError("valued position must be an object")
        instrument = _required(position.get("instrument_ref"), "position instrument_ref")
        currency = position.get("currency")
        if not isinstance(currency, str) or not re.fullmatch(r"[A-Z]{3}", currency):
            raise ValueError("position currency is invalid")
        key = (instrument, currency)
        if key in seen_positions:
            raise ValueError("valued positions must be unique by instrument and currency")
        seen_positions.add(key)
        if key not in mapping_by_key:
            raise ValueError("every valued position requires an explicit balance reference")
        balances.append({
            "balance_ref": mapping_by_key[key],
            "currency": currency,
            "amount": _amount(position.get("market_value"), "position market_value", signed=False),
        })
    if seen_positions != set(mapping_by_key):
        raise ValueError("position mappings must match valued positions exactly")
    return {
        "snapshot_ref": snapshot_ref,
        "tenant_ref": tenant_ref,
        "workspace_ref": workspace_ref,
        "account_scope_ref": account_scope_ref,
        "environment": "paper-simulation",
        "financial_domain": "paper-simulation",
        "as_of": as_of,
        "balances": balances,
    }


def build_paper_ledger_trial_balance_snapshot(
    trial_balance: dict, *, snapshot_ref: str, as_of: str,
    account_balance_refs: list[dict], tenant_ref: str,
    workspace_ref: str, account_scope_ref: str,
) -> dict:
    """Adapt a paper trial balance to explicit signed balance rows.

    The caller supplies the snapshot cut-off and each account's balance ref.
    Net debit-minus-credit is retained as signed data; no normal-balance sign
    convention is inferred here.
    """
    snapshot_ref = _required(snapshot_ref, "snapshot_ref")
    as_of = _as_of(as_of)
    scope = (tenant_ref, workspace_ref, account_scope_ref)
    for field, value in zip(("tenant_ref", "workspace_ref", "account_scope_ref"), scope):
        _required(value, field)
    if not isinstance(trial_balance, dict) or trial_balance.get("status") != "PROJECTED_PAPER_TRIAL_BALANCE":
        raise ValueError("a projected paper trial balance is required")
    if trial_balance.get("financial_domain") != "paper-simulation":
        raise ValueError("snapshot adapter is restricted to paper-simulation")
    if trial_balance.get("is_balanced") is not True:
        raise ValueError("paper trial balance must be explicitly balanced")
    if any(trial_balance.get(field) != value for field, value in zip(
        ("tenant_ref", "workspace_ref", "account_scope_ref"), scope
    )):
        raise PermissionError("ledger trial balance trusted scope mismatch")
    currency = trial_balance.get("currency")
    if not isinstance(currency, str) or not re.fullmatch(r"[A-Z]{3}", currency):
        raise ValueError("trial balance currency is invalid")
    accounts = trial_balance.get("accounts")
    if not isinstance(accounts, list) or not isinstance(account_balance_refs, list):
        raise ValueError("trial balance accounts and explicit balance references must be lists")

    mapping_by_account: dict[str, str] = {}
    used_refs: set[str] = set()
    for mapping in account_balance_refs:
        if not isinstance(mapping, dict):
            raise ValueError("account balance mapping must be an object")
        account_ref = _required(mapping.get("account_ref"), "mapping account_ref")
        balance_ref = _required(mapping.get("balance_ref"), "mapping balance_ref")
        if account_ref in mapping_by_account or balance_ref in used_refs:
            raise ValueError("account mappings and balance references must be unique")
        mapping_by_account[account_ref] = balance_ref
        used_refs.add(balance_ref)

    balances = []
    seen_accounts: set[str] = set()
    for account in accounts:
        if not isinstance(account, dict):
            raise ValueError("trial balance account must be an object")
        account_ref = _required(account.get("account_ref"), "trial balance account_ref")
        if account_ref in seen_accounts:
            raise ValueError("trial balance account references must be unique")
        seen_accounts.add(account_ref)
        if account_ref not in mapping_by_account:
            raise ValueError("every trial balance account requires an explicit balance reference")
        balances.append({
            "balance_ref": mapping_by_account[account_ref],
            "currency": currency,
            "amount": _amount(account.get("net_debit_less_credit"),
                              "net_debit_less_credit", signed=True),
        })
    if seen_accounts != set(mapping_by_account):
        raise ValueError("account mappings must match trial balance accounts exactly")
    return {
        "snapshot_ref": snapshot_ref,
        "tenant_ref": tenant_ref,
        "workspace_ref": workspace_ref,
        "account_scope_ref": account_scope_ref,
        "environment": "paper-simulation",
        "financial_domain": "paper-simulation",
        "as_of": as_of,
        "balances": balances,
    }
