# OQ-22 Developer Platform — webhook security contract and runtime foundation

**Status:** Non-production technical foundation. This does not make OQ-22 a completed or in-progress production module.

## Scope

This increment establishes a versioned webhook delivery envelope and a deterministic HMAC-SHA256 verifier. It provides a shared, testable security boundary before endpoint registration, queueing and delivery infrastructure are selected.

## Contract artifacts

- Schema: [developer-webhook-v1.message.schema.json](../../contracts/schemas/developer-webhook-v1.message.schema.json)
- Synthetic fixture: [developer-webhook-v1.valid-messages.json](../../contracts/fixtures/developer-webhook-v1.valid-messages.json)
- Conformance tests: [test_developer_webhook_contract.py](../../tests/test_developer_webhook_contract.py)

The envelope separates immutable event identity from per-attempt delivery identity, carries an explicit API major version and event type, binds tenant/workspace scope, and includes signature algorithm, key identifier, timestamp and digest metadata. Unknown envelope and signature fields are rejected by the published JSON Schema.

## Signature construction and verification

The verifier authenticates the exact raw HTTP request bytes. The signed message is timestamp + a dot byte + raw_body. The digest is HMAC-SHA256, represented as 64 hexadecimal characters. The verifier requires byte-exact body input, a non-empty secret, a timezone-aware ISO-8601 timestamp, a configurable non-negative timestamp tolerance (default five minutes), valid digest encoding and constant-time digest comparison. It rejects malformed, stale, future-dated and mismatched signatures.

The timestamp string must be identical to the value used by the sender when calculating the digest. The receiver must verify the raw body before parsing or re-serializing JSON.

## Mandatory receiver responsibilities not implemented here

- Resolve the signing key by endpoint/key ID from an approved secret manager; never accept a secret from the request.
- Authenticate endpoint ownership and independently bind tenant/workspace to server-side endpoint configuration. Payload scope is not authorization.
- Persist delivery IDs atomically with processing or inbox insertion to prevent replay and duplicate side effects.
- Enforce event ordering/version policy where required; delivery order is not guaranteed.
- Apply bounded retries with exponential backoff and jitter, delivery timeouts, dead-letter handling and operator replay controls.
- Rotate keys with overlapping validity, revoke compromised keys and audit key lifecycle.
- Redact secrets and signatures from logs; retain only safe evidence and correlation identifiers.
- Rate-limit per endpoint/tenant and protect against payload-size exhaustion.
- Require TLS and validate destination URLs to prevent SSRF, private-network access and redirect abuse.
- Provide endpoint verification, subscription scopes, event catalogue, delivery observability and tenant-isolated administration.
- Test failure modes, concurrency, queue durability, disaster recovery and incident response.

## Security invariants

- A valid HMAC proves possession of a shared secret; it does not prove that the event is authorized for the tenant, current, unique or safe to process.
- Timestamp tolerance limits replay duration but does not replace durable delivery-ID deduplication.
- A webhook must never grant trading, risk-override, custody, payment or administrative authority.
- API credentials and webhook secrets are never returned in plaintext after creation.
- Live broker connectivity and financial execution remain outside this contract.

## OQ-22 production acceptance gates

OQ-22 still requires approved requirements, API inventory, identity integration, OAuth/client credential lifecycle, scopes, tenant authorization, rate limiting, idempotency semantics, API version/deprecation policy, durable webhook subscriptions and delivery queues, key rotation, SDKs, OpenAPI documentation, sandbox, security testing, operational SLOs and acceptance evidence.

This foundation intentionally implements none of the external network, queue, key-storage or live integration functions.
