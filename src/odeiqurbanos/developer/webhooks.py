"""Bounded HMAC verification for versioned ODEIQurbanOS webhook deliveries.

The caller must obtain the secret from an approved secret manager, persist
delivery IDs for replay prevention, enforce tenant/endpoint ownership, and
perform network/queue operations outside this module.
"""
from datetime import datetime, timezone
import hashlib
import hmac


def verify_webhook_signature(
    raw_body: bytes,
    timestamp: str,
    signature_hex: str,
    secret: bytes,
    *,
    now: datetime | None = None,
    tolerance_seconds: int = 300,
) -> bool:
    """Verify HMAC-SHA256 over timestamp + dot + exact raw_body bytes."""
    if not isinstance(raw_body, bytes):
        raise ValueError("raw_body must be bytes")
    if not isinstance(secret, bytes) or not secret:
        raise ValueError("secret must be non-empty bytes")
    if not isinstance(signature_hex, str) or len(signature_hex) != 64:
        raise ValueError("signature must be a 64-character hexadecimal digest")
    try:
        supplied = bytes.fromhex(signature_hex)
    except ValueError as exc:
        raise ValueError("signature must be hexadecimal") from exc
    if len(supplied) != hashlib.sha256().digest_size:
        raise ValueError("signature must be a SHA-256 digest")
    if not isinstance(timestamp, str):
        raise ValueError("timestamp must be an ISO-8601 string")
    try:
        parsed = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("timestamp must be valid ISO-8601") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("timestamp must include a timezone")
    if isinstance(tolerance_seconds, bool) or not isinstance(tolerance_seconds, int) or tolerance_seconds < 0:
        raise ValueError("tolerance_seconds must be a non-negative integer")
    current = now if now is not None else datetime.now(timezone.utc)
    if not isinstance(current, datetime) or current.tzinfo is None or current.utcoffset() is None:
        raise ValueError("now must be a timezone-aware datetime")
    if abs((current - parsed).total_seconds()) > tolerance_seconds:
        raise ValueError("timestamp outside permitted tolerance")
    try:
        timestamp_bytes = timestamp.encode("ascii")
    except UnicodeEncodeError as exc:
        raise ValueError("timestamp must contain ASCII characters") from exc
    expected = hmac.new(secret, timestamp_bytes + b"." + raw_body, hashlib.sha256).digest()
    if not hmac.compare_digest(expected, supplied):
        raise ValueError("signature mismatch")
    return True
