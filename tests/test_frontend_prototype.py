"""Structural regression checks for the browser-only frontend prototype."""
from html.parser import HTMLParser
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
PROTOTYPE = ROOT / "prototypes" / "frontend" / "index.html"


class DocumentParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.external_scripts = []
        self.landmarks = set()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "script" and attrs.get("src"):
            self.external_scripts.append(attrs["src"])
        if tag in {"main", "nav", "header", "aside"}:
            self.landmarks.add(tag)


class FrontendPrototypeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = PROTOTYPE.read_text(encoding="utf-8")
        cls.parser = DocumentParser()
        cls.parser.feed(cls.html)
        cls.parser.close()

    def test_document_parses_and_has_semantic_landmarks(self):
        self.assertIn("<!doctype html>", self.html.lower())
        self.assertTrue({"main", "nav", "header", "aside"}.issubset(self.parser.landmarks))

    def test_all_24_module_identifiers_are_present_once_in_registry(self):
        identifiers = re.findall(r'\\["(OQ-\\d{2})","', self.html)
        self.assertEqual(len(identifiers), 24)
        self.assertEqual(set(identifiers), {f"OQ-{number:02d}" for number in range(1, 25)})

    def test_prototype_is_explicitly_non_operational(self):
        self.assertIn("PROTOTYPE ONLY", self.html)
        self.assertIn("Live execution is unavailable", self.html)
        self.assertIn("no backend", self.html.lower())
        self.assertIn("disabled", self.html.lower())

    def test_no_external_scripts_or_network_clients_are_added(self):
        self.assertEqual(self.parser.external_scripts, [])
        self.assertNotRegex(self.html, r"\\b(fetch|XMLHttpRequest|WebSocket)\\s*\\(")

    def test_responsive_accessible_and_reduced_motion_basics_exist(self):
        self.assertIn("@media(max-width:760px)", self.html)
        self.assertIn(":focus-visible", self.html)
        self.assertIn("prefers-reduced-motion:reduce", self.html)
        self.assertIn('aria-label="Main navigation"', self.html)
        self.assertIn('aria-live="polite"', self.html)

    def test_mac_demo_data_actions_are_present_but_disabled(self):
        for action in ("Turn ON", "Turn OFF", "Hide", "Show", "Seed", "Reset", "Remove"):
            self.assertIn(action, self.html)
        self.assertIn('class="btn" disabled title="Not connected to an authorized backend"', self.html)


if __name__ == "__main__":
    unittest.main()
