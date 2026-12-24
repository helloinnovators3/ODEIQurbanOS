"""Fail-closed authorization decision evaluator for ODEIQurbanOS.

The caller MUST supply an actor context already authenticated by a trusted
identity adapter. This module does not verify JWTs, passwords, MFA challenges,
signatures or identity-provider sessions. It is a deterministic policy-boundary
component, not a complete production authorization service.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import re
from typing import Protocol

_DIGEST = re.compile(r"^sha256:[a-f0-9]{64}$")
_HIGH_RISK = frozenset({"high", "critical"})


class NonceStore(Protocol):
    """Atomic, durable nonce consumption is required in production."""
    def consume_once(self, nonce: str, expires_at: datetime) -> bool:
        """Return True only when nonce was not previously consumed."""


@dataclass(frozen=True)
class AuthorizationResult:
    permitted: bool
    reason_code: str


def _instant(value: str) -> datetime:
    if not isinstance(value, str):
        raise ValueError("timestamp must be an ISO-8601 string")
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("timestamp must include a timezone")
    return parsed.astimezone(timezone.utc)


def evaluate_authorization(
    request: dict,
    decision: dict,
    actor_context: dict,
    *,
    expected_audience: str,
    now: datetime,
    nonce_store: NonceStore,
) -> AuthorizationResult:
    """Validate trusted actor scope and an exact, short-lived PERMIT decision.

    All malformed, stale, mismatched, replayed or non-PERMIT inputs fail closed
    by raising ValueError. No external action is executed by this function.
    """
    if now.tzinfo is None:
        raise ValueError("evaluation time must include a timezone")
    now = now.astimezone(timezone.utc)

    required_actor = (
        "actor_ref", "tenant_ref", "workspace_ref", "audience",
        "session_status", "issued_at", "expires_at", "environment",
        "mfa_satisfied", "assurance_level",
    )
    if any(key not in actor_context or actor_context[key] is None for key in required_actor):
        raise ValueError("trusted actor context is incomplete")
    if any(isinstance(actor_context[key], str) and not actor_context[key].strip() for key in required_actor):
        raise ValueError("trusted actor context is incomplete")
    if actor_context["session_status"] != "active":
        raise ValueError("session is not active")
    if actor_context["audience"] != expected_audience:
        raise ValueError("token audience mismatch")
    if _instant(actor_context["issued_at"]) > now or _instant(actor_context["expires_at"]) <= now:
        raise ValueError("session is not currently valid")

    req = request.get("payload", {})
    permit = decision.get("payload", {})
    bindings = {
        "actor_ref": "actor_ref",
        "tenant_ref": "tenant_ref",
        "workspace_ref": "workspace_ref",
        "action": "action",
        "resource_ref": "resource_ref",
        "environment": "environment",
        "parameter_digest": "parameter_digest",
    }
    if any(not req.get(key) for key in (*bindings.keys(), "risk_class", "purpose")):
        raise ValueError("authorization request is incomplete")
    for key in ("actor_ref", "tenant_ref", "workspace_ref", "environment"):
        if req[key] != actor_context[key]:
            raise ValueError("request does not match trusted actor scope")

    if req["risk_class"] not in {"low", "medium", "high", "critical"}:
        raise ValueError("unknown risk class")
    if req["risk_class"] in _HIGH_RISK and not (
        actor_context["mfa_satisfied"] is True
        and actor_context["assurance_level"] == "high"
    ):
        raise ValueError("high-risk action requires high-assurance MFA")
    if not _DIGEST.fullmatch(req["parameter_digest"]):
        raise ValueError("request parameter digest is invalid")

    if any(not permit.get(field) for field in (
        "decision_ref", "policy_version", "nonce", "issued_at", "expires_at",
        "outcome", "parameter_digest", "actor_ref", "tenant_ref",
        "workspace_ref", "action", "resource_ref", "environment",
    )):
        raise ValueError("policy decision is incomplete")
    if any(req[request_field] != permit[decision_field]
           for request_field, decision_field in bindings.items()):
        raise ValueError("policy decision does not bind exact request")
    if permit["outcome"] != "PERMIT":
        raise ValueError("policy decision does not permit the action")
    issued_at = _instant(permit["issued_at"])
    expires_at = _instant(permit["expires_at"])
    if issued_at > now or expires_at <= now or expires_at <= issued_at:
        raise ValueError("policy permit is not currently valid")
    if not _DIGEST.fullmatch(permit["parameter_digest"]):
        raise ValueError("policy decision parameter digest is invalid")
    if not nonce_store.consume_once(permit["nonce"], expires_at):
        raise ValueError("policy decision nonce has already been consumed")
    return AuthorizationResult(True, "POLICY_PERMIT_VALIDATED")


class InMemoryNonceStore:
    """Test/development-only nonce store; not safe across processes or restarts."""
    def __init__(self) -> None:
        self._seen: set[str] = set()

    def consume_once(self, nonce: str, expires_at: datetime) -> bool:
        if not nonce or nonce in self._seen:
            return False
        self._seen.add(nonce)
        return True
