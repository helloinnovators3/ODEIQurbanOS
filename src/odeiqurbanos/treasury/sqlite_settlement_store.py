"""Transactional SQLite persistence for synthetic paper settlement instructions."""
from __future__ import annotations

from contextlib import closing
import hashlib
import json
from pathlib import Path
import sqlite3
from typing import Any

from .paper_settlement import (\n    create_paper_settlement_instruction,\n    transition_paper_settlement_instruction,\n)


class SQLitePaperSettlementStore:
    """Persist scoped paper settlement instructions and append-only events.

    This store is a paper-simulation foundation. It does not execute or verify
    real-world settlement, authenticate evidence, or move funds or assets.
    """

    def __init__(self, database_path: str | Path, *, timeout_seconds: float = 10.0):
        if str(database_path) == ":memory:":
            raise ValueError("paper settlement store requires a file-backed database")
        if (isinstance(timeout_seconds, bool)
                or not isinstance(timeout_seconds, (int, float))
                or timeout_seconds <= 0
                or not __import__("math").isfinite(timeout_seconds)):
            raise ValueError("timeout_seconds must be finite and positive")
        self.database_path = str(database_path)
        self.timeout_seconds = float(timeout_seconds)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(
            self.database_path, timeout=self.timeout_seconds, isolation_level=None
        )
        connection.row_factory = sqlite3.Row
        connection.execute(f"PRAGMA busy_timeout = {int(self.timeout_seconds * 1000)}")
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA synchronous = FULL")
        return connection

    def _initialize(self) -> None:
        with closing(self._connect()) as connection:
            connection.execute("PRAGMA journal_mode = WAL")
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS paper_settlement_instructions (
                    tenant_ref TEXT NOT NULL,
                    workspace_ref TEXT NOT NULL,
                    account_scope_ref TEXT NOT NULL,
                    instruction_ref TEXT NOT NULL,
                    financial_domain TEXT NOT NULL
                        CHECK (financial_domain = 'paper-simulation'),
                    status TEXT NOT NULL,
                    version INTEGER NOT NULL CHECK (version >= 1),
                    instruction_json TEXT NOT NULL,
                    create_digest TEXT NOT NULL,
                    create_idempotency_key TEXT NOT NULL,
                    PRIMARY KEY (tenant_ref, workspace_ref, account_scope_ref, instruction_ref),
                    UNIQUE (tenant_ref, workspace_ref, account_scope_ref, create_idempotency_key)
                );
                CREATE TABLE IF NOT EXISTS paper_settlement_events (
                    sequence INTEGER PRIMARY KEY AUTOINCREMENT,
                    tenant_ref TEXT NOT NULL,
                    workspace_ref TEXT NOT NULL,
                    account_scope_ref TEXT NOT NULL,
                    instruction_ref TEXT NOT NULL,
                    version INTEGER NOT NULL CHECK (version >= 2),
                    event_ref TEXT NOT NULL,
                    idempotency_key TEXT NOT NULL,
                    request_digest TEXT NOT NULL,
                    event_json TEXT NOT NULL,
                    UNIQUE (tenant_ref, workspace_ref, account_scope_ref, instruction_ref, version),
                    UNIQUE (tenant_ref, workspace_ref, account_scope_ref, instruction_ref, event_ref),
                    UNIQUE (tenant_ref, workspace_ref, account_scope_ref, instruction_ref, idempotency_key),
                    FOREIGN KEY (tenant_ref, workspace_ref, account_scope_ref, instruction_ref)
                        REFERENCES paper_settlement_instructions
                        (tenant_ref, workspace_ref, account_scope_ref, instruction_ref)
                        ON DELETE RESTRICT
                );
                CREATE INDEX IF NOT EXISTS paper_settlement_events_scope_sequence
                    ON paper_settlement_events
                    (tenant_ref, workspace_ref, account_scope_ref, instruction_ref, sequence);
                """
            )

    @staticmethod
    def _scope(tenant: str, workspace: str, account: str) -> tuple[str, str, str]:
        for value, field in ((tenant, "trusted_tenant_ref"),
                             (workspace, "trusted_workspace_ref"),
                             (account, "trusted_account_scope_ref")):
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{field} is required")
        return tenant, workspace, account

    @staticmethod
    def _digest(value: dict) -> str:
        encoded = json.dumps(value, sort_keys=True, separators=(",", ":"),
                             ensure_ascii=False, allow_nan=False)
        return hashlib.sha256(encoded.encode("utf-8")).hexdigest()

    def create(
        self, instruction: dict, *, trusted_tenant_ref: str,
        trusted_workspace_ref: str, trusted_account_scope_ref: str,
        idempotency_key: str,
    ) -> dict[str, Any]:
        scope = self._scope(trusted_tenant_ref, trusted_workspace_ref, trusted_account_scope_ref)
        if not isinstance(instruction, dict):
            raise ValueError("instruction must be an object")
        if (instruction.get("tenant_ref"), instruction.get("workspace_ref"),
                instruction.get("account_scope_ref")) != scope:
            raise PermissionError("instruction scope does not match trusted context")
        if instruction.get("financial_domain") != "paper-simulation":
            raise ValueError("instruction must be paper-simulation scoped")
        if instruction.get("status") != "DRAFT" or instruction.get("version") != 1:
            raise ValueError("new instruction must be at DRAFT version 1")
        validated = create_paper_settlement_instruction(
            instruction_ref=instruction.get("instruction_ref"),
            tenant_ref=instruction.get("tenant_ref"),
            workspace_ref=instruction.get("workspace_ref"),
            account_scope_ref=instruction.get("account_scope_ref"),
            source_trade_ref=instruction.get("source_trade_ref"),
            amount=instruction.get("amount"),
            currency=instruction.get("currency"),
            settlement_date=instruction.get("settlement_date"),
            created_at=instruction.get("created_at"),
        )
        if instruction != validated:
            raise ValueError("instruction does not match the canonical DRAFT representation")
        if not isinstance(idempotency_key, str) or not idempotency_key.strip():
            raise ValueError("idempotency_key is required")
        digest = self._digest(instruction)
        payload = json.dumps(instruction, sort_keys=True, separators=(",", ":"),
                             ensure_ascii=False, allow_nan=False)
        instruction_ref = instruction.get("instruction_ref")
        if not isinstance(instruction_ref, str) or not instruction_ref.strip():
            raise ValueError("instruction_ref is required")
        with closing(self._connect()) as connection:
            connection.execute("BEGIN IMMEDIATE")
            try:
                prior = connection.execute(
                    """SELECT create_digest, instruction_json
                       FROM paper_settlement_instructions
                       WHERE tenant_ref=? AND workspace_ref=? AND account_scope_ref=?
                         AND create_idempotency_key=?""",
                    (*scope, idempotency_key),
                ).fetchone()
                if prior:
                    if prior["create_digest"] != digest:
                        raise ValueError("create idempotency key reused with changed instruction")
                    result = json.loads(prior["instruction_json"])
                    connection.execute("COMMIT")
                    return result
                connection.execute(
                    """INSERT INTO paper_settlement_instructions
                       (tenant_ref, workspace_ref, account_scope_ref, instruction_ref,
                        financial_domain, status, version, instruction_json,
                        create_digest, create_idempotency_key)
                       VALUES (?, ?, ?, ?, 'paper-simulation', 'DRAFT', 1, ?, ?, ?)""",
                    (*scope, instruction_ref, payload, digest, idempotency_key),
                )
                connection.execute("COMMIT")
                return json.loads(payload)
            except Exception:
                if connection.in_transaction:
                    connection.execute("ROLLBACK")
                raise

    def transition(
        self, instruction_ref: str, *, trusted_tenant_ref: str,
        trusted_workspace_ref: str, trusted_account_scope_ref: str,
        action: str, event_ref: str, idempotency_key: str,
        actor_ref: str, reason: str, event_at: str, expected_version: int,
        evidence_refs: list[str] | None = None, approver_ref: str | None = None,
        approval_ref: str | None = None,
    ) -> dict[str, Any]:
        scope = self._scope(trusted_tenant_ref, trusted_workspace_ref, trusted_account_scope_ref)
        if not isinstance(instruction_ref, str) or not instruction_ref.strip():
            raise ValueError("instruction_ref is required")
        if not isinstance(idempotency_key, str) or not idempotency_key.strip():
            raise ValueError("idempotency_key is required")
        request = {
            "instruction_ref": instruction_ref, "action": action, "event_ref": event_ref,
            "actor_ref": actor_ref, "reason": reason, "event_at": event_at,
            "expected_version": expected_version, "evidence_refs": evidence_refs,
            "approver_ref": approver_ref, "approval_ref": approval_ref,
        }
        digest = self._digest(request)
        with closing(self._connect()) as connection:
            connection.execute("BEGIN IMMEDIATE")
            try:
                prior = connection.execute(
                    """SELECT request_digest, event_json FROM paper_settlement_events
                       WHERE tenant_ref=? AND workspace_ref=? AND account_scope_ref=?
                         AND instruction_ref=? AND idempotency_key=?""",
                    (*scope, instruction_ref, idempotency_key),
                ).fetchone()
                if prior:
                    if prior["request_digest"] != digest:
                        raise ValueError("transition idempotency key reused with changed request")
                    result = json.loads(prior["event_json"])
                    connection.execute("COMMIT")
                    return result
                row = connection.execute(
                    """SELECT instruction_json, version FROM paper_settlement_instructions
                       WHERE tenant_ref=? AND workspace_ref=? AND account_scope_ref=?
                         AND instruction_ref=?""",
                    (*scope, instruction_ref),
                ).fetchone()
                if row is None:
                    raise LookupError("paper settlement instruction not found in trusted scope")
                if row["version"] != expected_version:
                    raise ValueError("stale settlement instruction version")
                current = json.loads(row["instruction_json"])
                updated = transition_paper_settlement_instruction(
                    current, action=action, event_ref=event_ref, actor_ref=actor_ref,
                    reason=reason, event_at=event_at, expected_version=expected_version,
                    evidence_refs=evidence_refs, approver_ref=approver_ref,
                    approval_ref=approval_ref,
                )
                event = updated["events"][-1]
                event_payload = {
                    "status": "PAPER_SETTLEMENT_EVENT_RECORDED",
                    "tenant_ref": scope[0], "workspace_ref": scope[1],
                    "account_scope_ref": scope[2], "instruction_ref": instruction_ref,
                    "financial_domain": "paper-simulation", "version": updated["version"],
                    **event, "to_status": updated["status"],
                }
                event_json = json.dumps(event_payload, sort_keys=True, separators=(",", ":"),
                                         ensure_ascii=False, allow_nan=False)
                instruction_json = json.dumps(updated, sort_keys=True, separators=(",", ":"),
                                              ensure_ascii=False, allow_nan=False)
                connection.execute(
                    """INSERT INTO paper_settlement_events
                       (tenant_ref, workspace_ref, account_scope_ref, instruction_ref,
                        version, event_ref, idempotency_key, request_digest, event_json)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (*scope, instruction_ref, updated["version"], event_ref,
                     idempotency_key, digest, event_json),
                )
                connection.execute(
                    """UPDATE paper_settlement_instructions
                       SET status=?, version=?, instruction_json=?
                       WHERE tenant_ref=? AND workspace_ref=? AND account_scope_ref=?
                         AND instruction_ref=?""",
                    (updated["status"], updated["version"], instruction_json,
                     *scope, instruction_ref),
                )
                connection.execute("COMMIT")
                return event_payload
            except Exception:
                if connection.in_transaction:
                    connection.execute("ROLLBACK")
                raise

    def get(
        self, instruction_ref: str, *, trusted_tenant_ref: str,
        trusted_workspace_ref: str, trusted_account_scope_ref: str,
    ) -> dict[str, Any]:
        scope = self._scope(trusted_tenant_ref, trusted_workspace_ref, trusted_account_scope_ref)
        with closing(self._connect()) as connection:
            row = connection.execute(
                """SELECT instruction_json FROM paper_settlement_instructions
                   WHERE tenant_ref=? AND workspace_ref=? AND account_scope_ref=?
                     AND instruction_ref=?""",
                (*scope, instruction_ref),
            ).fetchone()
            if row is None:
                raise LookupError("paper settlement instruction not found in trusted scope")
            return json.loads(row["instruction_json"])

    def list_events(
        self, instruction_ref: str, *, trusted_tenant_ref: str,
        trusted_workspace_ref: str, trusted_account_scope_ref: str,
        limit: int = 100,
    ) -> list[dict[str, Any]]:
        scope = self._scope(trusted_tenant_ref, trusted_workspace_ref, trusted_account_scope_ref)
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 1000:
            raise ValueError("limit must be an integer between 1 and 1000")
        with closing(self._connect()) as connection:
            rows = connection.execute(
                """SELECT event_json FROM paper_settlement_events
                   WHERE tenant_ref=? AND workspace_ref=? AND account_scope_ref=?
                     AND instruction_ref=? ORDER BY sequence LIMIT ?""",
                (*scope, instruction_ref, limit),
            ).fetchall()
            return [json.loads(row["event_json"]) for row in rows]
