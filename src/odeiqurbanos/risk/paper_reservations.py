"""Atomic-in-process reservations for synthetic paper exposure.

This is a process-local concurrency foundation. It is not durable, distributed,
or suitable for live order authorization.
"""
from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
import hashlib
import json
import re
from threading import RLock


_DECIMAL = re.compile(r"^(0|[1-9][0-9]*)(\.[0-9]+)?$")


def _amount(value: object, field: str) -> Decimal:
    if not isinstance(value, str) or not _DECIMAL.fullmatch(value):
        raise ValueError(f"{field} must be a canonical decimal string")
    try:
        amount = Decimal(value)
    except InvalidOperation as exc:
        raise ValueError(f"{field} is invalid") from exc
    if not amount.is_finite() or amount <= 0:
        raise ValueError(f"{field} must be finite and positive")
    return amount


def _nonnegative(value: object, field: str) -> Decimal:
    if not isinstance(value, str) or not _DECIMAL.fullmatch(value):
        raise ValueError(f"{field} must be a canonical non-negative decimal string")
    try:
        amount = Decimal(value)
    except InvalidOperation as exc:
        raise ValueError(f"{field} is invalid") from exc
    if not amount.is_finite() or amount < 0:
        raise ValueError(f"{field} must be finite and non-negative")
    return amount


def _clock(value: object, field: str) -> datetime:
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(f"{field} must be timezone-aware")
    return value.astimezone(timezone.utc)


def _timestamp(value: object, field: str) -> datetime:
    if not isinstance(value, str):
        raise ValueError(f"{field} must be an ISO-8601 timestamp")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field} must be a valid ISO-8601 timestamp") from exc
    return _clock(parsed, field)


class PaperExposureReservationBook:
    """Serialize scoped paper-exposure reservations within one Python process.

    Callers supply a trusted, current exposure snapshot and independently
    authenticated scope. The book accounts for its own unexpired reservations
    when enforcing gross and per-instrument limits.
    """

    def __init__(self) -> None:
        self._lock = RLock()
        self._reservations: dict[str, dict] = {}
        self._idempotency: dict[tuple[str, str, str, str], tuple[str, str]] = {}

    def _expire_locked(self, now: datetime) -> None:
        for record in self._reservations.values():
            if record["status"] == "RESERVED" and _timestamp(record["expires_at"], "expires_at") <= now:
                record["status"] = "EXPIRED"

    def reserve(
        self,
        command: dict,
        *,
        trusted_tenant_ref: str,
        trusted_workspace_ref: str,
        trusted_account_scope_ref: str,
        current_exposure: dict[str, str],
        max_gross_exposure: str,
        max_instrument_exposure: str,
        now: datetime,
    ) -> dict:
        """Reserve exposure or reject; exact idempotent replay returns prior result."""
        current = _clock(now, "now")
        if not isinstance(command, dict):
            raise ValueError("command must be an object")
        for name, value in (
            ("trusted_tenant_ref", trusted_tenant_ref),
            ("trusted_workspace_ref", trusted_workspace_ref),
            ("trusted_account_scope_ref", trusted_account_scope_ref),
        ):
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} is required")
        required = {
            "reservation_ref", "tenant_ref", "workspace_ref", "account_scope_ref",
            "instrument_ref", "currency", "notional", "expires_at", "idempotency_key",
            "decision_ref", "source_event_ref", "environment", "synthetic",
        }
        if set(command) != required:
            raise ValueError("reservation command has an invalid shape")
        for field in (
            "reservation_ref", "tenant_ref", "workspace_ref", "account_scope_ref",
            "instrument_ref", "currency", "idempotency_key", "decision_ref", "source_event_ref",
        ):
            if not isinstance(command[field], str) or not command[field].strip():
                raise ValueError(f"{field} is required")
        if not isinstance(command["currency"], str) or not re.fullmatch(r"[A-Z]{3}", command["currency"]):
            raise ValueError("currency must be an ISO-style uppercase currency code")
        if command["environment"] != "paper-simulation" or command["synthetic"] is not True:
            raise PermissionError("synthetic paper-simulation provenance is required")
        if (
            command["tenant_ref"] != trusted_tenant_ref
            or command["workspace_ref"] != trusted_workspace_ref
            or command["account_scope_ref"] != trusted_account_scope_ref
        ):
            raise PermissionError("reservation scope does not match trusted context")
        notional = _amount(command["notional"], "notional")
        expiry = _timestamp(command["expires_at"], "expires_at")
        if expiry <= current:
            raise ValueError("expires_at must be in the future")
        gross_limit = _amount(max_gross_exposure, "max_gross_exposure")
        instrument_limit = _amount(max_instrument_exposure, "max_instrument_exposure")
        if not isinstance(current_exposure, dict):
            raise ValueError("current_exposure must be an instrument-to-notional mapping")
        base: dict[str, Decimal] = {}
        for instrument, value in current_exposure.items():
            if not isinstance(instrument, str) or not instrument.strip():
                raise ValueError("current exposure instrument references must be non-empty")
            base[instrument] = _nonnegative(value, "current exposure")
        if sum(base.values(), Decimal("0")) < 0:
            raise ValueError("current exposure cannot be negative")

        canonical = json.dumps(command, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
        digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
        idem_key = (
            trusted_tenant_ref, trusted_workspace_ref,
            trusted_account_scope_ref, command["idempotency_key"],
        )
        with self._lock:
            self._expire_locked(current)
            prior = self._idempotency.get(idem_key)
            if prior is not None:
                prior_digest, prior_ref = prior
                if prior_digest != digest:
                    raise ValueError("idempotency key was already used for a different command")
                return dict(self._reservations[prior_ref]["result"])
            if command["reservation_ref"] in self._reservations:
                raise ValueError("reservation_ref already exists")
            instrument_totals = dict(base)
            gross = sum(base.values(), Decimal("0"))
            for record in self._reservations.values():
                if (
                    record["status"] == "RESERVED"
                    and record["tenant_ref"] == trusted_tenant_ref
                    and record["workspace_ref"] == trusted_workspace_ref
                    and record["account_scope_ref"] == trusted_account_scope_ref
                ):
                    amount = Decimal(record["notional"])
                    gross += amount
                    instrument_totals[record["instrument_ref"]] = (
                        instrument_totals.get(record["instrument_ref"], Decimal("0")) + amount
                    )
            next_gross = gross + notional
            next_instrument = instrument_totals.get(command["instrument_ref"], Decimal("0")) + notional
            reasons = []
            if next_gross > gross_limit:
                reasons.append("MAX_GROSS_EXPOSURE_EXCEEDED")
            if next_instrument > instrument_limit:
                reasons.append("MAX_INSTRUMENT_EXPOSURE_EXCEEDED")
            if reasons:
                result = {
                    "reservation_ref": command["reservation_ref"],
                    "status": "REJECTED",
                    "reason_codes": reasons,
                    "gross_exposure_after_request": format(next_gross, "f"),
                    "instrument_exposure_after_request": format(next_instrument, "f"),
                }
                self._reservations[command["reservation_ref"]] = {
                    "reservation_ref": command["reservation_ref"],
                    "tenant_ref": trusted_tenant_ref,
                    "workspace_ref": trusted_workspace_ref,
                    "account_scope_ref": trusted_account_scope_ref,
                    "instrument_ref": command["instrument_ref"],
                    "currency": command["currency"],
                    "notional": format(notional, "f"),
                    "expires_at": expiry.isoformat().replace("+00:00", "Z"),
                    "decision_ref": command["decision_ref"],
                    "source_event_ref": command["source_event_ref"],
                    "status": "REJECTED",
                    "result": result,
                }
                self._idempotency[idem_key] = (digest, command["reservation_ref"])
                return dict(result)
            result = {
                "reservation_ref": command["reservation_ref"],
                "status": "RESERVED",
                "reason_codes": [],
                "gross_exposure_after_request": format(next_gross, "f"),
                "instrument_exposure_after_request": format(next_instrument, "f"),
            }
            record = {
                "reservation_ref": command["reservation_ref"],
                "tenant_ref": trusted_tenant_ref,
                "workspace_ref": trusted_workspace_ref,
                "account_scope_ref": trusted_account_scope_ref,
                "instrument_ref": command["instrument_ref"],
                "currency": command["currency"],
                "notional": format(notional, "f"),
                "expires_at": expiry.isoformat().replace("+00:00", "Z"),
                "decision_ref": command["decision_ref"],
                "source_event_ref": command["source_event_ref"],
                "status": "RESERVED",
                "result": result,
            }
            self._reservations[command["reservation_ref"]] = record
            self._idempotency[idem_key] = (digest, command["reservation_ref"])
            return dict(result)

    def release(
        self,
        reservation_ref: str,
        *,
        trusted_tenant_ref: str,
        trusted_workspace_ref: str,
        trusted_account_scope_ref: str,
        release_ref: str,
    ) -> dict:
        """Release a reservation only within its original trusted account scope."""
        for name, value in (
            ("reservation_ref", reservation_ref), ("trusted_tenant_ref", trusted_tenant_ref),
            ("trusted_workspace_ref", trusted_workspace_ref),
            ("trusted_account_scope_ref", trusted_account_scope_ref), ("release_ref", release_ref),
        ):
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} is required")
        with self._lock:
            record = self._reservations.get(reservation_ref)
            if record is None:
                raise KeyError("reservation does not exist")
            if (
                record["tenant_ref"] != trusted_tenant_ref
                or record["workspace_ref"] != trusted_workspace_ref
                or record["account_scope_ref"] != trusted_account_scope_ref
            ):
                raise PermissionError("reservation scope does not match trusted context")
            if record["status"] == "RELEASED":
                return {"reservation_ref": reservation_ref, "status": "RELEASED", "release_ref": record["release_ref"]}
            if record["status"] != "RESERVED":
                raise ValueError("only active reservations can be released")
            record["status"] = "RELEASED"
            record["release_ref"] = release_ref
            return {"reservation_ref": reservation_ref, "status": "RELEASED", "release_ref": release_ref}

    def get(self, reservation_ref: str) -> dict:
        """Return a defensive copy of a reservation's public state."""
        with self._lock:
            record = self._reservations.get(reservation_ref)
            if record is None:
                raise KeyError("reservation does not exist")
            return {key: value for key, value in record.items() if key != "result"} | {"result": dict(record["result"])}
