"""Pure webhook delivery lifecycle rules for OQ-22.

This module validates state transitions only. It does not persist deliveries,
dispatch HTTP requests, schedule jobs, or provide durable replay protection.
"""
from __future__ import annotations

from datetime import datetime


_TRANSITIONS = {
    "PENDING": {"IN_FLIGHT", "DEAD_LETTER"},
    "IN_FLIGHT": {"DELIVERED", "RETRY_SCHEDULED", "DEAD_LETTER"},
    "RETRY_SCHEDULED": {"IN_FLIGHT", "DEAD_LETTER"},
    "DEAD_LETTER": {"RETRY_SCHEDULED"},
}
_TERMINAL = {"DELIVERED"}
_STATES = set(_TRANSITIONS) | _TERMINAL


def _instant(value: object, field: str) -> datetime:
    if not isinstance(value, str):
        raise ValueError(f"{field} must be an ISO-8601 string")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field} must be a valid ISO-8601 timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field} must include a timezone")
    return parsed


def transition_webhook_delivery(
    current_state: str,
    next_state: str,
    *,
    attempt_count: int,
    max_attempts: int,
    transitioned_at: str,
    previous_transition_at: str | None = None,
    next_attempt_at: str | None = None,
    operator_ref: str | None = None,
    independently_approved: bool = False,
) -> dict:
    """Validate a delivery transition and return its canonical state.

    Attempt count increases only when entering IN_FLIGHT. Retry scheduling
    requires a future due time and remaining attempt budget. Replaying a
    DEAD_LETTER delivery requires a distinct operator reference and literal
    True approval. No persistence or network side effects occur here.
    """
    if not isinstance(current_state, str) or current_state not in _STATES:
        raise ValueError("unknown current delivery state")
    if current_state in _TERMINAL:
        raise ValueError("terminal delivery state cannot transition")
    if not isinstance(next_state, str) or next_state not in _TRANSITIONS[current_state]:
        raise ValueError("webhook delivery transition is not permitted")

    for value, field in ((attempt_count, "attempt_count"), (max_attempts, "max_attempts")):
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError(f"{field} must be a non-negative integer")
    if max_attempts < 1 or attempt_count > max_attempts:
        raise ValueError("attempt counters are outside the permitted range")

    now = _instant(transitioned_at, "transitioned_at")
    if previous_transition_at is not None:
        previous = _instant(previous_transition_at, "previous_transition_at")
        if now < previous:
            raise ValueError("transition timestamp cannot move backwards")

    entering_attempt = next_state == "IN_FLIGHT"
    updated_attempts = attempt_count + 1 if entering_attempt else attempt_count
    if updated_attempts > max_attempts:
        raise ValueError("maximum delivery attempts exceeded")

    if next_state == "RETRY_SCHEDULED":
        if next_attempt_at is None:
            raise ValueError("retry scheduling requires next_attempt_at")
        due = _instant(next_attempt_at, "next_attempt_at")
        if due <= now:
            raise ValueError("next_attempt_at must be after transition time")
        if attempt_count >= max_attempts:
            raise ValueError("maximum delivery attempts reached")
    elif next_attempt_at is not None:
        raise ValueError("next_attempt_at is only valid for retry scheduling")

    if current_state == "DEAD_LETTER" and next_state == "RETRY_SCHEDULED":
        if not isinstance(operator_ref, str) or len(operator_ref.strip()) < 3:
            raise ValueError("dead-letter replay requires operator_ref")
        if independently_approved is not True:
            raise ValueError("dead-letter replay requires independent approval")
    elif operator_ref is not None or independently_approved is not False:
        raise ValueError("operator replay fields are only valid for dead-letter replay")

    return {
        "state": next_state,
        "attempt_count": updated_attempts,
        "max_attempts": max_attempts,
        "transitioned_at": transitioned_at,
        "next_attempt_at": next_attempt_at,
        "terminal": next_state in _TERMINAL or next_state == "DEAD_LETTER",
    }
