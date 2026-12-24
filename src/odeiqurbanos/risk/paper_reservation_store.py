"""File-backed transactional reservations for synthetic paper exposure.

This SQLite adapter improves persistence and cross-connection serialization for
paper simulation. It is not a live-trading risk authorization service.
"""
from __future__ import annotations

from contextlib import closing
from datetime import datetime
from decimal import Decimal
import hashlib
import json
import math
import re
import sqlite3
from pathlib import Path

from .paper_reservations import _amount, _clock, _nonnegative, _timestamp


class SQLitePaperExposureReservationBook:
    """Persist scoped reservations and enforce aggregate limits transactionally.

    The trusted scope and current exposure snapshot must come from authenticated,
    authoritative upstream services. Use a persistent local filesystem with
    SQLite-compatible locking; this class does not provide distributed HA,
    source-of-truth portfolio data, authentication, or live-order authorization.
    """

    def __init__(self, database: str | Path, *, timeout_seconds: float = 10.0) -> None:
        self._database = str(database)
        if not self._database or self._database == ":memory:":
            raise ValueError("a file-backed SQLite database path is required")
        if (isinstance(timeout_seconds, bool) or not isinstance(timeout_seconds, (int, float))
                or not math.isfinite(timeout_seconds) or timeout_seconds <= 0):
            raise ValueError("timeout_seconds must be positive")
        self._timeout = float(timeout_seconds)
        with closing(self._connect()) as connection:
            connection.execute("PRAGMA journal_mode = WAL")
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS paper_exposure_reservations (
                    tenant_ref TEXT NOT NULL,
                    workspace_ref TEXT NOT NULL,
                    account_scope_ref TEXT NOT NULL,
                    reservation_ref TEXT NOT NULL,
                    instrument_ref TEXT NOT NULL,
                    currency TEXT NOT NULL,
                    notional TEXT NOT NULL,
                    expires_at TEXT NOT NULL,
                    decision_ref TEXT NOT NULL,
                    source_event_ref TEXT NOT NULL,
                    status TEXT NOT NULL CHECK (
                        status IN ('RESERVED', 'REJECTED', 'EXPIRED', 'RELEASED')
                    ),
                    release_ref TEXT,
                    idempotency_key TEXT NOT NULL,
                    command_digest TEXT NOT NULL,
                    command_json TEXT NOT NULL,
                    result_json TEXT NOT NULL,
                    PRIMARY KEY (
                        tenant_ref, workspace_ref, account_scope_ref, reservation_ref
                    ),
                    UNIQUE (
                        tenant_ref, workspace_ref, account_scope_ref, idempotency_key
                    )
                )
                """
            )
            connection.execute(
                """
                CREATE INDEX IF NOT EXISTS paper_reservations_active_scope
                ON paper_exposure_reservations (
                    tenant_ref, workspace_ref, account_scope_ref, status, expires_at
                )
                """
            )

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(
            self._database, timeout=self._timeout, isolation_level=None
        )
        connection.row_factory = sqlite3.Row
        connection.execute(f"PRAGMA busy_timeout = {int(self._timeout * 1000)}")
        connection.execute("PRAGMA synchronous = FULL")
        return connection

    @staticmethod
    def _scope(
        trusted_tenant_ref: str,
        trusted_workspace_ref: str,
        trusted_account_scope_ref: str,
    ) -> tuple[str, str, str]:
        values = (
            ("trusted_tenant_ref", trusted_tenant_ref),
            ("trusted_workspace_ref", trusted_workspace_ref),
            ("trusted_account_scope_ref", trusted_account_scope_ref),
        )
        for name, value in values:
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} is required")
        return trusted_tenant_ref, trusted_workspace_ref, trusted_account_scope_ref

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
        """Atomically reserve or reject; exact idempotent replay returns prior result."""
        scope = self._scope(
            trusted_tenant_ref, trusted_workspace_ref, trusted_account_scope_ref
        )
        current = _clock(now, "now")
        if not isinstance(command, dict):
            raise ValueError("command must be an object")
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
        if not re.fullmatch(r"[A-Z]{3}", command["currency"]):
            raise ValueError("currency must be an ISO-style uppercase currency code")
        if command["environment"] != "paper-simulation" or command["synthetic"] is not True:
            raise PermissionError("synthetic paper-simulation provenance is required")
        if (
            command["tenant_ref"], command["workspace_ref"], command["account_scope_ref"]
        ) != scope:
            raise PermissionError("reservation scope does not match trusted context")

        notional = _amount(command["notional"], "notional")
        expiry = _timestamp(command["expires_at"], "expires_at")
        gross_limit = _amount(max_gross_exposure, "max_gross_exposure")
        instrument_limit = _amount(max_instrument_exposure, "max_instrument_exposure")
        if not isinstance(current_exposure, dict):
            raise ValueError("current_exposure must be an instrument-to-notional mapping")
        baseline: dict[str, Decimal] = {}
        for instrument, value in current_exposure.items():
            if not isinstance(instrument, str) or not instrument.strip():
                raise ValueError("current exposure instrument references must be non-empty")
            baseline[instrument] = _nonnegative(value, "current exposure")

        canonical = json.dumps(
            command, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False
        )
        digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
        tenant, workspace, account = scope
        now_text = current.isoformat().replace("+00:00", "Z")
        expiry_text = expiry.isoformat().replace("+00:00", "Z")

        with closing(self._connect()) as connection:
            connection.execute("BEGIN IMMEDIATE")
            try:
                connection.execute(
                    """
                    UPDATE paper_exposure_reservations
                    SET status = 'EXPIRED'
                    WHERE tenant_ref = ? AND workspace_ref = ? AND account_scope_ref = ?
                      AND status = 'RESERVED' AND julianday(expires_at) <= julianday(?)
                    """,
                    (*scope, now_text),
                )
                prior = connection.execute(
                    """
                    SELECT command_digest, result_json, status
                    FROM paper_exposure_reservations
                    WHERE tenant_ref = ? AND workspace_ref = ? AND account_scope_ref = ?
                      AND idempotency_key = ?
                    """,
                    (*scope, command["idempotency_key"]),
                ).fetchone()
                if prior is not None:
                    if prior["command_digest"] != digest:
                        raise ValueError("idempotency key was already used for a different command")
                    result = json.loads(prior["result_json"])
                    # Idempotency preserves the original decision evidence, but
                    # the returned lifecycle status must reflect later expiry
                    # or release transitions.
                    result["status"] = prior["status"]
                    connection.execute("COMMIT")
                    return result

                if expiry <= current:
                    raise ValueError("expires_at must be in the future")

                existing_ref = connection.execute(
                    """
                    SELECT 1 FROM paper_exposure_reservations
                    WHERE tenant_ref = ? AND workspace_ref = ? AND account_scope_ref = ?
                      AND reservation_ref = ?
                    """,
                    (*scope, command["reservation_ref"]),
                ).fetchone()
                if existing_ref is not None:
                    raise ValueError("reservation_ref already exists")

                active = connection.execute(
                    """
                    SELECT instrument_ref, notional
                    FROM paper_exposure_reservations
                    WHERE tenant_ref = ? AND workspace_ref = ? AND account_scope_ref = ?
                      AND status = 'RESERVED'
                    """,
                    scope,
                ).fetchall()
                totals = dict(baseline)
                gross = sum(baseline.values(), Decimal("0"))
                for record in active:
                    amount = Decimal(record["notional"])
                    gross += amount
                    totals[record["instrument_ref"]] = (
                        totals.get(record["instrument_ref"], Decimal("0")) + amount
                    )
                next_gross = gross + notional
                next_instrument = totals.get(command["instrument_ref"], Decimal("0")) + notional
                reasons = []
                if next_gross > gross_limit:
                    reasons.append("MAX_GROSS_EXPOSURE_EXCEEDED")
                if next_instrument > instrument_limit:
                    reasons.append("MAX_INSTRUMENT_EXPOSURE_EXCEEDED")
                status = "REJECTED" if reasons else "RESERVED"
                result = {
                    "reservation_ref": command["reservation_ref"],
                    "status": status,
                    "reason_codes": reasons,
                    "gross_exposure_after_request": format(next_gross, "f"),
                    "instrument_exposure_after_request": format(next_instrument, "f"),
                }
                connection.execute(
                    """
                    INSERT INTO paper_exposure_reservations (
                        tenant_ref, workspace_ref, account_scope_ref, reservation_ref,
                        instrument_ref, currency, notional, expires_at, decision_ref,
                        source_event_ref, status, release_ref, idempotency_key,
                        command_digest, command_json, result_json
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, NULL, ?, ?, ?, ?)
                    """,
                    (
                        tenant, workspace, account, command["reservation_ref"],
                        command["instrument_ref"], command["currency"], format(notional, "f"),
                        expiry_text, command["decision_ref"], command["source_event_ref"],
                        status, command["idempotency_key"], digest, canonical,
                        json.dumps(result, sort_keys=True, separators=(",", ":")),
                    ),
                )
                connection.execute("COMMIT")
                return result
            except Exception:
                if connection.in_transaction:
                    connection.execute("ROLLBACK")
                raise

    def release(
        self,
        reservation_ref: str,
        *,
        trusted_tenant_ref: str,
        trusted_workspace_ref: str,
        trusted_account_scope_ref: str,
        release_ref: str,
    ) -> dict:
        """Release an active reservation within its original trusted scope."""
        scope = self._scope(
            trusted_tenant_ref, trusted_workspace_ref, trusted_account_scope_ref
        )
        if not isinstance(reservation_ref, str) or not reservation_ref.strip():
            raise ValueError("reservation_ref is required")
        if not isinstance(release_ref, str) or not release_ref.strip():
            raise ValueError("release_ref is required")
        with closing(self._connect()) as connection:
            connection.execute("BEGIN IMMEDIATE")
            try:
                row = connection.execute(
                    """
                    SELECT status, release_ref FROM paper_exposure_reservations
                    WHERE tenant_ref = ? AND workspace_ref = ? AND account_scope_ref = ?
                      AND reservation_ref = ?
                    """,
                    (*scope, reservation_ref),
                ).fetchone()
                if row is None:
                    raise KeyError("reservation does not exist in trusted scope")
                if row["status"] == "RELEASED":
                    if row["release_ref"] != release_ref:
                        raise ValueError("release replay conflicts with original release reference")
                    connection.execute("COMMIT")
                    return {
                        "reservation_ref": reservation_ref,
                        "status": "RELEASED",
                        "release_ref": row["release_ref"],
                    }
                if row["status"] != "RESERVED":
                    raise ValueError("only active reservations can be released")
                connection.execute(
                    """
                    UPDATE paper_exposure_reservations
                    SET status = 'RELEASED', release_ref = ?
                    WHERE tenant_ref = ? AND workspace_ref = ? AND account_scope_ref = ?
                      AND reservation_ref = ? AND status = 'RESERVED'
                    """,
                    (release_ref, *scope, reservation_ref),
                )
                connection.execute("COMMIT")
                return {
                    "reservation_ref": reservation_ref,
                    "status": "RELEASED",
                    "release_ref": release_ref,
                }
            except Exception:
                if connection.in_transaction:
                    connection.execute("ROLLBACK")
                raise

    def get(
        self,
        reservation_ref: str,
        *,
        trusted_tenant_ref: str,
        trusted_workspace_ref: str,
        trusted_account_scope_ref: str,
    ) -> dict:
        """Read reservation state only within the caller's trusted scope."""
        scope = self._scope(
            trusted_tenant_ref, trusted_workspace_ref, trusted_account_scope_ref
        )
        if not isinstance(reservation_ref, str) or not reservation_ref.strip():
            raise ValueError("reservation_ref is required")
        with closing(self._connect()) as connection:
            row = connection.execute(
                """
                SELECT reservation_ref, tenant_ref, workspace_ref, account_scope_ref,
                       instrument_ref, currency, notional, expires_at, decision_ref,
                       source_event_ref, status, release_ref, result_json
                FROM paper_exposure_reservations
                WHERE tenant_ref = ? AND workspace_ref = ? AND account_scope_ref = ?
                  AND reservation_ref = ?
                """,
                (*scope, reservation_ref),
            ).fetchone()
        if row is None:
            raise KeyError("reservation does not exist in trusted scope")
        result = dict(row)
        result["result"] = json.loads(result.pop("result_json"))
        return result
