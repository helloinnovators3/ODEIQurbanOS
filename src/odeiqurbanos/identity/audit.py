"""Authorization audit boundary.

The sink is injected by the host application. Production must provide a durable,
tamper-evident implementation with atomic writes, access controls, retention and
independent monitoring. This module intentionally provides no fake persistence.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import hashlib
import json
from typing import Protocol


@dataclass(frozen=True)
class AuthorizationAuditEvent:
    event_id: str
    occurred_at: str
    actor_ref: str
    tenant_ref: str
    workspace_ref: str
    action: str
    resource_ref: str
    decision_ref: str | None
    outcome: str
    reason_code: str
    request_digest: str


class AuditSink(Protocol):
    def append(self, event: AuthorizationAuditEvent) -> None:
        """Persist the event or raise; callers must fail closed on failure."""


def build_audit_event(*, event_id: str, now: datetime, actor_context: dict,
                      request: dict, decision: dict | None,
                      outcome: str, reason_code: str) -> AuthorizationAuditEvent:
    if now.tzinfo is None:
        raise ValueError("audit timestamp must include timezone")
    payload = request.get("payload", {})
    required = ("actor_ref", "tenant_ref", "workspace_ref", "action", "resource_ref")
    if any(not payload.get(key) for key in required):
        raise ValueError("audit request context is incomplete")
    canonical = json.dumps(request, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    digest = "sha256:" + hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    return AuthorizationAuditEvent(
        event_id=event_id,
        occurred_at=now.astimezone(timezone.utc).isoformat().replace("+00:00", "Z"),
        actor_ref=str(actor_context.get("actor_ref", "unknown")),
        tenant_ref=str(actor_context.get("tenant_ref", "unknown")),
        workspace_ref=str(actor_context.get("workspace_ref", "unknown")),
        action=str(payload["action"]),
        resource_ref=str(payload["resource_ref"]),
        decision_ref=(str(decision.get("payload", {}).get("decision_ref"))
                      if decision and decision.get("payload", {}).get("decision_ref") else None),
        outcome=outcome,
        reason_code=reason_code,
        request_digest=digest,
    )


def record_authorization_event(sink: AuditSink, event: AuthorizationAuditEvent) -> None:
    """Append evidence; propagate sink failures so the caller cannot proceed."""
    sink.append(event)


class InMemoryAuditSink:
    """Test-only sink. Not durable, tamper-evident, concurrent-safe or production-ready."""
    def __init__(self) -> None:
        self.events: list[AuthorizationAuditEvent] = []

    def append(self, event: AuthorizationAuditEvent) -> None:
        if any(existing.event_id == event.event_id for existing in self.events):
            raise ValueError("duplicate audit event id")
        self.events.append(event)
