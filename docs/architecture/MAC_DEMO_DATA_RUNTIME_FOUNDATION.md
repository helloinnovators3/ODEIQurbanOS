# MAC Demo-Data Runtime Foundation

**Status:** Deterministic in-memory development/test state machine; not a production MAC service.

## Implemented behavior

- Accepts only development/test commands and synthetic-only/no-external-side-effect declarations.
- Compares command tenant/workspace against trusted server context.
- Supports TURN_ON, TURN_OFF, HIDE, SHOW, SEED, RESET and REMOVE.
- Requires a named known synthetic dataset for SEED.
- Requires an independent approval callback for RESET and REMOVE.
- Rechecks a policy authorization callback before processing.
- Uses expected state versions to reject stale updates.
- Uses scoped idempotency keys bound to a canonical SHA-256 digest of the complete command; exact replays return prior outcomes, while changed commands under a reused key are rejected. Enum inputs, callback contracts and non-negative expected state versions are validated before state mutation. Authorization, destructive approval and synthetic-dataset callbacks must return literal boolean `true`; truthy strings or other values fail closed.
- Treats REMOVE as terminal for the namespace; HIDE changes presentation visibility only.

## Explicit limitations

The store is in-memory and not transactional, durable, concurrent-safe, tamper-evident or suitable for multi-process deployments. Idempotency digest binding prevents accidental changed-payload replay within this store, but is not a substitute for a durable transactional uniqueness constraint. Authorization and approval are injected callbacks, not identity or approval implementations. There is no actual fixture loader, database deletion worker, retention/legal-hold engine, scheduler, MAC UI, MAD projection, cleanup proof or production monitoring. The state machine records metadata transitions only; it does not seed or delete records.

Before production use, replace the store with transactional tenant-isolated persistence, integrate verified identity and independent approval, enforce retention/legal holds, implement a synthetic fixture loader and verified cleanup worker, append durable audit evidence, and complete security/privacy/operations acceptance.
