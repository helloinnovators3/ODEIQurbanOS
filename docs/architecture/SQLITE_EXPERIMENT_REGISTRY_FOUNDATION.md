# OQ-08 SQLite Experiment Registry Foundation

## Purpose

The OQ-08 research manifest validator now has an optional file-backed persistence
adapter. The adapter validates the manifest against caller-supplied trusted
tenant/workspace scope before writing, stores the canonical manifest, and returns
an existing result only for an exact replay.

## Guarantees in this foundation

- File-backed SQLite storage; in-memory databases are rejected.
- Atomic writes use `BEGIN IMMEDIATE`, with SQLite writer serialization and a
  configurable busy timeout.
- Unique experiment and run references within a tenant/workspace.
- Exact manifest replay is idempotent.
- Reusing either reference with different provenance raises a conflict.
- Reads require explicit tenant/workspace scope and do not disclose records across
  those scopes.
- Existing research-only manifest validation remains mandatory; execution
  authority is still forbidden.

## Deliberate limitations

This is not a production experiment service. The trusted scope arguments must
come from an authenticated upstream boundary; this adapter does not authenticate
callers or make policy decisions. SQLite durability depends on a suitable
persistent local filesystem and deployment backup/recovery. Network filesystem
semantics, high availability, encryption/key management, retention, access audit,
schema migration operations, query pagination, experiment execution, licensed
data verification and cross-platform numerical reproducibility are not provided.
The adapter must not be used as an authorization to submit orders.

## Verification

Run:

```sh
python -m unittest tests.test_reproducible_experiment_manifest tests.test_experiment_registry
```

The OQ-08 formal module remains blocked until all module acceptance criteria,
production architecture, operational controls, owner approvals and integrated
end-to-end evidence are satisfied.
