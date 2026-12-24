"""Conformance tests for reproducible research and bounded strategy contracts.

These tests do not implement a strategy runtime or backtesting engine. They
validate the versioned message contract and key no-lookahead/sandbox invariants.
"""
from copy import deepcopy
from datetime import datetime
from decimal import Decimal
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "contracts" / "schemas" / "research-strategy-v1.message.schema.json"
FIXTURE_PATH = ROOT / "contracts" / "fixtures" / "research-strategy-v1.valid-messages.json"
SCHEMA = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
FIXTURES = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
CONTEXT = FIXTURES["authenticated_context"]
MESSAGES = {item["message_type"]: item for item in FIXTURES["messages"]}
DIGEST = re.compile(r"^sha256:[a-f0-9]{64}$")


def dt(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def dec(value):
    if not isinstance(value, str) or not re.fullmatch(r"(0|[1-9][0-9]*)(\.[0-9]+)?", value):
        raise ValueError("value must be a plain decimal string")
    result = Decimal(value)
    if not result.is_finite() or result < 0:
        raise ValueError("value must be finite and non-negative")
    return result


def validate_message(message, context, now):
    if message["tenant_ref"] != context["tenant_ref"] or message["workspace_ref"] != context["workspace_ref"]:
        raise ValueError("research tenant/workspace scope mismatch")
    if message["environment"] not in {"development", "test", "paper-simulation"}:
        raise ValueError("research environment is not permitted")
    payload = message["payload"]
    kind = message["message_type"]
    if kind == "IndicatorDefinition":
        if payload["availability"] == "completed_bar_close" and payload["warmup_bars"] < 1:
            raise ValueError("completed-bar indicator requires an explicit warm-up")
    elif kind == "StrategyVersion":
        if payload["output_kind"] not in {"research_signal", "order_intent"}:
            raise ValueError("strategy output cannot be an executable order or approval")
        sandbox = payload["sandbox"]
        if any(sandbox.get(capability) is not False for capability in ("network", "filesystem", "secrets", "broker_access", "direct_order_submission")):
            raise ValueError("strategy sandbox must deny external capabilities")
        for field in ("artifact_digest", "parameter_schema_digest"):
            if not DIGEST.fullmatch(payload.get(field, "")):
                raise ValueError("strategy artifact and parameter schema must be digest-bound")
    elif kind == "ResearchSignal":
        cutoff = dt(payload["decision_cutoff_at"])
        if any(dt(source_time) > cutoff for source_time in payload["source_event_times"]):
            raise ValueError("future source event leaks beyond decision cutoff")
        if dt(payload["generated_at"]) < cutoff:
            raise ValueError("signal cannot be generated before its decision cutoff")
        if payload["ai_generated"] and not (payload.get("model_ref") and payload.get("prompt_version")):
            raise ValueError("AI-generated signal requires model and prompt provenance")
    elif kind == "BacktestRun":
        if dt(payload["start_at"]) >= dt(payload["end_at"]):
            raise ValueError("backtest window must be increasing")
        for field in ("strategy_digest", "parameter_digest", "dataset_digest", "result_digest"):
            if not DIGEST.fullmatch(payload.get(field, "")):
                raise ValueError("backtest input/output digest is invalid")
        for field in ("engine_version", "cost_model_version", "calendar_ref", "timezone", "seed"):
            if not payload.get(field):
                raise ValueError("backtest is missing a reproducibility input")
        if not payload.get("limitations"):
            raise ValueError("backtest limitations must be disclosed")
    elif kind == "ArbitrageOpportunity":
        if payload["executable"] is not False:
            raise ValueError("arbitrage opportunity is informational, not executable")
        if payload["entitlements_verified"] is not True:
            raise ValueError("venue data entitlements must be verified")
        if dt(payload["expires_at"]) <= now:
            raise ValueError("arbitrage opportunity has expired")
        age_limit = payload["max_quote_age_seconds"]
        if (now - dt(payload["buy_quote_at"])).total_seconds() > age_limit or (now - dt(payload["sell_quote_at"])).total_seconds() > age_limit:
            raise ValueError("arbitrage quote is stale")
        gross = dec(payload["gross_spread"])
        costs = dec(payload["fees"]) + dec(payload["slippage"]) + dec(payload["funding_and_borrow"])
        net = dec(payload["net_edge"])
        if dec(payload["available_depth"]) <= 0 or net <= 0 or gross - costs != net:
            raise ValueError("arbitrage net edge must be positive and reconcile after costs")
    else:
        raise ValueError("unknown research message type")


class ResearchStrategyContractTests(unittest.TestCase):
    def test_schema_has_five_research_message_definitions(self):
        expected = {"indicator_definition", "strategy_version", "research_signal", "backtest_run", "arbitrage_opportunity"}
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

    def test_all_five_synthetic_research_fixtures_pass(self):
        self.assertEqual(len(MESSAGES), 5)
        now = dt("2026-12-24T10:01:00Z")
        for message in MESSAGES.values():
            with self.subTest(message=message["message_type"]):
                validate_message(message, CONTEXT, now)

    def test_indicator_requires_warmup_for_completed_bars(self):
        item = deepcopy(MESSAGES["IndicatorDefinition"])
        item["payload"]["warmup_bars"] = 0
        with self.assertRaisesRegex(ValueError, "warm-up"):
            validate_message(item, CONTEXT, dt("2026-12-24T10:01:00Z"))

    def test_strategy_sandbox_blocks_network_secrets_and_direct_orders(self):
        for capability in ("network", "filesystem", "secrets", "broker_access", "direct_order_submission"):
            item = deepcopy(MESSAGES["StrategyVersion"])
            item["payload"]["sandbox"][capability] = True
            with self.subTest(capability=capability), self.assertRaisesRegex(ValueError, "sandbox"):
                validate_message(item, CONTEXT, dt("2026-12-24T10:01:00Z"))

    def test_strategy_cannot_emit_executable_orders_or_approvals(self):
        item = deepcopy(MESSAGES["StrategyVersion"])
        item["payload"]["output_kind"] = "live_order"
        with self.assertRaisesRegex(ValueError, "executable order"):
            validate_message(item, CONTEXT, dt("2026-12-24T10:01:00Z"))

    def test_future_data_cannot_leak_past_signal_decision_cutoff(self):
        item = deepcopy(MESSAGES["ResearchSignal"])
        item["payload"]["source_event_times"].append("2026-12-24T10:00:01Z")
        with self.assertRaisesRegex(ValueError, "future source event"):
            validate_message(item, CONTEXT, dt("2026-12-24T10:01:00Z"))

    def test_ai_generated_signal_requires_model_and_prompt_provenance(self):
        item = deepcopy(MESSAGES["ResearchSignal"])
        item["payload"]["ai_generated"] = True
        item["payload"]["model_ref"] = None
        with self.assertRaisesRegex(ValueError, "model and prompt"):
            validate_message(item, CONTEXT, dt("2026-12-24T10:01:00Z"))

    def test_backtest_requires_immutable_inputs_cost_model_and_seed(self):
        for field in ("dataset_digest", "cost_model_version", "seed"):
            item = deepcopy(MESSAGES["BacktestRun"])
            item["payload"][field] = ""
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "reproducibility input|digest"):
                validate_message(item, CONTEXT, dt("2026-12-24T10:01:00Z"))

    def test_arbitrage_fails_closed_for_stale_unentitled_or_non_positive_edge(self):
        mutations = (
            ("buy_quote_at", "2026-12-24T09:50:00Z"),
            ("entitlements_verified", False),
            ("net_edge", "0"),
            ("executable", True),
        )
        for field, value in mutations:
            item = deepcopy(MESSAGES["ArbitrageOpportunity"])
            item["payload"][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                validate_message(item, CONTEXT, dt("2026-12-24T10:01:00Z"))

    def test_expired_arbitrage_opportunity_is_rejected(self):
        item = deepcopy(MESSAGES["ArbitrageOpportunity"])
        with self.assertRaisesRegex(ValueError, "expired"):
            validate_message(item, CONTEXT, dt("2026-12-24T10:03:00Z"))

    def test_cross_tenant_research_artifact_is_rejected(self):
        item = deepcopy(MESSAGES["BacktestRun"])
        item["tenant_ref"] = "other-tenant"
        with self.assertRaisesRegex(ValueError, "scope mismatch"):
            validate_message(item, CONTEXT, dt("2026-12-24T10:01:00Z"))


if __name__ == "__main__":
    unittest.main()
