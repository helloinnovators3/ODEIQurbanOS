"""In-memory tenant/workspace lifecycle registry foundation.

The store is process-local and intended for deterministic tests only. It is not
a durable tenant database, provisioning engine, identity provider or IAM system.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import hashlib
import json
from threading import RLock
from typing import Callable


TRANSITIONS = {
    ("tenant", "TENANT_ACTIVATED", "pending", "active"),
    ("tenant", "TENANT_SUSPENDED", "active", "suspended"),
    ("tenant", "TENANT_REACTIVATED", "suspended", "active"),
    ("tenant", "TENANT_CLOSED", "active", "closed"),
    ("tenant", "TENANT_CLOSED", "suspended", "closed"),
    ("workspace", "WORKSPACE_ACTIVATED", "draft", "active"),
    ("workspace", "WORKSPACE_SUSPENDED", "active", "suspended"),
    ("workspace", "WORKSPACE_REACTIVATED", "suspended", "active"),
    ("workspace", "WORKSPACE_ARCHIVED", "active", "archived"),
    ("workspace", "WORKSPACE_ARCHIVED", "suspended", "archived"),
}
APPROVAL_ACTIONS = {
    "TENANT_SUSPENDED", "TENANT_CLOSED",
    "WORKSPACE_SUSPENDED", "WORKSPACE_ARCHIVED",
}


@dataclass(frozen=True)
class RegistryRecord:
    target_type: str
    tenant_ref: str
    target_ref: str
    status: str
    version: int


@dataclass(frozen=True)
class LifecycleResult:
    record: RegistryRecord
    replayed: bool = False


class InMemoryTenantWorkspaceRegistry:
    """Thread-safe, process-local registry with scoped idempotency."""
    def __init__(self) -> None:
        self.records: dict[tuple[str, str, str], RegistryRecord] = {}
        self.idempotency: dict[tuple[str, str, str, str], tuple[str, LifecycleResult]] = {}
        self.lock = RLock()

    def seed_tenant(self, tenant_ref: str) -> RegistryRecord:
        return self._seed("tenant", tenant_ref, tenant_ref, "pending")

    def seed_workspace(self, tenant_ref: str, workspace_ref: str) -> RegistryRecord:
        return self._seed("workspace", tenant_ref, workspace_ref, "draft")

    def _seed(self, target_type: str, tenant_ref: str, target_ref: str,
              status: str) -> RegistryRecord:
        if any(not isinstance(x, str) or not x.strip()
               for x in (tenant_ref, target_ref)):
            raise ValueError("tenant and target references are required")
        key = (target_type, tenant_ref, target_ref)
        with self.lock:
            if key in self.records:
                raise ValueError("registry record already exists")
            record = RegistryRecord(target_type, tenant_ref, target_ref, status, 0)
            self.records[key] = record
            return record


def _validate(message: dict) -> dict:
    required = {
        "schema_version", "message_type", "message_id", "occurred_at",
        "correlation_id", "tenant_ref", "workspace_ref", "actor_ref",
        "environment", "payload",
    }
    if not isinstance(message, dict) or set(message) != required:
        raise ValueError("lifecycle event envelope is invalid")
    if (message["schema_version"] != "1.0.0"
            or message["message_type"] != "TenantWorkspaceLifecycleEvent"):
        raise ValueError("unsupported lifecycle contract")
    for field in ("message_id", "correlation_id", "tenant_ref", "actor_ref"):
        if not isinstance(message[field], str) or not message[field].strip():
            raise ValueError(f"{field} is required")
    if (not isinstance(message["environment"], str) or message["environment"] not in {
        "development", "test", "paper-simulation", "production"
    }):
        raise ValueError("unsupported environment")
    try:
        occurred = datetime.fromisoformat(message["occurred_at"].replace("Z", "+00:00"))
    except (AttributeError, TypeError, ValueError) as exc:
        raise ValueError("event timestamp must be timezone-aware") from exc
    if occurred.tzinfo is None or occurred.utcoffset() is None:
        raise ValueError("event timestamp must be timezone-aware")
    payload = message["payload"]
    fields = {
        "target_type", "target_ref", "action", "before_status", "after_status",
        "expected_state_version", "resulting_state_version", "idempotency_key",
        "policy_decision_ref", "approval_ref", "reason", "evidence_refs",
    }
    if not isinstance(payload, dict) or set(payload) != fields:
        raise ValueError("lifecycle payload is invalid")
    if (not isinstance(payload["target_type"], str)
            or not isinstance(payload["action"], str)
            or (payload["before_status"] is not None and not isinstance(payload["before_status"], str))
            or not isinstance(payload["after_status"], str)):
        raise ValueError("lifecycle transition fields have invalid types")
    transition = (payload["target_type"], payload["action"],
                  payload["before_status"], payload["after_status"])
    if transition not in TRANSITIONS:
        raise ValueError("invalid lifecycle state transition")
    if not isinstance(payload["target_ref"], str) or not payload["target_ref"].strip():
        raise ValueError("target reference is required")
    if payload["target_type"] == "tenant":
        if message["workspace_ref"] is not None or payload["target_ref"] != message["tenant_ref"]:
            raise ValueError("tenant lifecycle event must not claim workspace scope")
    elif (not isinstance(message["workspace_ref"], str)
          or message["workspace_ref"] != payload["target_ref"]):
        raise ValueError("workspace target must match envelope workspace scope")
    expected = payload["expected_state_version"]
    resulting = payload["resulting_state_version"]
    if (isinstance(expected, bool) or not isinstance(expected, int) or expected < 0
            or isinstance(resulting, bool) or not isinstance(resulting, int)
            or resulting != expected + 1):
        raise ValueError("state version must advance exactly once")
    if not isinstance(payload["idempotency_key"], str) or len(payload["idempotency_key"]) < 16:
        raise ValueError("idempotency key is too short")
    if (not isinstance(payload["policy_decision_ref"], str)
            or not payload["policy_decision_ref"].strip()
            or not isinstance(payload["reason"], str) or len(payload["reason"]) < 8
            or not isinstance(payload["evidence_refs"], list) or not payload["evidence_refs"]
            or any(not isinstance(x, str) or not x.strip() for x in payload["evidence_refs"])):
        raise ValueError("policy, reason and evidence are required")
    if payload["action"] in APPROVAL_ACTIONS and (
        not isinstance(payload["approval_ref"], str) or not payload["approval_ref"].strip()
    ):
        raise PermissionError("independent approval is required")
    return payload


def apply_lifecycle_event(message: dict, *, trusted_tenant_ref: str,
                          trusted_workspace_ref: str | None,
                          authorize: Callable[[dict], bool],
                          approval_valid: Callable[[str, str], bool],
                          audit: Callable[[dict], object],
                          registry: InMemoryTenantWorkspaceRegistry) -> LifecycleResult:
    """Validate and apply one event; policy, approval and audit fail closed."""
    payload = _validate(message)
    if not isinstance(registry, InMemoryTenantWorkspaceRegistry):
        raise ValueError("an in-memory tenant/workspace registry is required")
    if message["tenant_ref"] != trusted_tenant_ref:
        raise PermissionError("event does not match trusted tenant scope")
    if payload["target_type"] == "workspace" and (
        message["workspace_ref"] != trusted_workspace_ref
    ):
        raise PermissionError("event does not match trusted workspace scope")
    if not callable(authorize) or not callable(approval_valid) or not callable(audit):
        raise ValueError("policy, approval and audit handlers must be callable")
    if authorize(message) is not True:
        raise PermissionError("current policy does not permit lifecycle event")
    if payload["action"] in APPROVAL_ACTIONS and (
        approval_valid(payload["approval_ref"], payload["action"]) is not True
    ):
        raise PermissionError("independent approval is invalid")

    try:
        canonical = json.dumps(message, sort_keys=True, separators=(",", ":"),
                               ensure_ascii=False, allow_nan=False)
    except (TypeError, ValueError) as exc:
        raise ValueError("lifecycle event must contain canonical JSON values") from exc
    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    target_type = payload["target_type"]
    target_ref = payload["target_ref"]
    idem_key = (trusted_tenant_ref, target_type, target_ref, payload["idempotency_key"])
    record_key = (target_type, trusted_tenant_ref, target_ref)

    with registry.lock:
        prior = registry.idempotency.get(idem_key)
        if prior is not None:
            if prior[0] != digest:
                raise ValueError("idempotency key reused with changed lifecycle event")
            return LifecycleResult(prior[1].record, replayed=True)

        current = registry.records.get(record_key)
        if current is None:
            raise ValueError("tenant/workspace registry record does not exist")
        if (payload["expected_state_version"] != current.version
                or payload["before_status"] != current.status):
            raise ValueError("registry state version or status conflict")
        if payload["resulting_state_version"] != current.version + 1:
            raise ValueError("registry version must advance exactly once")

        if target_type == "workspace":
            tenant = registry.records.get(("tenant", trusted_tenant_ref, trusted_tenant_ref))
            if tenant is None or tenant.status != "active":
                raise PermissionError("workspace lifecycle requires an active tenant")
        if target_type == "tenant" and payload["after_status"] == "closed":
            remaining = [
                item for item in registry.records.values()
                if item.target_type == "workspace"
                and item.tenant_ref == trusted_tenant_ref
                and item.status != "archived"
            ]
            if remaining:
                raise ValueError("tenant closure requires all workspaces to be archived")

        # Audit must succeed before the in-memory state is changed.
        audit(message)
        updated = RegistryRecord(target_type, trusted_tenant_ref, target_ref,
                                 payload["after_status"], current.version + 1)
        result = LifecycleResult(updated)
        registry.records[record_key] = updated
        registry.idempotency[idem_key] = (digest, result)
        return result
