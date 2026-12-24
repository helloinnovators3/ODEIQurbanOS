"""Deterministic, research-only experiment provenance validation."""
from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime
import hashlib
import json
import re
from typing import Any

_DIGEST = re.compile(r"^sha256:[a-f0-9]{64}$")
_COMMIT = re.compile(r"^[a-f0-9]{40}(?:[a-f0-9]{24})?$")
_ENVIRONMENTS = {"development", "test", "paper-simulation"}
_FIELDS = {"experiment_ref","run_ref","tenant_ref","workspace_ref","dataset_ref","dataset_version","dataset_digest","dataset_rights_ref","strategy_ref","strategy_version","strategy_digest","engine_version","code_commit","parameters","parameters_digest","random_seed","environment","started_at","completed_at","execution_mode","execution_authority"}

@dataclass(frozen=True)
class ExperimentManifestResult:
    experiment_ref: str
    run_ref: str
    parameters_digest: str
    reproducibility_key: str

def _required_text(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty string")
    return value

def _timestamp(value: Any, field: str) -> datetime:
    if not isinstance(value, str):
        raise ValueError(f"{field} must be a timezone-aware ISO-8601 timestamp")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field} must be a valid ISO-8601 timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field} must include a timezone")
    return parsed

def canonical_parameters_digest(parameters: dict[str, Any]) -> str:
    if not isinstance(parameters, dict):
        raise ValueError("parameters must be an object")
    try:
        encoded = json.dumps(parameters, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise ValueError("parameters must contain finite JSON values only") from exc
    return "sha256:" + hashlib.sha256(encoded).hexdigest()

def validate_experiment_manifest(manifest: dict[str, Any], *, trusted_tenant_ref: str, trusted_workspace_ref: str) -> ExperimentManifestResult:
    if not isinstance(manifest, dict) or set(manifest) != _FIELDS:
        raise ValueError("experiment manifest fields are invalid")
    for field in ("experiment_ref","run_ref","tenant_ref","workspace_ref","dataset_ref","dataset_version","dataset_rights_ref","strategy_ref","strategy_version","engine_version"):
        _required_text(manifest[field], field)
    if manifest["tenant_ref"] != _required_text(trusted_tenant_ref, "trusted_tenant_ref"):
        raise PermissionError("experiment tenant scope mismatch")
    if manifest["workspace_ref"] != _required_text(trusted_workspace_ref, "trusted_workspace_ref"):
        raise PermissionError("experiment workspace scope mismatch")
    for field in ("dataset_digest","strategy_digest","parameters_digest"):
        if not isinstance(manifest[field], str) or not _DIGEST.fullmatch(manifest[field]):
            raise ValueError(f"{field} must be a sha256 digest")
    if not isinstance(manifest["code_commit"], str) or not _COMMIT.fullmatch(manifest["code_commit"]):
        raise ValueError("code_commit must be a full hexadecimal Git commit SHA")
    actual = canonical_parameters_digest(manifest["parameters"])
    if actual != manifest["parameters_digest"]:
        raise ValueError("parameters_digest does not match canonical parameters")
    seed = manifest["random_seed"]
    if isinstance(seed, bool) or not isinstance(seed, int) or seed < 0:
        raise ValueError("random_seed must be a non-negative integer")
    if not isinstance(manifest["environment"], str) or manifest["environment"] not in _ENVIRONMENTS:
        raise ValueError("unsupported experiment environment")
    if manifest["execution_mode"] != "research_only":
        raise PermissionError("only research_only experiment manifests are accepted")
    if manifest["execution_authority"] is not False:
        raise PermissionError("research experiment manifests cannot carry execution authority")
    started, completed = _timestamp(manifest["started_at"], "started_at"), _timestamp(manifest["completed_at"], "completed_at")
    if completed < started:
        raise ValueError("completed_at must not precede started_at")
    material = {"dataset_digest":manifest["dataset_digest"],"strategy_digest":manifest["strategy_digest"],"engine_version":manifest["engine_version"],"code_commit":manifest["code_commit"],"parameters_digest":actual,"random_seed":seed,"environment":manifest["environment"]}
    key = "sha256:" + hashlib.sha256(json.dumps(material, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()
    return ExperimentManifestResult(manifest["experiment_ref"], manifest["run_ref"], actual, key)
