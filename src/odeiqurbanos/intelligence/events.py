"""Fail-closed normalizer checks for market-intelligence event envelopes.

The validator handles metadata only. It does not fetch, store, redistribute,
summarize, or license third-party article content.
"""
from __future__ import annotations

from datetime import datetime
import re

CATEGORIES = {
    "market", "company", "earnings", "macro_economic", "regulatory",
    "geopolitical", "corporate_action", "credit", "other",
}
USES = {"display", "research", "backtest", "ai_inference", "derived_data", "redistribution", "archive"}
DIGEST = re.compile(r"^sha256:[a-f0-9]{64}$")


def _text(value: object, field: str, *, maximum: int | None = None) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty string")
    if maximum is not None and len(value) > maximum:
        raise ValueError(f"{field} exceeds maximum length")
    return value


def _time(value: object, field: str) -> datetime:
    if not isinstance(value, str):
        raise ValueError(f"{field} must be an ISO-8601 timestamp")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field} must be a valid ISO-8601 timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field} must include a timezone")
    return parsed


def validate_market_intelligence_event(message: dict, *, trusted_tenant_ref: str,
                                       trusted_workspace_ref: str) -> dict:
    """Validate and return a detached metadata copy bound to trusted scope."""
    if not isinstance(message, dict):
        raise ValueError("message must be an object")
    envelope = {
        "schema_version", "message_type", "message_id", "occurred_at",
        "recorded_at", "correlation_id", "tenant_ref", "workspace_ref",
        "environment", "actor_ref", "data_classification", "provenance", "payload",
    }
    if set(message) != envelope:
        raise ValueError("message envelope has missing or unknown fields")
    if message["schema_version"] != "1.0.0" or message["message_type"] != "MarketIntelligenceEvent":
        raise ValueError("unsupported market-intelligence message")
    for field in ("message_id", "correlation_id", "tenant_ref", "workspace_ref", "actor_ref"):
        _text(message[field], field)
    if message["tenant_ref"] != _text(trusted_tenant_ref, "trusted_tenant_ref"):
        raise PermissionError("tenant scope mismatch")
    if message["workspace_ref"] != _text(trusted_workspace_ref, "trusted_workspace_ref"):
        raise PermissionError("workspace scope mismatch")
    if not isinstance(message["environment"], str) or message["environment"] not in {"development", "test", "paper-simulation", "production"}:
        raise ValueError("unsupported environment")
    if not isinstance(message["data_classification"], str) or message["data_classification"] not in {"public", "internal", "confidential", "restricted"}:
        raise ValueError("unsupported data classification")
    occurred = _time(message["occurred_at"], "occurred_at")
    recorded = _time(message["recorded_at"], "recorded_at")
    if recorded < occurred:
        raise ValueError("recorded_at cannot precede occurred_at")

    provenance = message["provenance"]
    required_provenance = {"source_ref", "source_record_ref", "content_digest",
                           "source_rights_ref", "transformation_version"}
    if not isinstance(provenance, dict) or set(provenance) != required_provenance:
        raise ValueError("provenance shape is invalid")
    for field, value in provenance.items():
        _text(value, field)
    if not DIGEST.fullmatch(provenance["content_digest"]):
        raise ValueError("content_digest must be a lowercase SHA-256 digest")

    payload = message["payload"]
    fields = {"event_ref", "event_category", "headline", "summary", "published_at",
              "observed_at", "impact", "sentiment", "instrument_refs", "geography",
              "permitted_uses", "retention_until"}
    if not isinstance(payload, dict) or set(payload) != fields:
        raise ValueError("event payload has missing or unknown fields")
    _text(payload["event_ref"], "event_ref")
    if not isinstance(payload["event_category"], str) or payload["event_category"] not in CATEGORIES:
        raise ValueError("unsupported event category")
    _text(payload["headline"], "headline", maximum=500)
    _text(payload["summary"], "summary", maximum=2000)
    published = _time(payload["published_at"], "published_at")
    observed = _time(payload["observed_at"], "observed_at")
    if observed < published:
        raise ValueError("observed_at cannot precede published_at")
    if not isinstance(payload["impact"], str) or payload["impact"] not in {"unknown", "low", "medium", "high", "critical"}:
        raise ValueError("unsupported impact")
    if not isinstance(payload["sentiment"], str) or payload["sentiment"] not in {"unknown", "negative", "neutral", "positive", "mixed"}:
        raise ValueError("unsupported sentiment")
    for field in ("instrument_refs", "geography", "permitted_uses"):
        values = payload[field]
        if not isinstance(values, list) or any(not isinstance(value, str) or not value.strip() for value in values):
            raise ValueError(f"{field} contains an invalid value")
        if len(values) != len(set(values)):
            raise ValueError(f"{field} must be a unique list")
        if not values and field != "instrument_refs":
            raise ValueError(f"{field} cannot be empty")
    if any(len(region) < 2 for region in payload["geography"]):
        raise ValueError("geography entries must be region codes")
    if any(use not in USES for use in payload["permitted_uses"]):
        raise ValueError("permitted_uses contains an unsupported use")
    if payload["retention_until"] is not None:
        retention = _time(payload["retention_until"], "retention_until")
        if retention <= published:
            raise ValueError("retention_until must follow publication")
    # Return a detached copy so callers cannot mutate the supplied input through this result.
    return {
        **message,
        "provenance": dict(provenance),
        "payload": {**payload, "instrument_refs": list(payload["instrument_refs"]),
                    "geography": list(payload["geography"]),
                    "permitted_uses": list(payload["permitted_uses"])},
    }
