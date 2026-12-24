"""Process-local replay protection for authenticated OQ-22 webhook deliveries.

Production deployments must replace this guard with a durable, shared,
transactional replay store. This module never dispatches HTTP requests.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from threading import RLock

from .webhooks import verify_webhook_signature


class WebhookReplayError(ValueError):
    """Raised when a webhook delivery is replayed or cannot be safely recorded."""


class WebhookReplayGuard:
    """Verify and atomically claim a delivery identifier within one process."""

    def __init__(self, *, retention_seconds: int = 900, max_entries: int = 100_000) -> None:
        if isinstance(retention_seconds, bool) or not isinstance(retention_seconds, int) or retention_seconds <= 0:
            raise ValueError("retention_seconds must be a positive integer")
        if isinstance(max_entries, bool) or not isinstance(max_entries, int) or max_entries <= 0:
            raise ValueError("max_entries must be a positive integer")
        self._retention = timedelta(seconds=retention_seconds)
        self._max_entries = max_entries
        self._lock = RLock()
        self._seen: dict[tuple[str, str, str, str], datetime] = {}

    def accept(
        self,
        *,
        tenant_ref: str,
        workspace_ref: str,
        endpoint_ref: str,
        delivery_id: str,
        raw_body: bytes,
        timestamp: str,
        signature_hex: str,
        secret: bytes,
        now: datetime | None = None,
        tolerance_seconds: int = 300,
    ) -> dict:
        """Authenticate exact bytes, then claim the scoped delivery ID once."""
        for field, value in (
            ("tenant_ref", tenant_ref), ("workspace_ref", workspace_ref),
            ("endpoint_ref", endpoint_ref), ("delivery_id", delivery_id),
        ):
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{field} is required")
        current = now if now is not None else datetime.now(timezone.utc)
        if not isinstance(current, datetime) or current.tzinfo is None or current.utcoffset() is None:
            raise ValueError("now must be timezone-aware")
        current = current.astimezone(timezone.utc)
        if isinstance(tolerance_seconds, bool) or not isinstance(tolerance_seconds, int) or tolerance_seconds < 0:
            raise ValueError("tolerance_seconds must be a non-negative integer")
        verify_webhook_signature(
            raw_body, timestamp, signature_hex, secret,
            now=current, tolerance_seconds=tolerance_seconds,
        )
        key = (tenant_ref, workspace_ref, endpoint_ref, delivery_id)
        with self._lock:
            expired = [item for item, expiry in self._seen.items() if expiry <= current]
            for item in expired:
                del self._seen[item]
            if key in self._seen:
                raise WebhookReplayError("webhook delivery has already been accepted")
            if len(self._seen) >= self._max_entries:
                raise WebhookReplayError("replay guard capacity reached; fail closed")
            self._seen[key] = current + self._retention
        return {
            "accepted": True,
            "tenant_ref": tenant_ref,
            "workspace_ref": workspace_ref,
            "endpoint_ref": endpoint_ref,
            "delivery_id": delivery_id,
            "recorded_at": current.isoformat().replace("+00:00", "Z"),
            "replay_protection": "process-local",
        }
