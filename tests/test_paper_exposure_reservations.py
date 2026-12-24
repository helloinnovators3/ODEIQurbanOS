"""Tests for process-local paper exposure reservations."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import unittest

from src.odeiqurbanos.risk import PaperExposureReservationBook


class PaperExposureReservationTests(unittest.TestCase):
    def setUp(self):
        self.book = PaperExposureReservationBook()
        self.now = datetime(2026, 12, 24, 12, 0, tzinfo=timezone.utc)
        self.exposure = {"instrument-a": "100", "instrument-b": "50"}
        self.kwargs = {
            "trusted_tenant_ref": "tenant-a",
            "trusted_workspace_ref": "workspace-a",
            "trusted_account_scope_ref": "paper-account-a",
            "current_exposure": self.exposure,
            "max_gross_exposure": "500",
            "max_instrument_exposure": "250",
            "now": self.now,
        }

    def command(self, **overrides):
        value = {
            "reservation_ref": "reservation-a", "tenant_ref": "tenant-a",
            "workspace_ref": "workspace-a", "account_scope_ref": "paper-account-a",
            "instrument_ref": "instrument-a", "currency": "USD", "notional": "100",
            "expires_at": (self.now + timedelta(minutes=2)).isoformat(),
            "idempotency_key": "idem-a", "decision_ref": "risk-decision-a",
            "source_event_ref": "paper-intent-a", "environment": "paper-simulation",
            "synthetic": True,
        }
        return value | overrides

    def test_reserves_within_aggregate_and_instrument_limits(self):
        result = self.book.reserve(self.command(), **self.kwargs)
        self.assertEqual(result["status"], "RESERVED")
        self.assertEqual(result["gross_exposure_after_request"], "250")
        self.assertEqual(result["instrument_exposure_after_request"], "200")

    def test_rejects_gross_and_instrument_limit_breaches(self):
        gross = self.book.reserve(self.command(notional="400"), **self.kwargs)
        self.assertIn("MAX_GROSS_EXPOSURE_EXCEEDED", gross["reason_codes"])
        instrument = self.book.reserve(
            self.command(reservation_ref="reservation-b", idempotency_key="idem-b", notional="200"),
            **(self.kwargs | {"max_gross_exposure": "1000"}),
        )
        self.assertIn("MAX_INSTRUMENT_EXPOSURE_EXCEEDED", instrument["reason_codes"])

    def test_exact_idempotent_replay_returns_original_result(self):
        command = self.command()
        first = self.book.reserve(command, **self.kwargs)
        second = self.book.reserve(command, **self.kwargs)
        self.assertEqual(first, second)

    def test_changed_command_with_same_idempotency_key_is_rejected(self):
        self.book.reserve(self.command(), **self.kwargs)
        with self.assertRaisesRegex(ValueError, "different command"):
            self.book.reserve(self.command(notional="101"), **self.kwargs)

    def test_rejected_command_is_also_idempotent(self):
        command = self.command(notional="999")
        first = self.book.reserve(command, **self.kwargs)
        second = self.book.reserve(command, **self.kwargs)
        self.assertEqual(first, second)
        with self.assertRaisesRegex(ValueError, "different command"):
            self.book.reserve(command | {"notional": "998"}, **self.kwargs)

    def test_zero_baseline_exposure_and_invalid_currency_types(self):
        result = self.book.reserve(
            self.command(instrument_ref="instrument-new"),
            **(self.kwargs | {"current_exposure": {"instrument-zero": "0"}}),
        )
        self.assertEqual(result["status"], "RESERVED")
        with self.assertRaisesRegex(ValueError, "currency"):
            self.book.reserve(
                self.command(reservation_ref="reservation-b", idempotency_key="idem-b", currency=[]),
                **self.kwargs,
            )

    def test_scope_and_synthetic_provenance_are_required(self):
        with self.assertRaisesRegex(PermissionError, "trusted context"):
            self.book.reserve(self.command(tenant_ref="tenant-b"), **self.kwargs)
        with self.assertRaisesRegex(PermissionError, "synthetic"):
            self.book.reserve(self.command(synthetic=False), **self.kwargs)

    def test_release_is_scope_bound_and_idempotent(self):
        self.book.reserve(self.command(), **self.kwargs)
        with self.assertRaisesRegex(PermissionError, "trusted context"):
            self.book.release("reservation-a", trusted_tenant_ref="tenant-b",
                trusted_workspace_ref="workspace-a", trusted_account_scope_ref="paper-account-a",
                release_ref="release-a")
        args = {
            "trusted_tenant_ref": "tenant-a", "trusted_workspace_ref": "workspace-a",
            "trusted_account_scope_ref": "paper-account-a", "release_ref": "release-a",
        }
        self.assertEqual(self.book.release("reservation-a", **args)["status"], "RELEASED")
        self.assertEqual(self.book.release("reservation-a", **(args | {"release_ref": "release-b"}))["release_ref"], "release-a")

    def test_expired_reservation_no_longer_consumes_capacity(self):
        self.book.reserve(self.command(), **self.kwargs)
        later = self.now + timedelta(minutes=3)
        result = self.book.reserve(
            self.command(
                reservation_ref="reservation-b", idempotency_key="idem-b",
                expires_at=(later + timedelta(minutes=2)).isoformat(),
            ),
            **(self.kwargs | {"now": later}),
        )
        self.assertEqual(result["status"], "RESERVED")
        self.assertEqual(self.book.get("reservation-a")["status"], "EXPIRED")

    def test_concurrent_reservations_never_exceed_gross_limit(self):
        commands = [
            self.command(reservation_ref=f"reservation-{i}", idempotency_key=f"idem-{i}", notional="100")
            for i in range(1, 6)
        ]
        with ThreadPoolExecutor(max_workers=5) as pool:
            results = list(pool.map(lambda c: self.book.reserve(c, **(self.kwargs | {
                "max_gross_exposure": "350", "max_instrument_exposure": "1000"
            })), commands))
        self.assertEqual(sum(r["status"] == "RESERVED" for r in results), 2)
        self.assertEqual(sum(r["status"] == "REJECTED" for r in results), 3)


if __name__ == "__main__":
    unittest.main()
