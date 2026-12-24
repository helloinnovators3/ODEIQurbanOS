"""Fail-closed synthetic paper-ledger journal validation and idempotent store.

This in-memory reference implementation is not production accounting software.
It cannot access customer, broker, payment, custody or corporate ledgers.
"""
from __future__ import annotations

from copy import deepcopy
from decimal import Decimal, InvalidOperation
import hashlib
import json
import re

_DECIMAL = re.compile(r"^(0|[1-9][0-9]*)(\.[0-9]+)?$")
_DIGEST = re.compile(r"^sha256:[a-f0-9]{64}$")


def _amount(value: object, precision: int) -> Decimal:
    if not isinstance(value, str) or not _DECIMAL.fullmatch(value):
        raise ValueError("journal amount must be a canonical decimal string")
    try:
        result = Decimal(value)
    except InvalidOperation as exc:
        raise ValueError("journal amount is invalid") from exc
    if not result.is_finite() or result <= 0:
        raise ValueError("journal amount must be finite and positive")
    scale = max(0, -result.as_tuple().exponent)
    if scale > precision:
        raise ValueError("journal amount exceeds currency precision")
    return result


def validate_paper_journal(message: dict, *, tenant_ref: str,
                           workspace_ref: str) -> dict:
    """Validate a single-currency, double-entry paper journal against trusted scope."""
    if not isinstance(message, dict):
        raise ValueError("journal message must be an object")
    if message.get("message_type") != "LedgerJournal":
        raise ValueError("expected LedgerJournal message")
    if message.get("environment") != "paper-simulation" or message.get("financial_domain") != "paper-simulation":
        raise ValueError("ledger is restricted to paper-simulation financial domain")
    if message.get("tenant_ref") != tenant_ref or message.get("workspace_ref") != workspace_ref:
        raise PermissionError("trusted tenant/workspace scope mismatch")
    if not all(isinstance(message.get(k), str) and message[k].strip()
               for k in ("message_id", "correlation_id", "idempotency_key")):
        raise ValueError("message identity and idempotency key are required")

    payload = message.get("payload")
    if not isinstance(payload, dict):
        raise ValueError("journal payload must be an object")
    for key in ("journal_ref", "source_event_ref", "account_scope_ref", "policy_version", "effective_at"):
        if not isinstance(payload.get(key), str) or not payload[key].strip():
            raise ValueError(f"{key} is required")
    if not isinstance(payload.get("source_event_digest"), str) or not _DIGEST.fullmatch(payload["source_event_digest"]):
        raise ValueError("source event digest is invalid")
    currency = payload.get("currency")
    if not isinstance(currency, str) or not re.fullmatch(r"[A-Z]{3}", currency):
        raise ValueError("journal currency is invalid")
    precision = payload.get("currency_precision")
    if isinstance(precision, bool) or not isinstance(precision, int) or not 0 <= precision <= 18:
        raise ValueError("currency precision is invalid")

    entries = payload.get("entries")
    if not isinstance(entries, list) or len(entries) < 2:
        raise ValueError("journal requires at least two entries")
    debits = Decimal("0")
    credits = Decimal("0")
    for entry in entries:
        if not isinstance(entry, dict):
            raise ValueError("journal entry must be an object")
        if not isinstance(entry.get("account_ref"), str) or not entry["account_ref"].strip():
            raise ValueError("journal account reference is required")
        amount = _amount(entry.get("amount"), precision)
        if entry.get("side") == "debit":
            debits += amount
        elif entry.get("side") == "credit":
            credits += amount
        else:
            raise ValueError("journal entry side must be debit or credit")
    if debits == 0 or debits != credits:
        raise ValueError("journal must balance per currency")

    reversal_of = payload.get("reversal_of")
    if reversal_of is not None and (not isinstance(reversal_of, str) or not reversal_of.strip()):
        raise ValueError("reversal reference must be a non-empty string or null")
    return {
        "tenant_ref": tenant_ref,
        "workspace_ref": workspace_ref,
        "financial_domain": "paper-simulation",
        "journal_ref": payload["journal_ref"],
        "source_event_ref": payload["source_event_ref"],
        "currency": currency,
        "debit_total": format(debits, "f"),
        "credit_total": format(credits, "f"),
        "reversal_of": reversal_of,
    }


class InMemoryPaperLedger:
    """Test-only store; production requires transactional durable persistence."""
    def __init__(self):
        self.by_idempotency: dict[tuple[str, str, str, str], tuple[str, dict]] = {}
        self.by_source: dict[tuple[str, str, str, str], tuple[str, dict]] = {}
        self.by_journal_ref: dict[tuple[str, str, str], dict] = {}
        self.reversed_journals: dict[tuple[str, str, str], str] = {}


def post_paper_journal(message: dict, *, tenant_ref: str, workspace_ref: str,
                       store: InMemoryPaperLedger) -> dict:
    """Validate and idempotently accept a synthetic journal without mutation of past entries."""
    if not isinstance(message, dict):
        raise ValueError("journal message must be an object")
    if message.get("tenant_ref") != tenant_ref or message.get("workspace_ref") != workspace_ref:
        raise PermissionError("trusted tenant/workspace scope mismatch")
    if message.get("environment") != "paper-simulation" or message.get("financial_domain") != "paper-simulation":
        raise ValueError("ledger is restricted to paper-simulation financial domain")
    idem = message.get("idempotency_key")
    if not isinstance(idem, str) or not idem.strip():
        raise ValueError("message identity and idempotency key are required")
    canonical = json.dumps(message, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    scope = (tenant_ref, workspace_ref, "paper-simulation")
    idem_key = (*scope, idem)

    # An existing idempotency key is compared before validating mutable payload
    # fields, so changed replays consistently fail as conflicts, not as new journals.
    if idem_key in store.by_idempotency:
        prior_digest, prior = store.by_idempotency[idem_key]
        if prior_digest != digest:
            raise ValueError("idempotency key reused with changed journal payload")
        return deepcopy(prior)

    summary = validate_paper_journal(message, tenant_ref=tenant_ref, workspace_ref=workspace_ref)
    payload = message["payload"]
    source_key = (*scope, payload["source_event_ref"])
    journal_key = (*scope, payload["journal_ref"])
    if source_key in store.by_source:
        prior_digest, _ = store.by_source[source_key]
        if prior_digest != digest:
            raise ValueError("source event already posted with changed journal payload")
        raise ValueError("source event already posted under another idempotency key")
    if journal_key in store.by_journal_ref:
        raise ValueError("journal reference already exists")

    reversal_of = payload.get("reversal_of")
    if reversal_of is not None:
        original_key = (*scope, reversal_of)
        original = store.by_journal_ref.get(original_key)
        if original is None:
            raise ValueError("reversal must reference an existing paper journal")
        if original["payload"].get("reversal_of") is not None:
            raise ValueError("a reversal journal cannot itself be reversed")
        if original_key in store.reversed_journals:
            raise ValueError("paper journal has already been reversed")
        original_entries = original["payload"]["entries"]
        reversal_entries = payload["entries"]
        expected = sorted((e["account_ref"], "credit" if e["side"] == "debit" else "debit", e["amount"]) for e in original_entries)
        actual = sorted((e["account_ref"], e["side"], e["amount"]) for e in reversal_entries)
        if expected != actual:
            raise ValueError("reversal entries must exactly reverse the original journal")

    accepted = {"status": "POSTED_PAPER", "summary": summary, "message": deepcopy(message)}
    store.by_idempotency[idem_key] = (digest, accepted)
    store.by_source[source_key] = (digest, accepted)
    store.by_journal_ref[journal_key] = deepcopy(message)
    if reversal_of is not None:
        store.reversed_journals[(*scope, reversal_of)] = payload["journal_ref"]
    return deepcopy(accepted)
