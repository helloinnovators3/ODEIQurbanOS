"""Audited authorization orchestration for ODEIQurbanOS.

Authentication, policy decision issuance and business execution are external
responsibilities. This boundary validates a supplied decision, optionally
checks durable session revocation, and records an audit event before returning
permission to the caller.
"""
from __future__ import annotations

from datetime import datetime
from typing import Protocol

from .audit import AuditSink, build_audit_event, record_authorization_event
from .policy import NonceStore, evaluate_authorization


class SessionRevocationStore(Protocol):
    """Trusted, durable session-revocation lookup used by request authorization."""

    def is_revoked(
        self, session_id: str, *, tenant_ref: str, workspace_ref: str,
        now: datetime,
    ) -> bool:
        """Return whether this exact scoped session is currently revoked."""


def authorize_with_audit(
    request: dict,
    decision: dict,
    actor_context: dict,
    *,
    expected_audience: str,
    now: datetime,
    nonce_store: NonceStore,
    audit_sink: AuditSink,
    event_id: str,
    session_revocation_store: SessionRevocationStore | None = None,
    session_id: str | None = None,
) -> bool:
    """Return True only after policy validation and successful audit append.

    When session_revocation_store is supplied, session_id is mandatory and the
    scoped revocation lookup runs before policy evaluation on every invocation.
    A revoked session, incomplete integration or storage failure fails closed
    and is audited as a denial where the audit sink remains available.

    Omitting both revocation arguments preserves the original policy-only
    foundation for isolated tests and non-authenticated internal callers. A
    protected production request must always supply both arguments. Denials
    are audited and re-raised; audit-sink failures prevent permit return.
    No business action is executed here.
    """
    try:
        if (session_revocation_store is None) != (session_id is None):
            raise ValueError("session revocation store and session_id must be supplied together")
        if session_revocation_store is not None:
            if not isinstance(session_id, str) or not session_id.strip():
                raise ValueError("session_id must be a non-empty string")
            if session_revocation_store.is_revoked(
                session_id,
                tenant_ref=actor_context["tenant_ref"],
                workspace_ref=actor_context["workspace_ref"],
                now=now,
            ):
                raise ValueError("session has been revoked")

        result = evaluate_authorization(
            request, decision, actor_context,
            expected_audience=expected_audience, now=now,
            nonce_store=nonce_store,
        )
    except Exception as exc:
        event = build_audit_event(
            event_id=event_id, now=now, actor_context=actor_context,
            request=request, decision=decision, outcome="DENY",
            reason_code=type(exc).__name__,
        )
        record_authorization_event(audit_sink, event)
        raise

    event = build_audit_event(
        event_id=event_id, now=now, actor_context=actor_context,
        request=request, decision=decision, outcome="PERMIT",
        reason_code=result.reason_code,
    )
    record_authorization_event(audit_sink, event)
    return True
