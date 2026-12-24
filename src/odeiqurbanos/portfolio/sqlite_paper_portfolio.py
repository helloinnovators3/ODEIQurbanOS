"""SQLite persistence for synthetic paper portfolio fills."""
from __future__ import annotations
from contextlib import closing
import hashlib, json, math, sqlite3
from pathlib import Path
from .paper_positions import project_paper_positions

class SQLitePaperPortfolioStore:
    """Append-only scoped paper-fill persistence; never connects to live financial systems."""
    def __init__(self, database_path: str | Path, timeout_seconds: float = 10.0):
        if str(database_path) == ":memory:":
            raise ValueError("file-backed database required")
        if isinstance(timeout_seconds, bool) or not isinstance(timeout_seconds, (int, float)) or not math.isfinite(timeout_seconds) or timeout_seconds <= 0:
            raise ValueError("timeout_seconds must be finite and positive")
        self.path, self.timeout = str(database_path), float(timeout_seconds)
        with closing(self._connect()) as db:
            db.execute("PRAGMA journal_mode=WAL")
            db.executescript("""
            CREATE TABLE IF NOT EXISTS paper_portfolio_fills (
              sequence INTEGER PRIMARY KEY AUTOINCREMENT,
              tenant_ref TEXT NOT NULL, workspace_ref TEXT NOT NULL,
              account_scope_ref TEXT NOT NULL, financial_domain TEXT NOT NULL,
              fill_ref TEXT NOT NULL, source_event_ref TEXT NOT NULL,
              idempotency_key TEXT NOT NULL, digest TEXT NOT NULL, fill_json TEXT NOT NULL,
              UNIQUE(tenant_ref,workspace_ref,account_scope_ref,fill_ref),
              UNIQUE(tenant_ref,workspace_ref,account_scope_ref,source_event_ref),
              UNIQUE(tenant_ref,workspace_ref,account_scope_ref,idempotency_key));
            """)

    def _connect(self):
        db = sqlite3.connect(self.path, timeout=self.timeout, isolation_level=None)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA synchronous=FULL")
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("PRAGMA busy_timeout=" + str(int(self.timeout * 1000)))
        return db

    @staticmethod
    def _scope(tenant, workspace, account):
        if not all(isinstance(v, str) and v.strip() for v in (tenant, workspace, account)):
            raise ValueError("trusted tenant, workspace and account scope are required")
        return tenant, workspace, account

    @staticmethod
    def _payload(fill):
        raw = json.dumps(fill, sort_keys=True, separators=(",", ":"), allow_nan=False)
        return raw, hashlib.sha256(raw.encode("utf-8")).hexdigest()

    def _fills(self, db, scope):
        rows = db.execute("SELECT fill_json FROM paper_portfolio_fills WHERE tenant_ref=? AND workspace_ref=? AND account_scope_ref=? ORDER BY sequence", scope).fetchall()
        return [json.loads(row["fill_json"]) for row in rows]

    def append_fill(self, fill, *, trusted_tenant_ref, trusted_workspace_ref, trusted_account_scope_ref, idempotency_key):
        scope = self._scope(trusted_tenant_ref, trusted_workspace_ref, trusted_account_scope_ref)
        if not isinstance(fill, dict):
            raise ValueError("fill must be an object")
        if (fill.get("tenant_ref"), fill.get("workspace_ref"), fill.get("account_scope_ref")) != scope:
            raise PermissionError("trusted paper account scope mismatch")
        if fill.get("environment") != "paper-simulation" or fill.get("financial_domain") != "paper-simulation":
            raise ValueError("paper-simulation fill required")
        if not isinstance(idempotency_key, str) or not idempotency_key.strip():
            raise ValueError("idempotency_key is required")
        for key in ("fill_ref", "source_event_ref"):
            if not isinstance(fill.get(key), str) or not fill[key].strip():
                raise ValueError(key + " is required")
        raw, digest = self._payload(fill)
        with closing(self._connect()) as db:
            db.execute("BEGIN IMMEDIATE")
            try:
                old = db.execute("SELECT digest,fill_json FROM paper_portfolio_fills WHERE tenant_ref=? AND workspace_ref=? AND account_scope_ref=? AND idempotency_key=?", (*scope, idempotency_key)).fetchone()
                if old:
                    if old["digest"] != digest:
                        raise ValueError("idempotency key reused with changed fill")
                    db.execute("COMMIT")
                    return json.loads(old["fill_json"])
                fills = self._fills(db, scope)
                project_paper_positions(fills + [fill], tenant_ref=scope[0], workspace_ref=scope[1], account_scope_ref=scope[2])
                db.execute("INSERT INTO paper_portfolio_fills(tenant_ref,workspace_ref,account_scope_ref,financial_domain,fill_ref,source_event_ref,idempotency_key,digest,fill_json) VALUES(?,?,?,?,?,?,?,?,?)", (*scope, "paper-simulation", fill["fill_ref"], fill["source_event_ref"], idempotency_key, digest, raw))
                db.execute("COMMIT")
                return json.loads(raw)
            except Exception:
                if db.in_transaction:
                    db.execute("ROLLBACK")
                raise

    def list_fills(self, *, trusted_tenant_ref, trusted_workspace_ref, trusted_account_scope_ref, limit=1000):
        scope = self._scope(trusted_tenant_ref, trusted_workspace_ref, trusted_account_scope_ref)
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 1000:
            raise ValueError("limit must be between 1 and 1000")
        with closing(self._connect()) as db:
            rows = db.execute("SELECT fill_json FROM paper_portfolio_fills WHERE tenant_ref=? AND workspace_ref=? AND account_scope_ref=? ORDER BY sequence LIMIT ?", (*scope, limit)).fetchall()
        return [json.loads(row["fill_json"]) for row in rows]

    def project(self, *, trusted_tenant_ref, trusted_workspace_ref, trusted_account_scope_ref):
        scope = self._scope(trusted_tenant_ref, trusted_workspace_ref, trusted_account_scope_ref)
        fills = self.list_fills(trusted_tenant_ref=scope[0], trusted_workspace_ref=scope[1], trusted_account_scope_ref=scope[2])
        return project_paper_positions(fills, tenant_ref=scope[0], workspace_ref=scope[1], account_scope_ref=scope[2])
