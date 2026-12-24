"""Executable conformance checks for the language-neutral paper-trading contract.

These tests exercise critical cross-message safety invariants using only Python's
standard library. They are not a production OMS, risk service, or full JSON Schema
validator; production adapters must enforce the same checks server-side.
"""
from copy import deepcopy
from datetime import datetime
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "contracts" / "schemas" / "research-paper-v1.message.schema.json"
FIXTURE_PATH = ROOT / "contracts" / "fixtures" / "research-paper-v1.valid-messages.json"
SCHEMA = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
FIXTURES = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
CONTEXT = FIXTURES["authenticated_context"]
MESSAGES = FIXTURES["messages"]
BY_TYPE = {message["message_type"]: message for message in MESSAGES}
DIGEST = re.compile(r"^sha256:[a-f0-9]{64}$")
ALLOWED_ENVIRONMENTS = {"development", "test", "paper-simulation"}
STATE_CHANGING = {"PaperOrderIntent", "PaperOrderLifecycle", "PaperLedgerPosting"}


def as_decimal(value):
    if not isinstance(value, str) or not re.fullmatch(r"(0|[1-9][0-9]*)(\.[0-9]+)?", value):
        raise ValueError("financial quantities must be plain decimal strings")
    try:
        number = Decimal(value)
    except InvalidOperation as exc:
        raise ValueError("invalid decimal value") from exc
    if not number.is_finite() or number < 0:
        raise ValueError("decimal value must be finite and non-negative")
    return number


def as_datetime(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def validate_message(message, authenticated_context):
    required = {
        "schema_version", "message_id", "message_type", "occurred_at",
        "recorded_at", "correlation_id", "causation_id", "tenant_ref",
        "workspace_ref", "environment", "actor_ref", "data_classification",
        "provenance", "payload",
    }
    if not required.issubset(message):
        raise ValueError("message envelope is incomplete")
    if message["schema_version"] != "1.0.0":
        raise ValueError("unsupported schema version")
    if message["tenant_ref"] != authenticated_context["tenant_ref"]:
        raise ValueError("tenant scope mismatch")
    if message["workspace_ref"] != authenticated_context["workspace_ref"]:
        raise ValueError("workspace scope mismatch")
    if message["environment"] not in ALLOWED_ENVIRONMENTS:
        raise ValueError("environment is not permitted")
    if message["message_type"] in STATE_CHANGING and not message.get("idempotency_key"):
        raise ValueError("state-changing command requires idempotency")
    payload = message["payload"]
    kind = message["message_type"]

    if kind == "MarketDataObservation":
        if message["environment"] == "paper-simulation" and not (
            message["provenance"].get("synthetic") is True
            and payload.get("synthetic") is True
        ):
            raise ValueError("paper market data must be explicitly synthetic")
        if payload.get("quality_flags") is None:
            raise ValueError("market-data quality flags are required")
    elif kind == "ResearchDatasetSnapshot":
        if payload.get("source_classification") == "synthetic":
            if not payload.get("generator_version") or not payload.get("seed"):
                raise ValueError("synthetic datasets require generator and seed")
        if not DIGEST.fullmatch(payload.get("content_digest", "")):
            raise ValueError("dataset content digest is invalid")
    elif kind == "PaperOrderIntent":
        if message["environment"] != "paper-simulation" or payload.get("environment") != "paper-simulation":
            raise ValueError("order intents are paper-simulation only")
        if not DIGEST.fullmatch(payload.get("intent_digest", "")):
            raise ValueError("order intent digest is invalid")
        if as_decimal(payload.get("quantity", "0")) <= 0:
            raise ValueError("order quantity must be positive")
    elif kind == "IndependentRiskDecision":
        if payload.get("outcome") not in {"APPROVE_PAPER", "REJECT", "REVIEW_REQUIRED"}:
            raise ValueError("invalid risk outcome")
        if as_datetime(payload["expires_at"]) <= as_datetime(payload["issued_at"]):
            raise ValueError("risk decision expiry must follow issuance")
        if not DIGEST.fullmatch(payload.get("intent_digest", "")):
            raise ValueError("risk decision must bind an intent digest")
    elif kind == "PaperOrderLifecycle":
        if message["environment"] != "paper-simulation" or payload.get("environment") != "paper-simulation":
            raise ValueError("paper orders cannot leave paper simulation")
        if payload.get("idempotency_key") != message.get("idempotency_key"):
            raise ValueError("order idempotency keys must match the envelope")
        if as_decimal(payload["filled_quantity"]) > as_decimal(payload["quantity"]):
            raise ValueError("cumulative fills cannot exceed order quantity")
    elif kind == "PaperFill":
        if message["environment"] != "paper-simulation" or message["provenance"].get("synthetic") is not True:
            raise ValueError("fills must be synthetic paper-simulation events")
        if as_decimal(payload["quantity"]) <= 0 or as_decimal(payload["execution_price"]) <= 0:
            raise ValueError("fill quantity and execution price must be positive")
    elif kind == "PaperLedgerPosting":
        if message["environment"] != "paper-simulation" or message["provenance"].get("synthetic") is not True:
            raise ValueError("ledger postings must be synthetic paper-simulation events")
        if not re.fullmatch(r"[A-Z]{3}", payload.get("currency", "")):
            raise ValueError("ledger currency is required")
        if any(as_decimal(entry["amount"]) <= 0 for entry in payload["entries"]):
            raise ValueError("ledger entries must have positive amounts")
        debits = sum((as_decimal(entry["amount"]) for entry in payload["entries"] if entry["side"] == "debit"), Decimal("0"))
        credits = sum((as_decimal(entry["amount"]) for entry in payload["entries"] if entry["side"] == "credit"), Decimal("0"))
        if debits <= 0 or debits != credits:
            raise ValueError("paper ledger posting must balance to a positive amount")
    else:
        raise ValueError("unknown message type")


def authorize_paper_order(intent, decision, authenticated_context, now, consumed_nonces=()):
    validate_message(intent, authenticated_context)
    validate_message(decision, authenticated_context)
    order = intent["payload"]
    risk = decision["payload"]
    if intent["message_type"] != "PaperOrderIntent" or decision["message_type"] != "IndependentRiskDecision":
        raise ValueError("submission requires an order intent and independent risk decision")
    if risk["outcome"] != "APPROVE_PAPER":
        raise ValueError("risk did not approve paper execution")
    if risk["intent_digest"] != order["intent_digest"]:
        raise ValueError("risk decision does not bind this exact order intent")
    if risk["account_scope_ref"] != order["account_scope_ref"]:
        raise ValueError("risk decision account scope mismatch")
    if as_datetime(risk["issued_at"]) > now or as_datetime(risk["expires_at"]) <= now:
        raise ValueError("risk decision is not currently valid")
    if risk["nonce"] in consumed_nonces:
        raise ValueError("risk decision nonce has already been consumed")
    return True


class ResearchPaperContractTests(unittest.TestCase):
    def test_schema_has_all_seven_domain_contracts(self):
        expected = {
            "market_data_observation", "research_dataset", "order_intent",
            "risk_decision", "paper_order", "paper_fill", "ledger_posting",
        }
        self.assertTrue(expected.issubset(SCHEMA["$defs"]))
        self.assertEqual(SCHEMA["$schema"], "https://json-schema.org/draft/2020-12/schema")
        self.assertIn("allOf", SCHEMA)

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

    def test_all_synthetic_fixture_messages_pass_contract_checks(self):
        self.assertEqual(len(MESSAGES), 7)
        for message in MESSAGES:
            with self.subTest(message=message["message_type"]):
                validate_message(message, CONTEXT)

    def test_authenticated_context_overrides_caller_tenant_and_workspace(self):
        for field in ("tenant_ref", "workspace_ref"):
            message = deepcopy(BY_TYPE["PaperOrderIntent"])
            message[field] = "attacker-controlled-scope"
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "scope mismatch"):
                validate_message(message, CONTEXT)

    def test_production_environment_is_rejected_for_paper_order(self):
        message = deepcopy(BY_TYPE["PaperOrderIntent"])
        message["environment"] = "production"
        with self.assertRaisesRegex(ValueError, "environment"):
            validate_message(message, CONTEXT)

    def test_state_changing_commands_require_idempotency(self):
        for kind in STATE_CHANGING:
            message = deepcopy(BY_TYPE[kind])
            message.pop("idempotency_key", None)
            with self.subTest(kind=kind), self.assertRaisesRegex(ValueError, "idempotency"):
                validate_message(message, CONTEXT)

    def test_paper_market_data_cannot_be_mislabeled_as_real(self):
        message = deepcopy(BY_TYPE["MarketDataObservation"])
        message["provenance"]["synthetic"] = False
        with self.assertRaisesRegex(ValueError, "synthetic"):
            validate_message(message, CONTEXT)

    def test_synthetic_dataset_requires_generator_and_seed(self):
        message = deepcopy(BY_TYPE["ResearchDatasetSnapshot"])
        message["payload"]["seed"] = None
        with self.assertRaisesRegex(ValueError, "generator and seed"):
            validate_message(message, CONTEXT)

    def test_risk_decision_must_match_exact_intent_digest_and_scope(self):
        intent = deepcopy(BY_TYPE["PaperOrderIntent"])
        risk = deepcopy(BY_TYPE["IndependentRiskDecision"])
        risk["payload"]["intent_digest"] = "sha256:" + "1" * 64
        with self.assertRaisesRegex(ValueError, "exact order intent"):
            authorize_paper_order(intent, risk, CONTEXT, as_datetime("2026-12-24T08:01:00Z"))
        risk["payload"]["intent_digest"] = intent["payload"]["intent_digest"]
        risk["payload"]["account_scope_ref"] = "different-account"
        with self.assertRaisesRegex(ValueError, "scope mismatch"):
            authorize_paper_order(intent, risk, CONTEXT, as_datetime("2026-12-24T08:01:00Z"))

    def test_expired_rejected_or_replayed_risk_decisions_cannot_authorize(self):
        intent = deepcopy(BY_TYPE["PaperOrderIntent"])
        risk = deepcopy(BY_TYPE["IndependentRiskDecision"])
        now = as_datetime("2026-12-24T08:06:00Z")
        with self.assertRaisesRegex(ValueError, "not currently valid"):
            authorize_paper_order(intent, risk, CONTEXT, now)
        with self.assertRaisesRegex(ValueError, "nonce has already"):
            authorize_paper_order(
                intent, risk, CONTEXT, as_datetime("2026-12-24T08:01:00Z"),
                consumed_nonces={"risk-once-001"},
            )
        risk["payload"]["outcome"] = "REJECT"
        with self.assertRaisesRegex(ValueError, "did not approve"):
            authorize_paper_order(intent, risk, CONTEXT, as_datetime("2026-12-24T08:01:00Z"))

    def test_overfills_and_live_environment_are_rejected(self):
        order = deepcopy(BY_TYPE["PaperOrderLifecycle"])
        order["payload"]["filled_quantity"] = "10.01"
        with self.assertRaisesRegex(ValueError, "exceed"):
            validate_message(order, CONTEXT)
        order = deepcopy(BY_TYPE["PaperOrderLifecycle"])
        order["payload"]["environment"] = "production"
        with self.assertRaisesRegex(ValueError, "paper-simulation only"):
            validate_message(order, CONTEXT)

    def test_paper_ledger_requires_balanced_debit_and_credit(self):
        posting = deepcopy(BY_TYPE["PaperLedgerPosting"])
        posting["payload"]["entries"][0]["amount"] = "498.00"
        with self.assertRaisesRegex(ValueError, "must balance"):
            validate_message(posting, CONTEXT)

    def test_non_decimal_and_non_finite_financial_values_are_rejected(self):
        for value in ("NaN", "Infinity", "-1", "1e9", 1.25):
            with self.subTest(value=value), self.assertRaises(ValueError):
                as_decimal(value)


if __name__ == "__main__":
    unittest.main()
