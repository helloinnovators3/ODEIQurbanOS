"""Tests for deterministic OQ-08 experiment manifest validation."""
from copy import deepcopy
import unittest
from src.odeiqurbanos.research.experiment_manifest import canonical_parameters_digest, validate_experiment_manifest

class ExperimentManifestTests(unittest.TestCase):
    def setUp(self):
        params = {"lookback":20,"threshold":"1.25","enabled":True}
        self.manifest = {"experiment_ref":"experiment-001","run_ref":"run-001","tenant_ref":"tenant-001","workspace_ref":"workspace-001","dataset_ref":"dataset-001","dataset_version":"v3","dataset_digest":"sha256:"+"a"*64,"dataset_rights_ref":"rights-decision-001","strategy_ref":"strategy-001","strategy_version":"v2","strategy_digest":"sha256:"+"b"*64,"engine_version":"backtest-engine/1.0.0","code_commit":"c"*40,"parameters":params,"parameters_digest":canonical_parameters_digest(params),"random_seed":42,"environment":"paper-simulation","started_at":"2026-12-24T10:00:00Z","completed_at":"2026-12-24T10:01:00Z","execution_mode":"research_only","execution_authority":False}
    def validate(self, manifest=None, **scope):
        return validate_experiment_manifest(self.manifest if manifest is None else manifest,trusted_tenant_ref=scope.get("trusted_tenant_ref","tenant-001"),trusted_workspace_ref=scope.get("trusted_workspace_ref","workspace-001"))
    def test_stable_reproducibility_key(self):
        self.assertEqual(self.validate(),self.validate(deepcopy(self.manifest)))
    def test_parameter_order_is_canonical(self):
        self.assertEqual(canonical_parameters_digest({"a":1,"b":2}),canonical_parameters_digest({"b":2,"a":1}))
    def test_changed_parameters_rejected(self):
        changed=deepcopy(self.manifest); changed["parameters"]["lookback"]=21
        with self.assertRaisesRegex(ValueError,"does not match"): self.validate(changed)
    def test_scope_mismatch_rejected(self):
        for field in ("tenant_ref","workspace_ref"):
            changed=deepcopy(self.manifest); changed[field]="other"
            with self.subTest(field=field),self.assertRaises(PermissionError): self.validate(changed)
    def test_bad_digests_rejected(self):
        for field in ("dataset_digest","strategy_digest","parameters_digest"):
            changed=deepcopy(self.manifest); changed[field]="bad"
            with self.subTest(field=field),self.assertRaisesRegex(ValueError,"sha256"): self.validate(changed)
    def test_seed_validation(self):
        for seed in (True,-1,1.5,"42"):
            changed=deepcopy(self.manifest); changed["random_seed"]=seed
            with self.subTest(seed=seed),self.assertRaisesRegex(ValueError,"random_seed"): self.validate(changed)
    def test_execution_authority_forbidden(self):
        changed=deepcopy(self.manifest); changed["execution_authority"]=True
        with self.assertRaises(PermissionError): self.validate(changed)
    def test_invalid_time_window_rejected(self):
        changed=deepcopy(self.manifest); changed["completed_at"]="2026-12-24T09:59:00Z"
        with self.assertRaisesRegex(ValueError,"must not precede"): self.validate(changed)
    def test_unknown_field_rejected(self):
        changed=deepcopy(self.manifest); changed["unknown"]="x"
        with self.assertRaisesRegex(ValueError,"fields"): self.validate(changed)
    def test_nonfinite_parameter_rejected(self):
        with self.assertRaisesRegex(ValueError,"finite JSON"): canonical_parameters_digest({"x":float("nan")})

if __name__ == "__main__": unittest.main()
