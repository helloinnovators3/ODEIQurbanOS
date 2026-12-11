"""Regression checks that the 24-module architecture and acceptance matrix stay aligned."""
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
ACCEPTANCE = ROOT / "docs" / "MODULE_ACCEPTANCE_CRITERIA.md"
ARCHITECTURE = ROOT / "docs" / "architecture" / "ODEIQURBANOS_COMPLETE_VISUAL_ARCHITECTURE.md"


def module_rows(path):
    rows = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not re.match(r"^\\|\\s*OQ-\\d{2}\\s*\\|", line):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) >= 4:
            rows[cells[0]] = cells[1:]
    return rows


class ModuleAcceptanceMatrixTests(unittest.TestCase):
    def test_acceptance_matrix_covers_each_module_exactly_once(self):
        rows = module_rows(ACCEPTANCE)
        expected = {f"OQ-{number:02d}" for number in range(1, 25)}
        self.assertEqual(set(rows), expected)
        self.assertEqual(len(rows), 24)

    def test_architecture_inventory_matches_acceptance_module_names(self):
        acceptance = module_rows(ACCEPTANCE)
        architecture = module_rows(ARCHITECTURE)
        self.assertEqual(set(architecture), set(acceptance))
        for module_id in sorted(acceptance):
            with self.subTest(module=module_id):
                self.assertEqual(acceptance[module_id][0], architecture[module_id][0])

    def test_every_module_has_dependencies_and_testable_acceptance_criteria(self):
        rows = module_rows(ACCEPTANCE)
        for module_id, cells in sorted(rows.items()):
            with self.subTest(module=module_id):
                self.assertGreaterEqual(len(cells), 3)
                self.assertTrue(cells[1], "Draft dependencies must be explicit, including approval gates")
                self.assertGreater(len(cells[2]), 40, "Acceptance criteria must be substantive and testable")

    def test_shared_acceptance_and_mac_mad_gates_are_documented(self):
        content = ACCEPTANCE.read_text(encoding="utf-8")
        for requirement in (
            "## Shared acceptance rules",
            "A module is **Built** only when",
            "## Cross-cutting MAC and MAD acceptance",
            "tenant",
            "authorization",
            "audit",
            "reproducible evidence",
        ):
            with self.subTest(requirement=requirement):
                self.assertIn(requirement, content)


if __name__ == "__main__":
    unittest.main()
