"""Regression checks for the OQ-09 AI agent operational contract."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
CONTRACT = ROOT / "docs" / "AI_AGENT_OPERATIONAL_CONTRACT.md"
CRITERIA = ROOT / "docs" / "MODULE_ACCEPTANCE_CRITERIA.md"
REGISTER = ROOT / "docs" / "MODULE_REGISTER.md"


class AIAgentOperationalContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.contract = CONTRACT.read_text(encoding="utf-8")
        cls.criteria = CRITERIA.read_text(encoding="utf-8")
        cls.register = REGISTER.read_text(encoding="utf-8")

    def test_contract_exists_and_is_explicitly_architecture_neutral(self):
        self.assertTrue(CONTRACT.is_file())
        self.assertIn("Architecture-neutral operational contract", self.contract)
        self.assertIn("implementation, provider selection and product approval remain pending", self.contract)

    def test_request_lifecycle_has_terminal_and_approval_states(self):
        for state in ("RECEIVED", "AUTHENTICATED", "SCOPED", "CLASSIFIED",
                      "PLANNED", "POLICY_CHECKED", "AWAITING_APPROVAL",
                      "EXECUTING", "VALIDATING", "COMPLETED", "PARTIAL",
                      "FAILED", "CANCELLED", "DENIED"):
            with self.subTest(state=state):
                self.assertIn(state, self.contract)

    def test_autonomy_levels_keep_financial_execution_disabled(self):
        for level in ("A0 — Explain", "A1 — Analyse", "A2 — Reversible work",
                      "A3 — Privileged change", "A4 — Financial/external execution"):
            with self.subTest(level=level):
                self.assertIn(level, self.contract)
        self.assertIn("Disabled by default", self.contract)
        self.assertIn("model cannot raise its own autonomy level", self.contract)

    def test_tool_and_multi_agent_boundaries_are_present(self):
        for requirement in ("deny-by-default", "JSON schemas", "idempotency",
                            "re-authorize on the server", "Delegation depth",
                            "untrusted data", "circuit breakers"):
            with self.subTest(requirement=requirement):
                self.assertIn(requirement.lower(), self.contract.lower())

    def test_financial_and_control_invariants_are_explicit(self):
        for requirement in ("deterministic risk", "live order", "kill switches",
                            "simulation adapters", "ODELPay HUB", "fail closed"):
            with self.subTest(requirement=requirement):
                self.assertIn(requirement.lower(), self.contract.lower())

    def test_memory_privacy_and_audit_controls_are_present(self):
        for requirement in ("durable user-approved preferences", "retention",
                            "deletion", "redacted", "tamper-evident"):
            with self.subTest(requirement=requirement):
                self.assertIn(requirement.lower(), self.contract.lower())

    def test_oq09_acceptance_remains_blocked_until_verified_implementation(self):
        self.assertIn("| OQ-09 | AI Quant Engine |", self.criteria)
        self.assertIn("AI Agent Operational Contract", self.criteria)
        self.assertIn("| OQ-09 | AI Quant Engine |", self.register)
        self.assertIn("Blocked", self.register)
        self.assertIn("Keep OQ-09 **Blocked**", self.contract)


if __name__ == "__main__":
    unittest.main()
