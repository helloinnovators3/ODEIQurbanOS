"""Audited authorization orchestration for ODEIQurbanOS.

Authentication, policy decision issuance and business execution are external
responsibilities. This boundary validates a supplied decision and records an
audit event before returning permission to the caller.
"""
from __future__ import annotations

from datetime import datetime
from .audit import AuditSink, build_audit_event, record_authorization_event
from .policy import NonceStore, evaluate_authorization


def authorize_with_audit(request: dict, decision: dict, actor_context: dict, *,
                         expected_audience: str, now: datetime,
                         nonce_store: NonceStore, audit_sink: AuditSink,
                         event_id: str) -> bool:
    """Return True only after policy validation and successful audit append.

    Denials are audited and re-raised. Audit-sink failures propagate and prevent
    a permit from being returned. No business action is executed here.
    """
    try:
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
