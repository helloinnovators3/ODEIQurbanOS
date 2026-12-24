# MAC SQLite Demo-Data Metadata Persistence Foundation

**Status:** Durable local metadata adapter for synthetic development/test demo-data lifecycle commands; not a production MAC service.

## Implemented

- Persists namespace metadata and command idempotency results in a file-backed SQLite database.
- Uses WAL, synchronous FULL, a busy timeout and `BEGIN IMMEDIATE` so separate store instances serialize namespace version changes.
- Commits namespace state and the corresponding idempotency result in the same transaction.
- Restores exact replay results after process/store restart and rejects changed payloads under reused scoped idempotency keys.
- Keeps tenant-wide (`workspace_ref='*'`) and workspace-specific namespaces distinct.
- Preserves the existing state machine checks for trusted tenant/workspace, development/test environment, synthetic-only declarations, policy authorization, independent RESET/REMOVE approval and known synthetic SEED datasets.
- Reads one namespace by exact tenant/workspace/namespace scope and closes SQLite connections deterministically.

## Explicit limitations

This stores **metadata only**. It does not seed application records, remove real rows, verify the truth of caller-supplied synthetic provenance, authenticate the policy/approval callbacks, provide immutable audit retention, or expose a MAC/MAD UI. Callback implementations should be bounded local verifiers; network calls while a SQLite write transaction is held are not supported. SQLite is a single-host persistence foundation, not distributed consensus or a multi-region service.

Production completion still requires trusted identity/policy/approval integrations, durable audit evidence, fixture loading and verified cleanup workers, retention/legal-hold controls, access control, backup/restore, monitoring, operational runbooks and security acceptance.


## SQLite busy-timeout validation

The SQLite adapter requires a numeric, non-boolean, finite, positive
busy-timeout value. Boolean, zero, negative, NaN and positive/negative
infinity values are rejected during construction, before SQLite connection
configuration. Automated regression tests cover these invalid boundaries.

