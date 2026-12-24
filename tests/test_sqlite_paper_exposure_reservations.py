"""Tests for file-backed transactional paper exposure reservations."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import tempfile
import unittest
from pathlib import Path

from src.odeiqurbanos.risk import SQLitePaperExposureReservationBook


class SQLitePaperExposureReservationTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database = Path(self.temp_dir.name) / "risk.sqlite3"
        self.book = SQLitePaperExposureReservationBook(self.database)
        self.now = datetime(2026, 12, 24, 12, 0, tzinfo=timezone.utc)
        self.kwargs = {
            "trusted_tenant_ref": "tenant-a",
            "trusted_workspace_ref": "workspace-a",
            "trusted_account_scope_ref": "paper-account-a",
            "current_exposure": {"instrument-a": "100", "instrument-b": "50"},
            "max_gross_exposure": "500",
            "max_instrument_exposure": "250",
            "now": self.now,
        }

    def tearDown(self):
        self.temp_dir.cleanup()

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

    def reserve(self, command=None, **kwargs):
        return self.book.reserve(
            self.command() if command is None else command,
            **(self.kwargs | kwargs),
        )

    def scope(self):
        return {
            "trusted_tenant_ref": "tenant-a",
            "trusted_workspace_ref": "workspace-a",
            "trusted_account_scope_ref": "paper-account-a",
        }

    def test_persists_across_registry_instances_and_reads_are_scope_bound(self):
        self.reserve()
        reopened = SQLitePaperExposureReservationBook(self.database)
        self.assertEqual(
            reopened.get("reservation-a", **self.scope())["status"], "RESERVED"
        )
        with self.assertRaises(KeyError):
            reopened.get(
                "reservation-a",
                trusted_tenant_ref="tenant-other",
                trusted_workspace_ref="workspace-a",
                trusted_account_scope_ref="paper-account-a",
            )

    def test_exact_idempotent_replay_survives_reopen(self):
        command = self.command()
        first = self.reserve(command)
        reopened = SQLitePaperExposureReservationBook(self.database)
        second = reopened.reserve(command, **self.kwargs)
        self.assertEqual(first, second)

    def test_changed_command_with_same_scoped_idempotency_key_conflicts(self):
        self.reserve()
        with self.assertRaisesRegex(ValueError, "different command"):
            self.reserve(self.command(notional="101"))

    def test_rejects_gross_and_instrument_limit_breaches(self):
        gross = self.reserve(self.command(notional="400"))
        self.assertIn("MAX_GROSS_EXPOSURE_EXCEEDED", gross["reason_codes"])
        instrument = self.reserve(
            self.command(
                reservation_ref="reservation-b", idempotency_key="idem-b",
                notional="200",
            ),
            max_gross_exposure="1000",
        )
        self.assertIn("MAX_INSTRUMENT_EXPOSURE_EXCEEDED", instrument["reason_codes"])

    def test_expiry_releases_capacity_transactionally(self):
        self.reserve()
        later = self.now + timedelta(minutes=3)
        result = self.reserve(
            self.command(
                reservation_ref="reservation-b", idempotency_key="idem-b",
                expires_at=(later + timedelta(minutes=2)).isoformat(),
            ),
            now=later,
        )
        self.assertEqual(result["status"], "RESERVED")
        self.assertEqual(
            self.book.get("reservation-a", **self.scope())["status"], "EXPIRED"
        )

    def test_exact_replay_reports_expired_lifecycle_status(self):
        command = self.command()
        first = self.reserve(command)
        self.assertEqual(first["status"], "RESERVED")
        later = self.now + timedelta(minutes=3)
        replay = self.reserve(command, now=later)
        self.assertEqual(replay["reservation_ref"], first["reservation_ref"])
        self.assertEqual(replay["status"], "EXPIRED")
        self.assertEqual(
            self.book.get("reservation-a", **self.scope())["status"], "EXPIRED"
        )

    def test_release_is_scoped_and_idempotent(self):
        self.reserve()
        with self.assertRaises(KeyError):
            self.book.release(
                "reservation-a", **(self.scope() | {
                    "trusted_tenant_ref": "tenant-other", "release_ref": "release-a"
                })
            )
        first = self.book.release(
            "reservation-a", **(self.scope() | {"release_ref": "release-a"})
        )
        second = self.book.release(
            "reservation-a", **(self.scope() | {"release_ref": "release-a"})
        )
        self.assertEqual(first, second)
        self.assertEqual(first["release_ref"], "release-a")
        with self.assertRaisesRegex(ValueError, "conflicts with original"):
            self.book.release(
                "reservation-a", **(self.scope() | {"release_ref": "release-b"})
            )

    def test_concurrent_connections_never_over_allocate(self):
        commands = [
            self.command(
                reservation_ref=f"reservation-{i}",
                idempotency_key=f"idem-{i}",
                notional="100",
            )
            for i in range(1, 6)
        ]
        with ThreadPoolExecutor(max_workers=5) as pool:
            results = list(pool.map(
                lambda command: self.book.reserve(
                    command,
                    **(self.kwargs | {
                        "max_gross_exposure": "350",
                        "max_instrument_exposure": "1000",
                    }),
                ),
                commands,
            ))
        self.assertEqual(sum(item["status"] == "RESERVED" for item in results), 2)
        self.assertEqual(sum(item["status"] == "REJECTED" for item in results), 3)

    def test_invalid_provenance_and_scope_are_rejected(self):
        with self.assertRaises(PermissionError):
            self.reserve(self.command(synthetic=False))
        with self.assertRaises(PermissionError):
            self.reserve(self.command(workspace_ref="workspace-other"))
        with self.assertRaises(ValueError):
            SQLitePaperExposureReservationBook(":memory:")
        for timeout in (True, 0, -1, float("nan"), float("inf")):
            with self.subTest(timeout=timeout):
                with self.assertRaisesRegex(ValueError, "positive"):
                    SQLitePaperExposureReservationBook(self.database, timeout_seconds=timeout)

    def test_rejected_commands_are_idempotent(self):
        command = self.command(notional="999")
        first = self.reserve(command)
        second = self.reserve(command)
        self.assertEqual(first, second)
        with self.assertRaisesRegex(ValueError, "different command"):
            self.reserve(command | {"notional": "998"})


if __name__ == "__main__":
    unittest.main()
