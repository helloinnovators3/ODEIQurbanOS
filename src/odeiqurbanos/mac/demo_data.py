"""Fail-closed, in-memory MAC demo-data lifecycle state machine.

This is a deterministic test/development foundation only. Replace the in-memory
repository and callbacks with transactional durable infrastructure before use.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from threading import RLock
from typing import Callable


ACTIONS = {"TURN_ON", "TURN_OFF", "HIDE", "SHOW", "SEED", "RESET", "REMOVE"}
DESTRUCTIVE = {"RESET", "REMOVE"}


@dataclass(frozen=True)
class DemoNamespace:
    tenant_ref: str
    workspace_ref: str
    namespace_ref: str
    enabled: bool = False
    visible: bool = True
    dataset_ref: str | None = None
    removed: bool = False
    version: int = 0


@dataclass(frozen=True)
class DemoCommandResult:
    namespace: DemoNamespace
    replayed: bool = False


class InMemoryDemoDataStore:
    """Test-only state store with process-local atomic command serialization.

    The lock prevents lost updates among threads sharing this object. It does
    not coordinate processes, survive restarts, or provide durable transactions.
    """
    def __init__(self) -> None:
        self.namespaces: dict[tuple[str, str, str], DemoNamespace] = {}
        self.idempotency: dict[tuple[str, str, str, str], tuple[str, DemoCommandResult]] = {}
        self.lock = RLock()


def _execute_demo_data_command_locked(command: dict, *, trusted_tenant_ref: str,
                              trusted_workspace_ref: str,
                              authorize: Callable[[dict], bool],
                              approval_valid: Callable[[str, str], bool],
                              synthetic_dataset_exists: Callable[[str], bool],
                              store: InMemoryDemoDataStore) -> DemoCommandResult:
    """Apply one scoped command; no external side effects or real-data access."""
    if not isinstance(command, dict):
        raise ValueError("demo-data command must be an object")
    if not isinstance(store, InMemoryDemoDataStore):
        raise ValueError("an in-memory demo-data store is required")
    if not all(isinstance(value, str) and value.strip() for value in
               (trusted_tenant_ref, trusted_workspace_ref)):
        raise ValueError("trusted tenant and workspace are required")
    if command.get("environment") not in ("development", "test") or not isinstance(command.get("environment"), str):
        raise ValueError("demo data is restricted to development and test")
    if command.get("tenant_ref") != trusted_tenant_ref or command.get("workspace_ref") != trusted_workspace_ref:
        raise ValueError("command does not match trusted tenant/workspace")
    if command.get("synthetic_only") is not True or command.get("external_side_effects") is not False:
        raise ValueError("demo data must be synthetic-only with no external side effects")
    payload = command.get("payload")
    if not isinstance(payload, dict):
        raise ValueError("demo-data command payload must be an object")
    action = payload.get("action")
    if not isinstance(action, str) or action not in ACTIONS:
        raise ValueError("unsupported demo-data action")
    for key in ("command_ref", "namespace_ref", "idempotency_key", "policy_decision_ref", "reason"):
        if not isinstance(payload.get(key), str) or not payload[key].strip():
            raise ValueError(f"missing command field: {key}")
    if len(payload["idempotency_key"]) < 16 or len(payload["reason"]) < 8:
        raise ValueError("idempotency key or reason is too short")
    if not isinstance(payload.get("scope"), str) or payload["scope"] not in ("workspace", "tenant"):
        raise ValueError("unsupported demo-data scope")
    if not isinstance(payload.get("namespace_ref"), str) or not payload["namespace_ref"].strip():
        raise ValueError("namespace reference is required")
    if (not isinstance(payload.get("expected_state_version"), int)
            or isinstance(payload.get("expected_state_version"), bool)
            or payload["expected_state_version"] < 0):
        raise ValueError("expected state version must be a non-negative integer")
    if not callable(authorize) or not callable(approval_valid) or not callable(synthetic_dataset_exists):
        raise ValueError("demo-data policy, approval and dataset validators must be callable")
    if authorize(command) is not True:
        raise PermissionError("current policy does not permit demo-data command")
    if action in DESTRUCTIVE:
        approval = payload.get("approval_ref")
        if (not isinstance(approval, str) or not approval.strip()
                or approval_valid(approval, action) is not True):
            raise PermissionError("independent approval is required")
    if action == "SEED":
        dataset = payload.get("dataset_ref")
        if (not isinstance(dataset, str) or not dataset.strip()
                or synthetic_dataset_exists(dataset) is not True):
            raise ValueError("SEED requires a known synthetic dataset")

    tenant = trusted_tenant_ref
    workspace = trusted_workspace_ref if payload["scope"] == "workspace" else "*"
    key = (tenant, workspace, payload["namespace_ref"])
    idem_key = (*key, payload["idempotency_key"])
    try:
        canonical_command = json.dumps(
            command, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
            allow_nan=False,
        )
    except (TypeError, ValueError) as exc:
        raise ValueError("demo-data command must contain only canonical JSON values") from exc
    command_digest = hashlib.sha256(canonical_command.encode("utf-8")).hexdigest()
    if idem_key in store.idempotency:
        prior_digest, prior_result = store.idempotency[idem_key]
        if prior_digest != command_digest:
            raise ValueError("idempotency key reused with changed demo-data command")
        return DemoCommandResult(prior_result.namespace, replayed=True)

    current = store.namespaces.get(key) or DemoNamespace(tenant, workspace, payload["namespace_ref"])
    if current.removed:
        raise ValueError("demo namespace has been removed")
    if payload["expected_state_version"] != current.version:
        raise ValueError("demo namespace state version conflict")

    changes = {}
    if action == "TURN_ON":
        changes["enabled"] = True
    elif action == "TURN_OFF":
        changes["enabled"] = False
    elif action == "HIDE":
        changes["visible"] = False
    elif action == "SHOW":
        changes["visible"] = True
    elif action == "SEED":
        changes.update(enabled=True, dataset_ref=payload["dataset_ref"])
    elif action == "RESET":
        changes.update(enabled=False, dataset_ref=None)
    elif action == "REMOVE":
        changes.update(enabled=False, visible=False, dataset_ref=None, removed=True)

    updated = DemoNamespace(**{**current.__dict__, **changes, "version": current.version + 1})
    result = DemoCommandResult(updated)
    store.namespaces[key] = updated
    store.idempotency[idem_key] = (command_digest, result)
    return result


def execute_demo_data_command(command: dict, *, trusted_tenant_ref: str,
                              trusted_workspace_ref: str,
                              authorize: Callable[[dict], bool],
                              approval_valid: Callable[[str, str], bool],
                              synthetic_dataset_exists: Callable[[str], bool],
                              store: InMemoryDemoDataStore) -> DemoCommandResult:
    """Serialize commands sharing one in-memory store instance.

    Production adapters must replace this process-local guarantee with a
    database transaction and unique constraints.
    """
    if not isinstance(store, InMemoryDemoDataStore):
        raise ValueError("an in-memory demo-data store is required")
    with store.lock:
        return _execute_demo_data_command_locked(
            command, trusted_tenant_ref=trusted_tenant_ref,
            trusted_workspace_ref=trusted_workspace_ref, authorize=authorize,
            approval_valid=approval_valid,
            synthetic_dataset_exists=synthetic_dataset_exists, store=store,
        )
