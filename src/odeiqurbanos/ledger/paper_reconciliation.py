"""Read-only, paper-only reconciliation of explicit portfolio and ledger balances.

This foundation requires caller-approved mappings and sign conventions. It never
infers chart-of-accounts normal balances, applies FX, posts journals, or clears
financial breaks.
"""
from __future__ import annotations

from datetime import datetime
from decimal import Decimal, InvalidOperation
import re

_SIGNED = re.compile(r"^-?(0|[1-9][0-9]*)(\.[0-9]+)?$")
_UNSIGNED = re.compile(r"^(0|[1-9][0-9]*)(\.[0-9]+)?$")


def _decimal(value: object, field: str, *, signed: bool = False) -> Decimal:
    pattern = _SIGNED if signed else _UNSIGNED
    if not isinstance(value, str) or not pattern.fullmatch(value):
        raise ValueError(f"{field} must be a canonical decimal string")
    try:
        result = Decimal(value)
    except InvalidOperation as exc:
        raise ValueError(f"{field} is invalid") from exc
    if not result.is_finite():
        raise ValueError(f"{field} must be finite")
    return result


def _scope(snapshot: object, *, tenant_ref: str, workspace_ref: str,
           account_scope_ref: str, side: str) -> dict:
    if not isinstance(snapshot, dict):
        raise ValueError(f"{side} snapshot must be an object")
    if snapshot.get("environment") != "paper-simulation" or snapshot.get("financial_domain") != "paper-simulation":
        raise ValueError("reconciliation is restricted to paper-simulation")
    if snapshot.get("tenant_ref") != tenant_ref or snapshot.get("workspace_ref") != workspace_ref:
        raise PermissionError(f"{side} snapshot tenant/workspace scope mismatch")
    if snapshot.get("account_scope_ref") != account_scope_ref:
        raise PermissionError(f"{side} snapshot account scope mismatch")
    for field in ("snapshot_ref", "as_of"):
        if not isinstance(snapshot.get(field), str) or not snapshot[field].strip():
            raise ValueError(f"{side} snapshot {field} is required")
    try:
        as_of = datetime.fromisoformat(snapshot["as_of"].replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{side} snapshot as_of must be an ISO-8601 timestamp") from exc
    if as_of.tzinfo is None or as_of.utcoffset() is None:
        raise ValueError(f"{side} snapshot as_of must include a timezone")
    balances = snapshot.get("balances")
    if not isinstance(balances, list):
        raise ValueError(f"{side} snapshot balances must be a list")
    indexed = {}
    for row in balances:
        if not isinstance(row, dict):
            raise ValueError(f"{side} balance must be an object")
        ref = row.get("balance_ref")
        currency = row.get("currency")
        if not isinstance(ref, str) or not ref.strip() or ref in indexed:
            raise ValueError(f"{side} balance references must be unique and non-empty")
        if not isinstance(currency, str) or not re.fullmatch(r"[A-Z]{3}", currency):
            raise ValueError(f"{side} balance currency is invalid")
        indexed[ref] = {
            "currency": currency,
            "amount": _decimal(row.get("amount"), f"{side} balance amount", signed=True),
        }
    return {"snapshot_ref": snapshot["snapshot_ref"], "as_of": snapshot["as_of"], "balances": indexed}


def reconcile_paper_balances(portfolio_snapshot: dict, ledger_snapshot: dict,
                             mappings: list[dict], tolerances: dict[str, str], *,
                             tenant_ref: str, workspace_ref: str,
                             account_scope_ref: str, run_ref: str) -> dict:
    """Compare mapped signed balances without mutating either source.

    Each mapping explicitly defines source balance references, currency, and
    +/-1 sign conventions. Tolerances are explicit per currency; no implicit
    normal-balance, rounding, FX, or materiality policy is inferred.
    """
    for name, value in (("tenant_ref", tenant_ref), ("workspace_ref", workspace_ref),
                        ("account_scope_ref", account_scope_ref), ("run_ref", run_ref)):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{name} is required")
    left = _scope(portfolio_snapshot, tenant_ref=tenant_ref, workspace_ref=workspace_ref,
                  account_scope_ref=account_scope_ref, side="portfolio")
    right = _scope(ledger_snapshot, tenant_ref=tenant_ref, workspace_ref=workspace_ref,
                   account_scope_ref=account_scope_ref, side="ledger")
    if left["as_of"] != right["as_of"]:
        raise ValueError("portfolio and ledger snapshots must share the same as_of cut-off")
    if not isinstance(mappings, list) or not mappings:
        raise ValueError("at least one explicit account mapping is required")
    if not isinstance(tolerances, dict) or not tolerances:
        raise ValueError("explicit currency tolerances are required")
    parsed_tolerances = {}
    for currency, value in tolerances.items():
        if not isinstance(currency, str) or not re.fullmatch(r"[A-Z]{3}", currency):
            raise ValueError("tolerance currency is invalid")
        tolerance = _decimal(value, "currency tolerance", signed=True)
        if tolerance < 0:
            raise ValueError("currency tolerance must be non-negative")
        parsed_tolerances[currency] = tolerance

    seen_mappings, seen_left, seen_right = set(), set(), set()
    comparisons = []
    for mapping in mappings:
        if not isinstance(mapping, dict):
            raise ValueError("mapping must be an object")
        mapping_ref = mapping.get("mapping_ref")
        left_ref, right_ref = mapping.get("portfolio_balance_ref"), mapping.get("ledger_balance_ref")
        currency = mapping.get("currency")
        if not isinstance(mapping_ref, str) or not mapping_ref.strip() or mapping_ref in seen_mappings:
            raise ValueError("mapping references must be unique and non-empty")
        if (not isinstance(left_ref, str) or not left_ref.strip()
                or not isinstance(right_ref, str) or not right_ref.strip()):
            raise ValueError("source balance references must be non-empty strings")
        if left_ref in seen_left or right_ref in seen_right:
            raise ValueError("each source balance may be mapped only once")
        if left_ref not in left["balances"] or right_ref not in right["balances"]:
            raise ValueError("mapping references an unknown source balance")
        if not isinstance(currency, str) or not re.fullmatch(r"[A-Z]{3}", currency):
            raise ValueError("mapping currency is invalid")
        if currency not in parsed_tolerances:
            raise ValueError("mapping currency has no explicit tolerance")
        if left["balances"][left_ref]["currency"] != currency or right["balances"][right_ref]["currency"] != currency:
            raise ValueError("mapping currency does not match both source balances")
        if (type(mapping.get("portfolio_sign")) is not int or mapping["portfolio_sign"] not in (-1, 1)
                or type(mapping.get("ledger_sign")) is not int or mapping["ledger_sign"] not in (-1, 1)):
            raise ValueError("mapping sign conventions must be explicit integer -1 or 1")
        policy_version = mapping.get("policy_version")
        if not isinstance(policy_version, str) or not policy_version.strip():
            raise ValueError("mapping policy_version is required")
        portfolio_value = left["balances"][left_ref]["amount"] * mapping["portfolio_sign"]
        ledger_value = right["balances"][right_ref]["amount"] * mapping["ledger_sign"]
        difference = portfolio_value - ledger_value
        tolerance = parsed_tolerances[currency]
        comparisons.append({
            "mapping_ref": mapping_ref,
            "portfolio_balance_ref": left_ref,
            "ledger_balance_ref": right_ref,
            "currency": currency,
            "policy_version": policy_version,
            "portfolio_amount": format(portfolio_value, "f"),
            "ledger_amount": format(ledger_value, "f"),
            "difference": format(difference, "f"),
            "tolerance": format(tolerance, "f"),
            "status": "MATCHED" if abs(difference) <= tolerance else "BREAK",
        })
        seen_mappings.add(mapping_ref)
        seen_left.add(left_ref)
        seen_right.add(right_ref)

    if seen_left != set(left["balances"]) or seen_right != set(right["balances"]):
        raise ValueError("every source balance must be explicitly mapped exactly once")

    breaks = sum(item["status"] == "BREAK" for item in comparisons)
    return {
        "status": "MATCHED" if breaks == 0 else "BREAKS",
        "run_ref": run_ref,
        "tenant_ref": tenant_ref,
        "workspace_ref": workspace_ref,
        "account_scope_ref": account_scope_ref,
        "financial_domain": "paper-simulation",
        "portfolio_snapshot_ref": left["snapshot_ref"],
        "ledger_snapshot_ref": right["snapshot_ref"],
        "as_of": left["as_of"],
        "comparison_count": len(comparisons),
        "break_count": breaks,
        "comparisons": comparisons,
    }
