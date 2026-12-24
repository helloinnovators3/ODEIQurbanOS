"""Conformance tests for portfolio, paper-ledger and settlement boundaries.

The test harness is a contract reference, not a production accounting engine or
payment/custody/settlement integration.
"""
from copy import deepcopy
from decimal import Decimal
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "contracts" / "schemas" / "financial-control-v1.message.schema.json"
FIXTURE_PATH = ROOT / "contracts" / "fixtures" / "financial-control-v1.valid-messages.json"
SCHEMA = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
FIXTURES = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
CONTEXT = FIXTURES["authenticated_context"]
MESSAGES = {item["message_type"]: item for item in FIXTURES["messages"]}
DECIMAL = re.compile(r"(0|[1-9][0-9]*)(\.[0-9]+)?")


def amount(value):
    if not isinstance(value, str) or not DECIMAL.fullmatch(value):
        raise ValueError("amount must be a plain decimal string")
    result = Decimal(value)
    if not result.is_finite() or result < 0:
        raise ValueError("amount must be finite and non-negative")
    return result


def validate_message(message, context):
    if message["tenant_ref"] != context["tenant_ref"] or message["workspace_ref"] != context["workspace_ref"]:
        raise ValueError("financial scope mismatch")
    if message["environment"] != "paper-simulation" or message["financial_domain"] != "paper-simulation":
        raise ValueError("financial domain is restricted to paper simulation")
    payload = message["payload"]
    kind = message["message_type"]
    if kind == "PortfolioProjection":
        for currency, balance in payload["cash_by_currency"].items():
            amount(balance)
            if not re.fullmatch(r"[A-Z]{3}", currency):
                raise ValueError("cash currency is invalid")
        for position in payload["positions"]:
            amount(position["quantity"])
            amount(position["price"])
            if position["quality"] == "stale" and payload["reconciliation_status"] == "matched":
                raise ValueError("stale valuation cannot be reported as matched")
    elif kind == "LedgerJournal":
        if not message.get("idempotency_key"):
            raise ValueError("ledger journal requires idempotency")
        if len(payload["entries"]) < 2:
            raise ValueError("journal requires at least two entries")
        if any(amount(entry["amount"]) <= 0 for entry in payload["entries"]):
            raise ValueError("journal entries must be positive")
        debits = sum((amount(entry["amount"]) for entry in payload["entries"] if entry["side"] == "debit"), Decimal("0"))
        credits = sum((amount(entry["amount"]) for entry in payload["entries"] if entry["side"] == "credit"), Decimal("0"))
        if debits != credits or debits == 0:
            raise ValueError("journal must balance per currency")
    elif kind == "ReconciliationBreak":
        amount(payload["expected_amount"])
        amount(payload["observed_amount"])
        if payload["severity"] in {"high", "critical"} and payload["status"] in {"resolved", "waived_with_approval"} and not payload.get("resolution_evidence_ref"):
            raise ValueError("material break closure requires evidence")
    elif kind == "SettlementReference":
        gross = amount(payload["gross_amount"])
        fees = amount(payload["fees"])
        net = amount(payload["net_amount"])
        if net <= 0 or gross <= 0:
            raise ValueError("settlement amounts must be positive")
        if payload["status"] == "settled" and not payload.get("confirmation_ref"):
            raise ValueError("settled state requires independent confirmation")
        if payload["simulated"] is not True:
            raise ValueError("settlement reference must remain simulated")
    else:
        raise ValueError("unknown financial message type")


class FinancialControlContractTests(unittest.TestCase):
    def test_schema_has_four_financial_message_families(self):
        expected = {"portfolio_projection", "ledger_journal", "reconciliation_break", "settlement_reference"}
        self.assertTrue(expected.issubset(SCHEMA["$defs"]))

    def test_all_internal_schema_references_resolve(self):
        def walk(value):
            if isinstance(value, dict):
                if "$ref" in value and value["$ref"].startswith("#/$defs/"):
                    definition = value["$ref"].split("/", 2)[2]
                    self.assertIn(definition, SCHEMA["$defs"])
                for child in value.values():
                    walk(child)
            elif isinstance(value, list):
                for child in value:
                    walk(child)
        walk(SCHEMA)

    def test_all_four_synthetic_financial_fixtures_pass(self):
        self.assertEqual(len(MESSAGES), 4)
        for message in MESSAGES.values():
            with self.subTest(message=message["message_type"]):
                validate_message(message, CONTEXT)

    def test_cross_tenant_workspace_or_domain_is_rejected(self):
        for field, value in (("tenant_ref", "other-tenant"), ("workspace_ref", "other-workspace"), ("financial_domain", "customer-payment")):
            message = deepcopy(MESSAGES["LedgerJournal"])
            message[field] = value
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "scope mismatch|paper simulation"):
                validate_message(message, CONTEXT)

    def test_paper_ledger_requires_idempotency_and_balanced_entries(self):
        journal = deepcopy(MESSAGES["LedgerJournal"])
        journal.pop("idempotency_key", None)
        with self.assertRaisesRegex(ValueError, "idempotency"):
            validate_message(journal, CONTEXT)
        journal = deepcopy(MESSAGES["LedgerJournal"])
        journal["payload"]["entries"][0]["amount"] = "501.00"
        with self.assertRaisesRegex(ValueError, "balance"):
            validate_message(journal, CONTEXT)

    def test_ledger_rejects_non_decimal_and_non_positive_entries(self):
        for value in ("NaN", "1e9", -1, 0, "0"):
            journal = deepcopy(MESSAGES["LedgerJournal"])
            journal["payload"]["entries"][0]["amount"] = value
            with self.subTest(value=value), self.assertRaises(ValueError):
                validate_message(journal, CONTEXT)

    def test_stale_valuation_cannot_be_reported_as_matched(self):
        portfolio = deepcopy(MESSAGES["PortfolioProjection"])
        portfolio["payload"]["positions"][0]["quality"] = "stale"
        with self.assertRaisesRegex(ValueError, "stale valuation"):
            validate_message(portfolio, CONTEXT)

    def test_material_reconciliation_break_requires_resolution_evidence(self):
        item = deepcopy(MESSAGES["ReconciliationBreak"])
        item["payload"]["severity"] = "critical"
        item["payload"]["status"] = "resolved"
        with self.assertRaisesRegex(ValueError, "requires evidence"):
            validate_message(item, CONTEXT)

    def test_settled_state_requires_independent_confirmation(self):
        item = deepcopy(MESSAGES["SettlementReference"])
        item["payload"]["status"] = "settled"
        with self.assertRaisesRegex(ValueError, "confirmation"):
            validate_message(item, CONTEXT)
        item["payload"]["confirmation_ref"] = "counterparty-confirmation-001"
        validate_message(item, CONTEXT)

    def test_settlement_reference_cannot_become_real_money_instruction(self):
        item = deepcopy(MESSAGES["SettlementReference"])
        item["payload"]["simulated"] = False
        with self.assertRaisesRegex(ValueError, "simulated"):
            validate_message(item, CONTEXT)
        item = deepcopy(MESSAGES["SettlementReference"])
        item["environment"] = "production"
        with self.assertRaisesRegex(ValueError, "paper simulation"):
            validate_message(item, CONTEXT)


if __name__ == "__main__":
    unittest.main()
